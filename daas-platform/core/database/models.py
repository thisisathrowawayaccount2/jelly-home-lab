from sqlalchemy import (
        Column,
        Integer,
        String,
        Float,
        Boolean,
        DateTime
)

from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)

    retailer = Column(String)

    upc = Column(
            String,
            unique=True,
            index=True
    )
    
    name = Column(String)

    brand = Column(String)

    image_url = Column(String)

    regular_price = Column(Float)

    sale_price = Column(Float)

    has_coupon = Column(Boolean, default=False)

    last_seen = Column(
            DateTime,
            default=datetime.utcnow
    )

    last_snapshot_at = Column(DateTime, nullable=True)


class Promotion(Base):
    __tablename__ = "promotions"

    id = Column(Integer, primary_key=True)

    product_id = Column(Integer)

    promotion_type = Column(String)

    title = Column(String)

    value = Column(Float)

    start_date = Column(DateTime)

    end_date = Column(DateTime)

    last_seen_at = Column(DateTime, nullable=True)

    active = Column(Boolean, default=True)

    baseline_price = Column(Float, nullable=True)



class PriceHistory(Base):
    __tablename__ = "price_history"

    id = Column(Integer, primary_key=True)

    product_id = Column(Integer)

    regular_price = Column(Float)

    sale_price = Column(Float)

    captured_at = Column(
            DateTime,
            default=datetime.utcnow
    )

class Coupon(Base):
    __tablename__ = "coupons"

    id = Column(Integer, primary_key=True)

    retailer = Column(String)

    coupon_id = Column(String)

    product_upc = Column(String)

    title = Column(String)

    description = Column(String)

    value = Column(Float)

    start_date = Column(DateTime)

    end_date = Column(DateTime)

    active = Column(Boolean, default=True)


class EngineState(Base):
    __tablename__ = "engine_state"

    id = Column(Integer, primary_key=True)
    last_run = Column(DateTime)
