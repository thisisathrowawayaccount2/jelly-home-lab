from core.engine.deal_engine import DealEngine
from core.database.database import SessionLocal

def evaluate_product_deals(product_id: int):
    db = SessionLocal()

    try:
        engine = DealEngine()
        engine.run_for_product(db, product_id)
        db.commit()
    finally:
        db.close()
