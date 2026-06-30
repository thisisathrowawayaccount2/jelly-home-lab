import time
import json
import redis
from core.job_store import JobStore
import urllib.request
from core.handlers.handlers import JOB_HANDLERS
from core.clients.kroger_client import KrogerClient
from apscheduler.schedulers.background import BackgroundScheduler
from core.jobs.product_import_job import run_import

def run_snapshot():
    db = SessionLocal()
    try:
        job = PriceSnapshotJob(db)
        job.run()
    finally:
        db.close()

scheduler = BackgroundScheduler()

scheduler.add_job(
    run_snapshot,
    "interval",
    minutes=15, # starting aggressive interval for testing
    id="price_snapshot",
)

scheduler.start()

def scheduled_import():
    print("Running scheduled import...", flush=True)

    try:
        run_import()
        print("Import complete", flush=True)

    except Exception as e:
        print(f"Import failed: {e}", flush=True)

scheduler = BackgroundScheduler()

scheduler.add_job(
    scheduled_import,
    "interval",
    minutes=30,
    id="product_import"
)

scheduler.start()

print("Scheduler started", flush=True)

print("Worker started!", flush=True)

print("Creating Redis connection...", flush=True)

r = redis.Redis(
        host="coupons-redis", 
        port=6379, 
        decode_responses=True,
        socket_timeout=None,
        socket_connect_timeout=5,
        health_check_interval=30,
        db=0
)

store = JobStore(r)

def calculate_backoff(retry_count):
    return min(60, 2 ** retry_count)

def process_job(job):
    job_id = job.get("id")
    
    try:
        start = time.time()
        
        print("\n--- Processing Job ---", flush=True)

        job_type = job.get("type")
        
        handler = JOB_HANDLERS.get(job_type)
        

        #mark started
        #r.hset(job_id, {"status": "processing", "started_at": start})
        store.update(
                job_id,
                status="processing",
                started_at=start
        )
        
        handler = JOB_HANDLERS.get(job_type)

        if not handler:
            raise Exception(f"No handler for this job type: {job_type}")

        #run handler 
        print("JOB DATA:", job)
        print("JOB TYPE:", type(job))
#        print("RAW JOB FROM REDIS:", raw_job)

        result = handler(job)
        
        #finish
        end = time.time()
        duration = end - start
        
        store.set_result(job_id, {
            "success": True,
            "data": result
        })

        #update state
        store.update(
                job_id,
                status="done",
                finished_at=end,
                duration_ms=int(duration * 1000),
                error=""
        )


        print(f"Job {job_id} complete in {duration:.2f}s\n", flush=True)

    except Exception as e:
        #Mark failure
        end = time.time()
        duration = end - start

        retry_count = r.get(f"job:{job_id}:retry_count")
        retry_count = int(retry_count or 0)

        retry_count += 1

        backoff = calculate_backoff(retry_count)
        next_retry_at = time.time() + backoff

#        store.set_result(job_id, {
#            "success": False,
#            "error": str(e)
#        })


        store.update(
                job_id,
                status="failed",
                error=str(e),
                finished_at=end,
                duration_ms=int(duration * 1000),
                retry_count=retry_count,
                next_retry_at=next_retry_at
        )

        print(f"Job {job_id} failed (retry {retry_count}), backoff={backoff}s", flush=True)

STREAM_KEY = "stream:jobs"
GROUP = "workers"
CONSUMER = "worker-1"

try: 
    r.xgroup_create(STREAM_KEY, GROUP, id="0", mkstream=True)

except redis.exceptions.ResponseError:
    pass



while True:
    print ("Waiting for stream jobs...")

    try:
        entries = r.xreadgroup(
                groupname=GROUP,
                consumername=CONSUMER,
                streams={STREAM_KEY: ">"},
                count=1,
                block=5000
        )

        if not entries:
            continue

        for stream_name, messages in entries:
            for message_id, fields in messages:

                job_id = fields["job_id"]
                payload = json.loads(fields["payload"])

                job = {
                    "id": job_id,
                    "type": fields["type"],
                    "payload": payload
                }

                process_job(job)
                
                #ACK only after success
                r.xack(STREAM_KEY, GROUP, message_id)

    except Exception as e:
        print("Worker error:", e)
        time.sleep(1)