from dataclasses import dataclass
from typing import Optional, List
from decimal import Decimal

@dataclass
class PriceDiff:
    product_id: int

    previous_regular: float
    latest_regular: float

    previous_sale: float | None
    latest_sale: float | None

    savings: float
    percent_off: float

    is_price_drop: bool
    is_new_low: bool


class PriceAnalyzer:
    """
    Responsible for analyzing price changes between snapshots.
    """
    def compare(self, product_name: str, product_id: int, 
                previous_price: Decimal,
                latest_price: Decimal,
                historical_low: Optional[Decimal] = None) -> PriceComparison:

        savings = previous_price - latest_price if latest_price < previous_price else Decimal("0")

        percent_off = 0.0
        if previous_price > 0 and savings >0:
            percent_off = float((savings / previous_price) * 100)

        is_price_drop = latest_price < previous_price
        is_sale = is_price_drop
        is_new_low = historical_low is not None and latest_price <= historical_low

        return PriceComparison(
                product_id=product_id,
                product_name=product_name,
                previous_price=previous_price,
                latest_price=latest_price,
                savings=savings,
                percent_off=round(percent_off, 2),
                is_sale=is_sale,
                is_price_drop=is_price_drop,
                is_new_low=is_new_low
        )


    def analyze(self, prev, latets, historical_low=None)

        prev_price = prev.sale_price or prev.regular_price
        latest_price = latest.sale_price or latest.regular_price

        savings = max(prev_price - latest_price, 0)

        percent_off = 0.0 
        if prev_price > 0 and savings > 0:
            percent_off = (savings / prev_price) * 100

        return PriceDiff(

            product_id=latest.product_id,
            previous_regular=prev.regular_price,
            latest_regular=latest.regular_price,

            previous_sale=prev.sale_price,
            latest=latest.sale_price,

            savings=round(savings, 2),
            percent_off=round(percent_off, 2),

            is_price_drop=latest_price < prev_price,
            is_new_low=historical_price is not None and latest_price <= historical_low
        )
