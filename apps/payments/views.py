from django.db import transaction
from rest_framework import decorators, permissions, response, status, viewsets

from apps.memberships.services import award_order_cashback
from apps.orders.models import Order
from .models import Payment
from .serializers import PaymentSerializer
from .services import create_razorpay_order, razorpay_client


class PaymentViewSet(viewsets.ModelViewSet):
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Payment.objects.filter(order__user=self.request.user)

    @decorators.action(detail=False, methods=["post"])
    def create_order(self, request):
        order = Order.objects.get(id=request.data["order_id"], user=request.user)
        method = request.data.get("method", Payment.Method.RAZORPAY)
        payment, _ = Payment.objects.get_or_create(order=order, defaults={"method": method, "amount": order.total})
        if method == Payment.Method.COD:
            payment.status = Payment.Status.AUTHORIZED
            payment.save(update_fields=["method", "status"])
            return response.Response(PaymentSerializer(payment).data)
        gateway_order = create_razorpay_order(order)
        payment.method = Payment.Method.RAZORPAY
        payment.razorpay_order_id = gateway_order["id"]
        payment.save(update_fields=["method", "razorpay_order_id"])
        return response.Response({"payment": PaymentSerializer(payment).data, "razorpay": gateway_order})

    @decorators.action(detail=False, methods=["post"])
    @transaction.atomic
    def verify(self, request):
        payment = Payment.objects.select_for_update().get(razorpay_order_id=request.data["razorpay_order_id"], order__user=request.user)
        payload = {
            "razorpay_order_id": request.data["razorpay_order_id"],
            "razorpay_payment_id": request.data["razorpay_payment_id"],
            "razorpay_signature": request.data["razorpay_signature"],
        }
        razorpay_client().utility.verify_payment_signature(payload)
        payment.razorpay_payment_id = payload["razorpay_payment_id"]
        payment.razorpay_signature = payload["razorpay_signature"]
        payment.status = Payment.Status.CAPTURED
        payment.save()
        payment.order.status = Order.Status.PAID
        payment.order.save(update_fields=["status"])
        award_order_cashback(payment.order)
        return response.Response(PaymentSerializer(payment).data, status=status.HTTP_200_OK)

