import json 

class JobStore:
    def __init__(self, redis_client):
        self.r = redis_client

    def key(self, job_id: str) -> str:
        return f"job:{job_id}"

    #-------writes--------
    def create(self, job_id, payload):
        self.r.hset(self.key(job_id), mapping=payload)

    def update(self, job_id, **fields):
        self.r.hset(self.key(job_id), mapping=fields)

    #--------reads--------
    def get(self, job_id):
        return self.r.hgetall(self.key(job_id))

    def get_field(self, job_id, field):
        return self.r.hget(self.key(job_id), field)

    #-------result helpers---------
    def set_result(self, job_id, result: dict):
        self.r.hset(
            self.key(job_id),
            mapping={"result": json.dumps(result)}
        )

    def get_result(self, job_id):
        raw = self.r.hget(self.key(job_id), "result")
        if not raw:
            return None
        try:
            return json.loads(raw)
        except Exception:
            return raw
    def calculate_backoff(retry_count: int) -> int:
        #exponential backoff sequence
        return min(2 ** retry_count, 60)

