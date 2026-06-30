from core.database.models import Product, PriceHistory, Promotion
from sqlalchemy import func

class DealEngine:
    def run(self, db):
        products = db.query(Product).all()
        for p in products:
            self.run_for_product(db, p.id)
        db.commit()

    def run_for_product(self, db, product_id: int):
        product_id = (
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
            .limit(30)
            .all()
        )

        if len(history) < 3:
            return
        
        prices = [
            (h.sale_price or h.regular_price)
            for h in history
            if (h.sale_price or h.regular_price) is not None
        ]

        if len(prices) < 3:
            return

        latest = prices[0]
        prev = prices[1]

        if latest >= prev:
            return

        savings = prev - latest

        exists = (
            db.query(Promotion)
            .filter(
                Promotion.product_id == product.id,
                Promotion.promotion_type == "price_deal"
            )
            .first()
        )


        if exists:
            exists.value = savings
            exists.title = "Active Price Drop"
            return
        
        promo = Promotion(
            product_id=product.id,
            promotion_type="price_deal",
            title="Active Price Drop",
            value=savings
        )

        db.add(promo)
