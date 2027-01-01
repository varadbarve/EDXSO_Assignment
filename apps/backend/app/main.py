import json
import os
import time
import uuid
from datetime import datetime, timedelta, timezone

import jwt
import psycopg
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field
from redis import Redis
from rq import Queue, Retry

DB = os.environ["DATABASE_URL"]
SECRET = os.environ["JWT_SECRET"]
COST = 10

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
queue = Queue(connection=Redis.from_url(os.environ["REDIS_URL"]))
hasher = PasswordHasher()
bearer = HTTPBearer(auto_error=False)


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Login(Strict):
    email: str = Field(max_length=200)
    password: str = Field(max_length=200)


class Generate(Strict):
    prompt: str = Field(min_length=1, max_length=500)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = str(uuid.uuid4())
    start = time.perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        response.headers["X-Request-ID"] = request_id
        return response
    finally:
        print(json.dumps({
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status": status,
            "ms": round((time.perf_counter() - start) * 1000, 1),
            "job_id": getattr(request.state, "job_id", None),
        }), flush=True)


def current_user(creds: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if not creds:
        raise HTTPException(401, "Not authenticated")
    try:
        claims = jwt.decode(creds.credentials, SECRET, algorithms=["HS256"],
                            options={"require": ["sub", "exp"]})
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid token")
    return {"id": int(claims["sub"]), "role": claims["role"]}


def scope(conn, name, value):
    conn.execute("SELECT set_config(%s, %s, true)", (name, str(value)))


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/api/login")
def login(body: Login):
    with psycopg.connect(DB) as conn:
        row = conn.execute("SELECT id, password_hash, role FROM users WHERE email=%s",
                           (body.email,)).fetchone()
    try:
        if not row:
            raise HTTPException(401, "Wrong email or password")
        hasher.verify(row[1], body.password)
    except VerificationError:
        raise HTTPException(401, "Wrong email or password")
    token = jwt.encode({"sub": str(row[0]), "role": row[2],
                        "exp": datetime.now(timezone.utc) + timedelta(minutes=30)},
                       SECRET, algorithm="HS256")
    return {"token": token}


@app.post("/api/generate", status_code=202)
def generate(body: Generate, request: Request, user=Depends(current_user),
             key: str = Header(alias="Idempotency-Key", min_length=8, max_length=100)):
    with psycopg.connect(DB) as conn:
        scope(conn, "app.user_id", user["id"])
        conn.execute("SELECT 1 FROM users WHERE id=%s FOR UPDATE", (user["id"],))
        old = conn.execute("SELECT id FROM jobs WHERE idempotency_key=%s", (key,)).fetchone()
        if old:
            request.state.job_id = str(old[0])
            return {"job_id": str(old[0])}
        reserved = conn.execute(
            "UPDATE users SET reserved = reserved + %s "
            "WHERE id=%s AND balance - reserved >= %s RETURNING id",
            (COST, user["id"], COST)).fetchone()
        if not reserved:
            raise HTTPException(402, "Not enough credits")
        job_id = str(conn.execute(
            "INSERT INTO jobs (user_id, cost, idempotency_key) VALUES (%s,%s,%s) RETURNING id",
            (user["id"], COST, key)).fetchone()[0])
        conn.execute("INSERT INTO ledger (job_id, user_id, kind, amount) VALUES (%s,%s,'reserve',%s)",
                     (job_id, user["id"], COST))
    request.state.job_id = job_id
    queue.enqueue("app.tasks.generate_video", job_id, job_id=job_id,
                  retry=Retry(max=3, interval=[10, 30, 60]), job_timeout=180)
    return {"job_id": job_id}


@app.get("/api/jobs/{job_id}")
def job_status(job_id: uuid.UUID, request: Request, user=Depends(current_user)):
    request.state.job_id = str(job_id)
    with psycopg.connect(DB) as conn:
        scope(conn, "app.user_id", user["id"])
        row = conn.execute("SELECT status, cost FROM jobs WHERE id=%s AND user_id=%s",
                           (job_id, user["id"])).fetchone()
    if not row:
        raise HTTPException(404, "Job not found")
    return {"job_id": str(job_id), "status": row[0], "cost": row[1]}


@app.get("/api/admin/jobs")
def admin_jobs(user=Depends(current_user)):
    if user["role"] != "admin":
        raise HTTPException(403, "Admins only")
    with psycopg.connect(DB) as conn:
        scope(conn, "app.role", "admin")
        rows = conn.execute("SELECT id, user_id, status FROM jobs "
                            "ORDER BY created_at DESC LIMIT 50").fetchall()
    return [{"job_id": str(r[0]), "user_id": r[1], "status": r[2]} for r in rows]


@app.get("/api/me")
def me(user=Depends(current_user)):
    with psycopg.connect(DB) as conn:
        row = conn.execute("SELECT balance, reserved FROM users WHERE id=%s", (user["id"],)).fetchone()
    return {"balance": row[0], "reserved": row[1]}


from app import observability

observability.install(app, queue, DB)
