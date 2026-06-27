from models.promotion import Promotion
from sqlalchemy.orm import Session

class PromotionService:
    def create_from_diff(self, db, diff):
        if not diff.is_price_drop:
            return None

        promo = Promotion(
            product_id=diff.product_id,
            promotion_type="price_drop",
            title="Price Drop",
            value=diff.savings
        )

        db.add(promo)
        return promo

    def create_sale_promotion(self, db: Session, comparison):
        """
        Converts a PriceComparison inot a Promotion record.
        """

        if not comparison.is_sale:
            return None

        promo = Promotion(
            product_id=comparison.product_id,
            promotion_type="sale",
            title="Price Drop",
            value=comparison.savings,
            percent_off=comparison.percent_off
        )

        db.add(promo)
        return promo

    def commit(self, db: Session):
        db.commit()


