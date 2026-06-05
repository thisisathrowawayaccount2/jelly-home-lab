from sqlalchemy.orm import Session

from core.database.models import (
        Product,
        PriceHistory
)

class ProductIngestor:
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

        image_url = None

        regular_price = None

        sale_price = None 

        items = product_data.get("items", [])

        if items:
            price_data = items[0].get("price", {})

            regular_price = price_data.get("regular")
            sale_price = price_data.get("promo")
            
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
                regular_price=regular_price,
                sale_price=sale_price
            )
            
            db.add(product)
            db.commit()
            db.refresh(product)
        
        else:

            product = existing

            product.regular_price = regular_price
            product.sale_price = sale_price

            db.commit()
        
        history = PriceHistory(
            product_id=product.id,
            regular_price=regular_price,
            sale_price=sale_price
        )

        db.add(history)
        db.commit()

        return product

