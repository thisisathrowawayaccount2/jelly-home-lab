from core.services.kroger_price_extractor import (
        extract_price,
        extract_savings
)

def extract_image(product: dict) -> str | None:
    images = product.get("images", [])
    if not images:
        return None

    #set front image perference
    for img in images:
        if img.get("perspective") == "front":
            return img["sizes"][0]["url"]


    #fallback
    return images[0]["sizes"][0]["url"]



def transform_product(product: dict) -> dict:

    if not isinstance(product, dict):
        return {}

    price = extract_price(product)
    savings = extract_savings(product)

    # -- ID Handling -- 
    product_id = (
            product.get("product_id")
            or product.get("productId")
            or product.get("upc")
    )

    # -- Name Handling --
    name = (
        product.get("name")
        or product.get("description")
        or product.get("productDescription")
    )

    # -- Categories Safety --
    categories = product.get("categories") or []
    if not isinstance(categories, list):
        categories = []

    return {
        "product_id": product_id,
        "upc": product.get("upc"),
        "name": name,
        "brand": product.get("brand"),
        "categories": categories,
        
        "image_url": extract_image(product),
        "description": product.get("description") or product.get("receiptDescription"),
        
        "price": price,
        "savings": savings
    }
