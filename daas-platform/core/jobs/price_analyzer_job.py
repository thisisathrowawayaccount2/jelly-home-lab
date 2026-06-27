from core.services.price_analyzer import PriceAnalyzer 
from core.services.promotion_service import PromotionService

def run_price_analysis(db):
    analyzer = PriceAnalyzer()

    promo_service = PromotionService()

    products = db.query(Product).all()

    for product in products:
        history = (
            db.query(PriceHistory)
            .filter(PriceHistory.product_id == product.id)
            .order_by(PriceHistory.timestamp.desc())
            .limit(2)
            .all()
        )

        if len(history) < 2:
            continue 

        latest = history[0]
        previous = history[1]


        comparison = analyzer.compare(
            product_name=product.name,
            product_id=product.id,
            previous_price=previous.price,
            latest_price=latest.price,
            historical_low=historical_low
        )

        promo_service.create_sale_promotion(db, comparison)

    promo_service.commit(db)
