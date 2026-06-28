from core.database.database import SessionLocal

def handle_deal_analysis(job=None):
    from core.engine.deal_engine import DealEngine

    db = SessionLocal()

    try: 
        engine = DealEngine()
        engine.run(db)

    except Exception as e:
        db.rollback()
        raise e

    finally: 
        db.close()
