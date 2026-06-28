from sqlalchemy import Column, Integer, String, Numeric, ForeignKey, DateTime
from datetime import datetime
from db.base import Base

class Promotion(Base):
    __tablename__ = "promotions"

    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("products.id"))

    promotion_type = Column(String) # "sale"
    title = Column(String)

    value = Column(Numeric(10, 2)) # savings amount
    percent_off = Column(Numeric(5, 2))

    created_at = Column(DateTime, default=datetime.utcnow)
