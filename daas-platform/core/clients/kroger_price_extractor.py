def extract_price(product: dict) -> dict:
    """
    Extract pricing safely from Kroger product structure. 
    supports both:
    - product["items"][0]["price"]
    - product["price"]
    """
    
    price_source = {}

    # Case 1: nested items format
    items = product.get("items") or []
    if items and isinstance(items, list):
        price_source = items[0].get("price") or {}

    # Case 2: direct price field
    elif isinstance(product.get("price"), dict):
        price_source = product.get("price") or {}

    return {

        "regular": price_source.get("regular"),
        "promo": price_source.get("promo"),
        "unit": price_source.get("unit")
    }

def extract_savings(product: dict) -> dict:
    """
    Derive savings if available or compute if missing
    """

    price = extract_price(product)

    regular = price.get("regular")
    promo = price.get("promo")

    if not regular or not promo:
        return {
            "amount": None,
            "percent": None
        }

    try: 
        savings_amount = regular - promo
        savings_percent = round((savings_amount / regular) * 100, 2)

        return {
            "amount": savings_amount,
            "percent": savings_percent
        }
        
    except Exception:
        return {
            "amount": None,
            "percent": None
        }
