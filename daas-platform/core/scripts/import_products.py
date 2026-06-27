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
    products = client.fetch_products(
        term,
        "03500534"
    )

    total += len(products)

    for product in products:
        ingestor.ingest_product(
                db,
                "kroger",
                product
        )
print (f"FOUND {total} PRODUCTS")
