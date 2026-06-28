from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from models import Product, PriceHistory

router = APIRouter()

@router.get("/deals")
def get_deals(db: Session):
    
    results - []

    products = db.query(Product).all()

    for product in products:
        
        history = (
            db.query(PriceHistory)
            .filter(PriceHistory.product_id == product_id)
            .order_by(PriceHistory.timestamp.desc())
            .limit(2)
            .all()
        )

        if len(history) < 2:
            continue

        latest = history[0]
        previous = history[1]

        if latest.price >= previous.price:
            continue

        savings = previous.price - latest.price
        percent_off = (savings / previous.price) * 100

        results.append({
            "product": product.name,
            "regular_price": float(previous.price),
            "sale_price": float(latest.price),
            "savings": float(savings),
            "percent_off": round(float(percent_off), 1)
        })

        return results
