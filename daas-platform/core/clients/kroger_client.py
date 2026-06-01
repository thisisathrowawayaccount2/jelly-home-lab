import time
import os 
import requests
from core.clients.kroger_transformer import transform_product
import base64

class KrogerClient:
    BASE_URL = "https://api.kroger.com/v1"

    def __init__(self):
        self.client_id = os.getenv("KROGER_CLIENT_ID")
        self.client_secret = os.getenv("KROGER_CLIENT_SECRET")

        self.access_token = None
        self.token_expiry = 0
    
    def authenticate(self):
        #reuse token if valid

        if self.access_token and time.time() < self.token_expiry:
            return self.access_token

        credentials = f"{self.client_id}:{self.client_secret}"
        encoded_credentials = base64.b64encode(
                credentials.encode()
        ).decode()

        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Authorization": f"Basic {encoded_credentials}"
        }

        payload = {
                "grant_type": "client_credentials",
                "scope": "product.compact profile.compact"
        }

        response = requests.post(
            f"{self.BASE_URL}/connect/oauth2/token",
            headers=headers,
            data=payload,
            timeout=10
        )

        print("AUTH STATUS:", response.status_code)
        print("AUTH BODY:", response.text)

        response.raise_for_status()

        data = response.json()

        self.access_token = data["access_token"]

        self.token_expiry = time.time() + data["expires_in"]

        return self.access_token


    def _requests(self, method="GET", path="", params=None):
        token = self.authenticate()

        url = f"{self.BASE_URL}{path}"

        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/json"
        }

        response = requests.request(
                method,
                url,
                headers=headers,
                params=params,
                timeout=10
        )

        response.raise_for_status()

        return response


    def fetch_products(self, query: str, store:str):
        token = self.authenticate()

        response = requests.get(
            f"{self.BASE_URL}/products",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json"
            },
            params={
                "filter.term": query,
                "filter.locationId": store
            }
        )

#        response = self._request(
#                method="GET",
#                path="/products",
#                params={
#                    "filter.term": query,
#                    "filter.locationId": store
#                }
#        )
        
        response.raise_for_status()

        data = response.json()

        products = data.get("data", [])

        return products

    def fetch_locations(self, zip_code: str, limit: int = 5):
        token = self.authenticate

        response = requests.get(
            f"{self.BASE_URL}/locations",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json"
            },
            params={
                "filter.zipCode.near": zip_code,
                "filter.limit": limit
            },
            timeout=10
        )

        response.raise_for_status()

        data = response.json

        return data.get("data", [])


    def fetch_coupons(self, store: str):
        #simulate external data call
        time.sleep(1)

        return {
            "store": store,
            "coupons": []
        }
