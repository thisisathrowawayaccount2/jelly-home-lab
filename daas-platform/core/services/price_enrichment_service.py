import time 
from sqlalchemy.orm import Session
from core.database.models import PriceHistory
from core.clients.kroger_client import KrogerClient

class PriceEnrichmentService:
    def __init__(self):
        self.client = KrogerClient()

    def enrich_product_price(self, db: Session, product):
        """
        Fetch latest pricing for a product and store in price_history.
        """

        try:
            #data = self.client.fetch_product_by_id(product.upc)

            price_data = self._extract_price(data)

            history = PriceHistory(
                product_id=product.id,
                regular_price=price_data["regular"],
                sale_price=price_data["sale"]
            )
            
            if not price_data["regular"] and not price_data["sale"]:
                print("[WARNING] No price returned for UPC:", product.upc)
                print("RAW RESPONSE KEYS:", data.keys())

            db.add(history)
            db.commit()

            return history
        
        except Exception as e:
            print(f"[PRICE ENRICHMENT ERROR] UPC={product.upc} error={e}")
            db.rollback()
            return None

    def _extract_price(self, product_data: dict):
        """
        Normalize Kroger pricing formats.
        """

        items = product_data.get("items", [])

        if not items:
            return {"regular": None, "sale": None}

        price = (items[0].get("price") or {})

        return {
            "regular": (
                price.get("regular")
                or price.get("regularPrice")
                or price.get("price")
            ),
            "sale": (
                price.get("promo")
                or price.get("sale")
                or price.get("salePrice")
            )
        }
