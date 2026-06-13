from core.clients.kroger_client import KrogerClient
from core.database.database import SessionLocal
from core.services.coupon_ingestor import CouponIngestor

client = KrogerClient()
db = SessionLocal()

ingestor = CouponIngestor()

coupons = client.get_coupons()

print(f"FOUND {len(coupons)} coupons")

for coupon in coupons[:25]:
    ingestor.ingest_coupon(
            db=db,
            retailer="kroger",
            coupon_data=coupon
    )

print("COUPON IMPORT COMPLETE")
