from core.clients.kroger_clients import KrogerClient
from core.services.coupon_ingestor import CouponIngestor
from core.database.database import SessionLocal

def run_coupon_sync(store_id: str):
    db = SessionLocal()
    client = KrogerClient()
    ingestor = CouponIngestor()

    data = client.fetch_coupons(store_id)

    coupons = data.get("coupons", [])

    for coupon in coupons:
        ingestor.ingest(db, "kroger", coupon)

    db.close()
