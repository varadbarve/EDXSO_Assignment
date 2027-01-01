import json
import os
import random
import time

from rq import get_current_job

from app.credits import capture, release, set_status


def log(job_id, event):
    print(json.dumps({"job_id": job_id, "event": event}), flush=True)


def generate_video(job_id):
    if not set_status(job_id, "running", ["queued", "retrying"]):
        return log(job_id, "skipped")
    log(job_id, "running")
    try:
        time.sleep(random.uniform(float(os.getenv("SLEEP_MIN", "30")), float(os.getenv("SLEEP_MAX", "90"))))
        if random.random() < float(os.getenv("FAIL_RATE", "0")):
            raise RuntimeError("Simulated generation failure")
        capture(job_id)
        log(job_id, "succeeded")
    except Exception:
        job = get_current_job()
        if job and job.retries_left:
            set_status(job_id, "retrying", ["running"])
            log(job_id, "retrying")
        else:
            release(job_id)
            log(job_id, "failed")
        raise
