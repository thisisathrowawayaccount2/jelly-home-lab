from core.database.models import Product, PriceHistory, Promotion

class DealEngine:
     def run(self, db):
         products = db.query(Product).all()

         for product in products:

             history = (
                    db.query(PriceHistory)
                    .filter(PriceHistory.product_id == product.id)
                    .order_by(PriceHistory.captured_at.desc())
                    .limit(2)
                    .all()
            )

             if len(history) < 2:
                 continue

             latest, prev = history[0], history[1]

             latest_price = latest.sale_price or latest.regular_price
             prev_price = prev.sale_price or prev.regular_price

             if latest_price < prev_price:
                 savings = prev_price - latest_price

                 exists = (
                        db.query(Promotion)
                        .filter(
                            Promotion.product_id == product.id,
                            Promotion.promotion_type == "price_drop",
                            Promotion.title == "Price Drop"
                        )
                        .first()
                 )
                 if exists:
                     continue

                 if not exists:
                     promo = Promotion(
                        product_id=product.id,
                        promotion_type="price_drop",
                        title="Price Drop",
                        value=savings
                    )

                     db.add(promo)
         db.commit()
