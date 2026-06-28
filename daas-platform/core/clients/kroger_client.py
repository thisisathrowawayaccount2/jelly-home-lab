import time
import os 
import requests
from core.clients.kroger_transformer import transform_product
import base64
import json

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

        self.token_expiry = time.time() + int(data["expires_in"]) - 60

        return self.access_token


    def _request(self, method="GET", path="", params=None):
        token = self.authenticate()

        url = f"{self.BASE_URL}{path}"

        return requests.request(
            method, 
            url,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json"
            },
            params=params,
            timeout=10
        )


    def fetch_products(self, query: str, store:str):

        response = self._request(
            method="GET",
            path="/products",
            params={
                "filter.term": query,
                "filter.location": store
            }
        )
       
        response.raise_for_status()
        data = response.json()
        # DEBUG 
        if data.get("data"):
            print("RAW PRODUCT SAMPLE:")
            print(json.dumps(data["data"][0], indent=2)[:2000])

        response.raise_for_status()
        return response.json().get("data", [])

    def fetch_locations(self, zip_code: str, limit: int = 5):
        repsonse = self._request(
            method="GET",
            path="/locations",
            params={
                "filter.zipCode.near": zip_code,
                "filter.limit": limit
            }
        )

        response.raise_for_status()
        return repsonse.json().get("data", [])

    def fetch_coupons(self, store: str):
        #simulate external data call
        time.sleep(1) # placeholder until real endpoint logic is built

        return {
            "store": store,
            "coupons": [],
        }

    def fetch_product_by_id(self, product_id: str, store_id: str = None):
        params = {}
        
        if store_id:
            params["filter.locationId"] = store_id

        response = self._request(
            method="GET",
            path=f"/products/{product_id}",
            params=params if params else None
        )

        response.raise_for_status()
        return response.json()
