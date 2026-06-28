class ProductNormalizer:
    def normalize(self, raw: dict) -> dict:
        items = raw.get("items", [])

        regular = None
        promo = None

        if items and isinstance(items[0], dict):
            price = items[0].get("price", {})
            regular = price.get("regular")
            promo = price.get("promo")

        images = raw.get("images", [])

        image_url = None

        if images:
            sizes = images[0].get("sizes", [])
            if sizes:
                image_url = sizes[0].get("url")

        return {
            "product_id": raw.get("productId"),
            "upc": raw.get("upc"),
            "name": raw.get("description"),
            "brand": raw.get("brand"),
            "image_url": image_url,
            "regular_price": regular_price,
            "sale_price": promo,
        }

