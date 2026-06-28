from sqlalchemy.orm import Session

from core.database.models import (
        Product,
        PriceHistory
)

class ProductIngestor:

    def ingest_product(self, db, retailer: str, product_data: dict):
        upc = product_data.get("upc")

        product = (
            db.query(Product)
            .filter(Product.upc == upc)
            .first()
        )

        if not product:
            product = Product(
                retailer=retailer,
                upc=upc,
                name=product_data.get("name"),
                brand=product_data.get("brand"),
                image_url=product_data.get("image_url"),
                regular_price=product_data.get("regular_price"),
                sale_price=product_data.get("sale_price"),
            )

            db.add(product)

        else:
            product.regular_price = product_data.get("regular_price")
            product.sale_price = product_data.get("sale_price")

        db.commit()
        db.refresh(product)

        # ALWAYS write history (even in NULL state)
        history = PriceHistory(
            product_id=product.id,
            regular_price=product_data.get("regular_price"),
            sale_price=product_data.get("sale_price")
        )

        db.add(history)
        db.commit()

        return product
