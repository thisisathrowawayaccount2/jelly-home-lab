from core.clients.kroger_coupon_client import KrogerCouponClient

client = KrogerCouponClient()

data = client.get_coupons("800000235650")

print(data)
