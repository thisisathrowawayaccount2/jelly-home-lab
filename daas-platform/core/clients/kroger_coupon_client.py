import requests

class KrogerCouponClient:
    
    def __init__(self):
        self.session = requests.Session()

    def get_coupons(self, coupon_number):
        req = requests.Request(
            "GET", 
            "https://www.kroger.com/atlas/v1/savings-coupons/v1/coupons",
            params={
                "filter.krogerCouponNumber": coupon_number,
                "filter.type": "standard",
                "projections": "coupons.full"
            }
        )

        prepared = self.session.prepare_request(req)

        print("URL:")
        print(prepared.url)

        response = self.session.send(
            prepared,
            timeout=15
        )

        print("STATUS:". response.status.code)

        return response.json()
