import razorpay
from django.conf import settings


def razorpay_client():
    return razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))


def create_razorpay_order(order):
    client = razorpay_client()
    return client.order.create({
        "amount": int(order.total * 100),
        "currency": "INR",
        "receipt": order.order_number,
        "payment_capture": 1,
    })

