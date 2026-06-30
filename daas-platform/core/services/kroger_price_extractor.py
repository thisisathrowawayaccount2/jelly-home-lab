def extract_price(product: dict) -> dict:
    """
    Extract pricing from a Kroger payload. 
    """
    items = product.get("items") or []

    if not isinstance(items, list):
        return {"regular": None, "promo":None, "unit": None}

    #prioritize curbside if available
    preferred = None

    for item in items:
        if not isinstance(item, dict):
            continue

        price = item.get("price")
        if not price:
            continue

        fulfillment = item.get("fulfillment") or {}

        if fulfillment.get("curbside"):
            preferred = item
            break

    if not preferred:
        print(
            f"[PRICE MISSING] "
            f"UPC={product.get('upc')} "
            f"DESC={product.get('description')}" 
        )
        
        return {
            "regular": None,
            "promo": None,
            "unit": None,
        }

    price_source = preferred.get("price") or {}
    
    return {
        "regular": price_source.get("regular"),
        "promo": price_source.get("promo"),
        "unit": price_source.get("unit"),
    }

def extract_savings(product: dict):
    """
    Derive savings from regular/promo pricing.
    """

    price = extract_price(product)

    regular = price.get("regular")
    promo = price.get("promo")

    if regular is None or promo is None:
        return {
            "amount": None,
            "price": None,
        }

    try:
        amount = regular - promo
        percent = round((amount / regular) * 100, 2)

        return {
            "amount": amount,
            "percent": percent
        }

    except Exception:
        return {
            "amount": None,
            "percent": None
        }



