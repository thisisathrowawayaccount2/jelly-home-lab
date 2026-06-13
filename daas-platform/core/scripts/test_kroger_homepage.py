import requests

r = requests.get(
    "https://www.kroger.com",
    timeout=15
)

print(r.status_code)
print(len(r.text))
