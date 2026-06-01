from fastapi import FastAPI
from fastapi import Body
#from pydantic import BaseModel
import redis
import json
import uuid
import time
from core.job_store import JobStore
from core.clients.kroger_client import KrogerClient
from core.handlers.handlers import JOB_HANDLERS


app = FastAPI()

#host=os.getenv("REDIS_HOST", "redis")

r = redis.Redis(host="coupons-redis", port=6379, decode_responses=True, db=0)

store = JobStore(r)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/locations")
def get_locations(zip_code: str):
    client = KrogerClient()

    try:
        locations = client.fetch_locations(zip_code)

        return {
            "count": len(locations),
            "locations": locations
        }

    except Exception as e:
        return {
            "error": str(e)
        }

@app.get("/jobs/stats")
def job_stats():
    
    stats = {
        "queued": 0,
        "processed": 0,
        "done": 0,
        "failed": 0,
        "unknown": 0
    }
    
    #Loop through every job we've ever seen
    for job_id in job_ids:
        job = store.get(job_id)

        if not job:
            stats["unknown"] += 1
            continue

        job_status = job.get("status")

        if job_status in stats:
            stats[job_status] += 1

        else:
            stats["unknown"] += 1


    return {
        "total_jobs": len(job_ids),
        "stats": stats
    }

@app.get("/jobs/id/{job_id}")
def get_job(job_id: str):

    job = store.get(job_id)

    if not job:
        return {"error": "Job not found"}


    return {
        "id": job_id,
        "status": job.get("status"),
        "created_at": job.get("created_at"),
        "started_at": job.get("started_at"),
        "finished_at": job.get("finished_at"),
        "duration_ms": job.get("duration_ms"),
        "error": job.get("error"),
        "result": store.get_result(job_id),
        "retry_count": job.get("retry_count"),
        "next_retry_at": job.get("next_retry_at")
    }

@app.get("/jobs")
def list_jobs(status: str = None, limit: int = 20):

    jobs = []

    for job_id in job_ids:
        job = store.get(job_id)
        
        if not job:
            continue
        
        #filter by status if requested
        if status and job.get("status") != status:
            continue

        jobs.append({
            "id": job_id,
            "status": job.get("status"),
            "created_at": job.get("created_at"),
            "started_at": job.get("started_at"),
            "finished_at": job.get("finished_at"),
            "duration_ms": job.get("duration_ms")
        })
    
    return {
        "count": len(jobs),
        "jobs": jobs
    }


@app.post("/jobs")
async def create_job(payload: dict):
    
    job_id = str(uuid.uuid4())

    store.update(
            job_id,
            status="queued",
            created_at=time.time(),
            **payload
    )

    #Queue Job
    r.xadd(
        "stream:jobs",
        {
            "job_id": job_id,
            "type": payload.get("type"),
            "payload": json.dumps(payload)
        }
    )

    

    return {
       "status": "queued",
       "job_id": job_id,
    }

