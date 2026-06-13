from sqlalchemy.orm import Session
from core.database.models import Coupon

class CouponIngestor:

    def ingest_coupon(
        self,            
        db: Session,
        retailer: str,
        coupon_data: dict
    ):
        coupon_id = str(
                coupon_data.get("id")
                or coupon_data.get("couponId")
                or coupon_data.get("krogerCouponNumber")
        )

        existing = (
            db.query(Coupon)
            .filter(Coupon.coupon_id == coupon_id)
            .first()
        )

        if existing:
            return existing

        coupon = Coupon(
            retailer=retailer,
            coupon_id=coupon_id
        )

        db.add(coupon)
        db.commit()
        db.refresh(coupon)

        return coupon


