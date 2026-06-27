from sqlalchemy.orm import Session
from core.database.models import Coupon
from datetime import DateTime

class CouponIngestor:
    
    def ingest(self, db: Session, retailer: str, coupon_data: dict):
        coupon_id = couon_data.get("couponId")

        existing = (
            db.query(Coupon)
            .filter(Coupon.coupon_id == coupon_id)
            .first()
        )

        if existing:
            return exsting

        coupon = Coupon(
            retailer=retailer,
            coupon_id=coupon_id,
            product_upc=coupon_data.get("upc"),
            title=coupon=coupon_data.get("title"),
            description=coupon_data.get("description"),
            value=coupon_data.get("discount"),
            start_date=self._parse_date(coupon_data.get("startDate")),
            end_date=self._parse_date(coupon_data.get("endDate")),
            active=True
        )


        db.add(coupon)
        db.commit()

        return coupon

    def _parse_date(self, value):
        if not value:
            return None

        try: 
            return datetime.fromisoformat(value.replace("Z", ""))
        except:
            return None
