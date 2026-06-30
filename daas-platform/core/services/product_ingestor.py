from sqlalchemy.orm import Session
from core.database.models import (
        Product,
        PriceHistory
)

from sqlalchemy.orm import Session

from core.database.models import (
    Product,
    PriceHistory
)


class ProductIngestor:
    """
    Creates and or updates a Product record and writes
    a corresponding PriceHistory snapshot.
    """

    def ingest_product(
        self,
        db: Session,
        retailer: str,
        product_data: dict
    ):
        print("\n [INGESTOR DEBUG]")
        print(product_data)

        upc = product_data.get("upc")

        # Extract normalized pricing
        regular_price = (
            product_data.get("regular_price")
            or (product_data.get("price") or {}).get("regular")
        )

        sale_price = (
            product_data.get("sale_price")
            or (product_data.get("price") or {}).get("regular")
        )

        
        # Lookup existing product
        product = (
            db.query(Product)
            .filter(Product.upc == upc)
            .first()
        )

        # Create product
        if not product:
            product = Product(
                retailer=retailer,
                upc=upc,
                name=product_data.get("name"),
                brand=product_data.get("brand"),
                image_url=product_data.get("image_url"),
                regular_price=regular_price,
                sale_price=sale_price,
            )

            db.add(product)

        # Update product
        else:
            product.name = (
                product_data.get("name")
                or product.name
            )
            product.brand = (
                product_data.get("brand")
                or product.brand
            )
            product.image_url = (
                product_data.get("image_url")
                or product.image_url
            )
            product.regular_price = regular_price
            product.sale_price = sale_price

        # Save product first
        db.commit()
        db.refresh(product)

        # Record historical snapshot
        history = PriceHistory(
            product_id=product.id,
            regular_price=regular_price,
            sale_price=sale_price
        )

        db.add(history)
        db.commit()

        return product
