from core.clients.kroger_client import KrogerClient
from core.database.database import SessionLocal
from core.services.product_ingestor import ProductIngestor
from core.services.kroger_price_extractor import extract_price, extract_savings
import json

SEARCH_TERM = "milk"
STORE_ID = "03500534"

def run_test():
    client = KrogerClient()
    db = SessionLocal()
    ingestor = ProductIngestor()

    print("Fetching products...")

    products = client.fetch_products(SEARCH_TERM, STORE_ID)

    print(type(products))
    print(products)
    
    print("Products returned:", len(products))

    if products:
        p = products[0]

        print("\nTOP LEVEL KEYS:")
        print(p.keys())
        
        print("\nITEMS:")
        print(json.dumps(
            p.get("items"),
            indent=2
        ))

    print(f"Got {len(products)} products")

    sample = products[0]

    print("\n SAMPLE RAW PRODUCT KEYS:")
    print(sample.keys())

    price = extract_price(sample)
    savings = extract_savings(sample)

    print("\n EXTRACTED PRICE:")
    print(price)

    print("\n EXTRACTED SAVINGS")
    print(savings)

    print("\n INGESTING SAMPLE PRODUCT...")

    sample["price"] = price
    sample["savings"] = savings

    product = ingestor.ingest_product(
        db, 
        "kroger",
        sample
    )

    print("\n INGESTED PRODUCT:")
    print("ID:", product.id)
    print("UPC:", product.upc)
    print("Regular:", product.regular_price)
    print("Sale:", product.sale_price)

    print("\n CHECK PRICE HISTORY...")

    from core.database.models import PriceHistory

    history = (
        db.query(PriceHistory)
        .filter(PriceHistory.product_id == product.id)
        .order_by(PriceHistory.captured_at.desc())
        .first()
    )

    print("\n LATEST PRICE HISTORY ROW:")
    print(history)

if __name__ == "__main__":
    run_test()

    
