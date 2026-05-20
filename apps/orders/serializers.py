import uuid
from decimal import Decimal

from django.db import transaction
from rest_framework import serializers

from apps.cart.models import CartItem
from apps.users.models import Address
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = "__all__"


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = "__all__"
        read_only_fields = ["user", "order_number", "status", "subtotal", "discount", "shipping_fee", "total"]


class CheckoutSerializer(serializers.Serializer):
    address_id = serializers.IntegerField()
    coupon_code = serializers.CharField(required=False, allow_blank=True)

    @transaction.atomic
    def create(self, validated_data):
        user = self.context["request"].user
        cart_items = CartItem.objects.select_for_update().filter(user=user).select_related("product", "variant")
        if not cart_items.exists():
            raise serializers.ValidationError("Cart is empty.")
        address = Address.objects.get(id=validated_data["address_id"], user=user)
        subtotal = sum((item.product.price + (item.variant.extra_price if item.variant else 0)) * item.quantity for item in cart_items)
        shipping_fee = Decimal("0.00") if subtotal >= Decimal("999.00") else Decimal("79.00")
        discount = Decimal("0.00")
        order = Order.objects.create(
            user=user,
            order_number=f"AC{uuid.uuid4().hex[:12].upper()}",
            shipping_address={
                "full_name": address.full_name,
                "phone": address.phone,
                "line1": address.line1,
                "line2": address.line2,
                "city": address.city,
                "state": address.state,
                "postal_code": address.postal_code,
                "country": address.country,
            },
            subtotal=subtotal,
            discount=discount,
            shipping_fee=shipping_fee,
            total=subtotal + shipping_fee - discount,
        )
        for item in cart_items:
            unit = item.product.price + (item.variant.extra_price if item.variant else 0)
            OrderItem.objects.create(
                order=order,
                product=item.product,
                variant=item.variant,
                product_name=item.product.name,
                sku=item.variant.sku if item.variant else "",
                quantity=item.quantity,
                unit_price=unit,
                total_price=unit * item.quantity,
            )
            if item.variant:
                item.variant.stock = max(item.variant.stock - item.quantity, 0)
                item.variant.save(update_fields=["stock"])
        cart_items.delete()
        return order

