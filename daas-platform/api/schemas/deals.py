from pydantic import BaseModel

class DealOut(BaseModel):
    product: str
    regular_price: float
    sale_price: float
    savings: float
    percent_off: float
