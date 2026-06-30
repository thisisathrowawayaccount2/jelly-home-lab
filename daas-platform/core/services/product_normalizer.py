from core.services.kroger_price_extractor import extract_price

class ProductNormalizer:
    """
    Normalizes raw Kroger products into the canonical
    product structure used by ingestion.

    Pricing extraction is delegated entirely to 
    kroger_price_extractor.py.
    """

    def normalize(self, raw: dict) -> dict:
        price = extract_price(raw)
        
        images = raw.get("images") or []

        items = raw.get("items", [])

        image_url = None

        if images:
            sizes = images[0].get("sizes") or []
            if sizes:
                image_url = sizes[0].get("url")
        
        return {
            "product_id": raw.get("productId"),
            "upc": raw.get("upc"),
            "name": raw.get("description"),
            "brand": raw.get("brand"),
            "image_url": image_url,
            "regular_price": price.get("regular"),
            "sale_price": price.get("promo")
        }