from sqlalchemy.orm import Session

from core.database.models import (
        Product,
        PriceHistory
)

class ProductIngestor:
    def _resolve_price(self, product_data: dict):
        items = product_data.get("items", [])

        if not items:
            return None, None

        price_data = items[0].get("price", {})

        regular = price_data.get("regular")
        promo = price_data.get("promo") or price_data.get("sale")

        return reguar, promo

    def ingest_product(
            self,
            db: Session,
            retailer: str,
            product_data: dict,
    ):
        upc = product_data.get("upc")

        existing = (
            db.query(Product)
            .filter(Product.upc == upc)
            .first()
        )

        regular_price, sale_price = self._resolve_price(product_data)

        image_url = Non

        images = product_data.get("images", [])

        if images:
            sizes = images[0].get("sizes", [])
            if sizes:
                image_url = sizes[0].get("url")
        
        if not existing:
            product = Product(
                retailer=retailer,
                upc=upc,
                name=product_data.get("description"),
                brand=product_data.get("brand"),
                image_url=image_url,
                regualr_price=regular_price,
                sale_price=sale_price
            )

            db.add(product)
            db.flush() # important: get ID without commit

        else:
            product = existing
            product.regular_price = regular_price
            product.sale_price = sale_price

        history = PriceHistory(
            product_id=product.id,
            regular_price=regular_price,
            sale_price=sale_price
        )

        db.add(history)
        db.commit()

        return product
