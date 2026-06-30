from core.clients.kroger_client import KrogerClient
from core.database.database import SessionLocal
from core.services.product_ingestor import ProductIngestor

client = KrogerClient()

db = SessionLocal()

ingestor = ProductIngestor()


SEARCH_TERMS = [
        "milk",
        "eggs",
        "bread",
        "cheese",
        "buter",
        "chicken",
        "beef",
        "cereal",
        "coffee",
        "soda"
]

total = 0

for term in SEARCH_TERMS:
    try:
        products = client.fetch_products(
            term,
            location_id="03500534"
        )   

        total += len(products)
        
        print(f"{term}: {len(products)} products")


        for product in products:
            ingestor.ingest_product(
                    db,
                    "kroger",
                    product
        )
    except Exception as e:
        print(f"Failed importing {term}: {e}")

