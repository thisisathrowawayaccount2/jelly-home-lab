from dataclasses import dataclass

from typing import Optional, List

@dataclass
class Product:
    product_id: str
    upc: str
    name: str
    brand: Optional[str]
    categories: List[str]
    image_url: Optional[str]
    description: Optional[str] = None


@dataclass
class ProductDTO:
    product_id: str
    upc: Optional[str]
    name: str
    brand: Optional[str]
    categories: List[str]

    image_url: Optional[str]
    description: Optional[str]

    price: Dict[str, Optional[float]]
    savings: Dict[str, Optional[float]]
