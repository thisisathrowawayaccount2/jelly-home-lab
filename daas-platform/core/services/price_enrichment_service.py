import time 
from sqlalchemy.orm import Session
from core.database.models import PriceHistory
from core.clients.kroger_client import KrogerClient

class PriceEnrichmentService:
    def __init__(self):
        self.client = KrogerClient()

    def enrich_product_price(self, db, product):
        """
        Fetch latest pricing for a product and store in price_history.
        """
        client = KrogerClient()
        

        try:
            # Fetch pricing data (NOT product details)
            pricing_data = client.fetch_price_by_upc(product.upc)

            if not pricing_data:
                return None
            
            # Normalize
            regular = self._extract_regular(pricing_data)
            sale = self._extract_sale(pricing_data)

            # Write price history ALWAYS
            history = PriceHistory(
                product_id=product.id,
                regular_price=regular,
                sale_price=sale
            )
            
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
