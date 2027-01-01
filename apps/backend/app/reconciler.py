import json
import os
import time

from redis import Redis
from rq import Queue, Retry
from rq.job import Job

from app.credits import db, release

redis = Redis.from_url(os.environ["REDIS_URL"])
queue = Queue(connection=redis)
RUN_TIMEOUT = int(os.getenv("RUN_TIMEOUT", "300"))
QUEUE_GRACE = int(os.getenv("QUEUE_GRACE", "60"))


def alive(job_id):
    if not Job.exists(job_id, connection=redis):
        return False
    return Job.fetch(job_id, connection=redis).get_status() in ("queued", "scheduled", "started", "deferred")


def reconcile():
    with db() as conn:
        stale = conn.execute("SELECT id::text FROM jobs WHERE status='running' "
                             "AND started_at < now() - make_interval(secs => %s)", (RUN_TIMEOUT,)).fetchall()
        waiting = conn.execute("SELECT id::text FROM jobs WHERE status IN ('queued','retrying') "
                               "AND created_at < now() - make_interval(secs => %s)", (QUEUE_GRACE,)).fetchall()
    for (job_id,) in stale:
        if release(job_id):
            print(json.dumps({"job_id": job_id, "event": "released_abandoned"}), flush=True)
    for (job_id,) in waiting:
        if not alive(job_id):
            queue.enqueue("app.tasks.generate_video", job_id, job_id=job_id,
                          retry=Retry(max=3, interval=[10, 30, 60]), job_timeout=180)
            print(json.dumps({"job_id": job_id, "event": "requeued"}), flush=True)


if __name__ == "__main__":
    while True:
        try:
            reconcile()
        except Exception as error:
            print(json.dumps({"event": "reconcile_error", "error": str(error)}), flush=True)
        time.sleep(int(os.getenv("INTERVAL", "30")))
