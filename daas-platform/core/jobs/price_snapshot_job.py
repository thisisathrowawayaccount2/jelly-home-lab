import time
from core.clients.kroger_client import KrogerClient
from core.database.models import Product, PriceHistory
from datetime import datetime, timedelta
from core.services.deal_service import evaluate_product_deals
from core.services.kroger_cache import KrogerCache
import redis

class PriceSnapshotJob:
    def __init__(self, db):
        self.db = db
        self.client = KrogerClient()

        self.cache = KrogerCache(
            redis_client=redis.Redis(host="redis", port=6379, decode_responses=True),
            ttl_seconds=900
        )

    def run(self):
        cutoff = datetime.utcnow() - timedelta(minutes=15)

        products = (
            db.query(Product)
            .filter(
                (Product.last_snapshot_at == None) |
                (Product.last_snapshot_at < cutoff)
            )
            .limit(200)
            .all()
        )

        for product in products:
            self.snapshot_product(product)

        self.db.commit()

    def snapshot_product(self, product):
        """
        Snapshot a single product's current price state. 
        """
        
        try:
            raw = self.client.fetch_product_by_id(
                product_id=product.upc,
                store_id="03500534",
                cache=self.cache
            )

            items = raw.get("items", [])
            if not items:
                return
            
            price = items[0].get("price", {})

            snapshot = PriceHistory(
                product_id=product.id,
                regular_price=price.get("regular"),
                sale_price=price.get("promo")
            )

            self.db.add(snapshot)
        
        except Exception as e:
            print(f"[SNAPSHOT ERROR] product={product.id}: {e}")