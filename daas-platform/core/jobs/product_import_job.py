from core.clients.kroger_client import KrogerClient
from core.database.database import SessionLocal 
from core.services.product_ingestor import ProductIngestor

SEARCH_TERMS = [
    "milk", "eggs", "bread", "cheese", "butter",
    "chicken", "beef", "coffee", "soda"
]

def run_import():
    client = KrogerClient()
    ingestor = ProductIngestor()

    db = SessionLocal()

    token = client.authenticate()
    print("AUTH OK")

    for term in SEARCH_TERMS:
        print(f"SEARCHING: {term}")

        products = client.fetch_products(term, "03500534")

        print(f"FOUND {len(products)} products")

        for product in products:
            ingestor.ingest_product(
                db=db,
                retailer="kroger",
                product_data=product
            )

    db.close()

    print("IMPORT COMPLETE")
