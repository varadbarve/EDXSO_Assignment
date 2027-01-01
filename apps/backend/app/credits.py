import os

import psycopg


def db():
    return psycopg.connect(os.environ["DATABASE_URL"])


def set_status(job_id, status, allowed):
    with db() as conn:
        return conn.execute(
            "UPDATE jobs SET status=%s, started_at=CASE WHEN %s='running' THEN now() ELSE started_at END "
            "WHERE id=%s AND status = ANY(%s) RETURNING user_id, cost",
            (status, status, job_id, allowed)).fetchone()


def settle(job_id, status, kind, allowed):
    with db() as conn:
        row = conn.execute("UPDATE jobs SET status=%s WHERE id=%s AND status = ANY(%s) RETURNING user_id, cost",
                           (status, job_id, allowed)).fetchone()
        if not row:
            return False
        user_id, cost = row
        charge = cost if kind == "capture" else 0
        conn.execute("UPDATE users SET balance = balance - %s, reserved = reserved - %s WHERE id=%s",
                     (charge, cost, user_id))
        conn.execute("INSERT INTO ledger (job_id, user_id, kind, amount) VALUES (%s,%s,%s,%s)",
                     (job_id, user_id, kind, cost))
        return True


def capture(job_id):
    return settle(job_id, "succeeded", "capture", ["running"])


def release(job_id):
    return settle(job_id, "failed", "release", ["queued", "retrying", "running"])
