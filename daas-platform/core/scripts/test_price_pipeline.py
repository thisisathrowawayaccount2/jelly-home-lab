import json
from core.clients.kroger_client import KrogerClient
from core.database.database import SessionLocal
from core.database.models import PriceHistory
from core.services.kroger_price_extractor import (
    extract_price,
    extract_savings
)
from core.services.product_ingestor import ProductIngestor
from core.services.product_normalizer import ProductNormalizer

SEARCH_TERM = "cheese"
STORE_ID = "03500534"

def run_test():
    client = KrogerClient()
    normalizer = ProductNormalizer()
    ingestor = ProductIngestor()
    db = SessionLocal()

    try:
        print("\n======= FETCH =======")

        products = client.fetch_products(
            SEARCH_TERM,
            location_id=STORE_ID
        )

        print(f"Products returned: {len(products)}")

        if not products:
            print("No products returned")
            return
        
        for raw in products[:10]:
            normalized = normalizer.normalize(raw)
            product = ingestor.ingest_product(
                db=db,
                retailer="kroger",
                product_data=normalized
            )

            print(
                product.upc,
                product.name,
                product.regular_price,
                product.sale_price
            )

        print("\n======= RAW PRODUCT =======")
        print("UPC:", raw.get("upc"))
        print("Description:", raw.get("description"))

        print("\nITEMS:")
        print(json.dumps(
            raw.get("items"),
            indent=2
        ))

        print("\n======= PRICE EXTRACTION =======")

        price = extract_price(raw)
        savings = extract_savings(raw)

        print("Price:", price)
        print("Savings:", savings)

        print("\n======= NORMALIZATION =======")

        normalized = normalizer.normalize(raw)

        print(json.dumps(
            normalized,
            indent=2
        ))

        print("\n======= DATABASE INGEST =======")

        product = ingestor.ingest_product(
            db=db,
            retailer="kroger",
            product_data=normalized
        )

        print("Product ID:", product.id)
        print("UPC:", product.upc)
        print("Name:", product.name)
        print("Regular:", product.regular_price)
        print("Sale:", product.sale_price)

        print("\n======= PRICE HISTORY =======")

        history = (
            db.query(PriceHistory)
            .filter(
                PriceHistory.product_id == product.id
            )
            .order_by(
                PriceHistory.captured_at.desc()
            )
            .first()
        )

        if history:
            print(
                json.dumps(
                    {
                        "product_id": history.product_id,
                        "regular_price": history.regular_price,
                        "sale_price": history.sale_price,
                        "captured_at": str(
                            history.captured_at
                        ),
                    },
                    indent=2
                )
            )
        else:
            print("No price history found.")
        
    finally:
        db.close()

if __name__ == "__main__":
    run_test()
