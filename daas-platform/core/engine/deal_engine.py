from core.database.models import Product, PriceHistory, Promotion
from core.services.price_service import PriceService, PriceTrendService 
import datetime

class DealEngine:
    """
    Evaluates price history and generates promotions based on sustained price drops. 
    """

    def run(self, db):
        products = db.query(Product).all()

        for product in products:
            self.run_for_product(db, product.id)
        
        db.commit()

    def get_existing_promo(self, db, product_id):
        return (
            db.query(Promotion)
            .filter(
                Promotion.product_id == product_id,
                Promotion.promotion_type == "price_deal",
                Promotion.title == "Sustained Price Drop"
            )
            .first()
        )
    
    def run_for_product(self, db, product_id: int):
        """
        Run deal detection for a single product.
        """

        product = (
            db.query(Product)
            .filter(Product.id == product_id)
            .first()
        )

        if not product:
            return
        
        history = (
            db.query(PriceHistory)
            .filter(PriceHistory.product_id == product.id)
            .order_by(PriceHistory.captured_at.desc())
            .limit(10)
            .all()
        )

        prices = PriceTrendService.extract_prices(history)

        if len(prices) < 3:
            return
        
        latest = prices[0]
        baseline = prices[-1]
        drop = baseline - latest

        promo = self.get_existing_promo(db, product.id)

        # Case 1: No promotion
        if not promo:
            if PriceTrendService.is_sustained_drop(prices):
                promo = Promotion(
                    product_id=product.id,
                    promotion_type="price_deal",
                    title="Sustained Price Drop",
                    value=drop,
                    baseline_price=prices[2],
                    start_date=datetime.utcnow(),
                    last_seen_at=datetime.utcnow(),
                    active=True
                )
                db.add(promo)
            return

        # Case 2: Promotion exists
        if promo.baseline_price and latest >= promo.baseline_price:
            db.delete(promo)
            return

        # update value if deeper drop detected
        promo.value = max(promo.value, drop)

        if not promo:    
            db.add(promo)