class PriceExtractor:
    @staticmethod
    def extract(product_json):
        try:
            data = product_json.get("data", {})
            price = data.get("data", {})

            return {
                "regular": price.get("regularPrice"),
                "sale": price.get("promoPrice"),
                "unit": price.get("unitPrice"),
            }

        except Exception:
            return {
                "regular": None,
                "sale": None,
                "unit": None,
            }
