import urllib.request
import json
from core.clients.kroger_client import KrogerClient 
from core.clients.kroger_transformer import transform_product
from core.services.kroger_price_extractor import (
        extract_price,
        extract_savings
)
from core.handlers.deal_handler import handle_deal_analysis
from core.database.database import SessionLocal
from core.services.product_ingestor import ProductIngestor
from core.services.product_normalizer import ProductNormalizer

DEFAULT_STORE_ID = "03500534"
kroger = KrogerClient()

client = KrogerClient()
normalizer = ProductNormalizer()
ingestor = ProductIngestor()

JOB_HANDLERS = {}

def job_handler(job_type):
    def wrapper(func):
        JOB_HANDLERS[job_type] = func
        return func
    return wrapper

@job_handler("fetch_url")
def handle_fetch_url(job):
    url = job.get("url")

    if not url:
        raise Exception("Missing url")
    
    with urllib.request.urlopen(url, timeout=10) as response:
         data = response.read()
         content_type = response.headers.get("Content-Type", "")
    try:
        parsed = json.loads(data)
    except Exception:
        parsed = data.decode("utf-8")

    return {
        "url": url, 
        "content_type": content_type,
        "data": parsed
    }


@job_handler("fetch_coupons")
def handle_fetch_coupons(job):
    store = job.get("store")

    auth = kroger.authenticate()

#    data = kroger.fetch_coupons(store)

    coupons_response = kroger.fetch_coupons(store)

    coupons = coupons_response.get("coupons", [])

    return {
        "store": store,
        "auth_used": bool(auth),
        "coupon_count": len(coupons) if coupons else 0,
        "coupons": coupons
    }

@job_handler("search_products")
def handle_search_products(job):
    db = SessionLocal()

    try:
        payload = job.get("payload", {})
        query = payload.get("query")
        
        location_id = payload.get("locationId", DEFAULT_STORE_ID)

        if not query:
            raise Exception("Missing query")

        raw_products = client.fetch_products(query, location_id=DEFAULT_STORE_ID)

        normalized_products = [
            normalizer.normalize(p)
            for p in raw_products
        ]

        results = []

        for product in normalized_products:
            result = ingestor.ingest_product(
                db=db,
                retailer="kroger",
                product_data=product
            )

            results.append(result.id)

        return {
            "query": query,
            "count": len(results),
            "product_ids": results
        }

        finally:
            db.close()

@job_handler("deal_analysis")
def handle_deal_analysis(job):
    db = SessionLocal()

    try: 
        engine = DealEngine()
        engine.run(db)

        return {
            "status": "success",
            "message": "Deal analysis complete"
        }

    except Exception as e:
        db.rollback()
        raise e

    finally:
        db.close()
