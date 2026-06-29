from core.clients.kroger_client import KrogerClient
from core.services.kroger_price_extractor import extract_price, extract_savings
import json

UPC = "0001111042908"
STORE = "03500534"

def run():
    client = KrogerClient()

    products = client.fetch_products(UPC, STORE)

    print("\nRAW COUNT:", len(products))
    p = products[0]

    price = extract_price(p)
    savings = extract_savings(p)

    print("\nEXTRACTED PRICE:", price)
    print("EXTRACTED SAVINGS:", savings)

if __name__ == "__main__":
    run()

