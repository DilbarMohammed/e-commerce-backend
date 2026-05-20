from django.utils import timezone
from rest_framework import serializers

from apps.catalog.serializers import ProductSerializer, ProductVariantSerializer
from .models import CartItem, Coupon, WishlistItem


class CartItemSerializer(serializers.ModelSerializer):
    product_detail = ProductSerializer(source="product", read_only=True)
    variant_detail = ProductVariantSerializer(source="variant", read_only=True)
    line_total = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = ["id", "product", "variant", "quantity", "product_detail", "variant_detail", "line_total"]
        read_only_fields = ["id"]

    def get_line_total(self, obj):
        price = obj.product.price + (obj.variant.extra_price if obj.variant else 0)
        return price * obj.quantity


class WishlistSerializer(serializers.ModelSerializer):
    product_detail = ProductSerializer(source="product", read_only=True)

    class Meta:
        model = WishlistItem
        fields = ["id", "product", "product_detail", "created_at"]


class CouponSerializer(serializers.ModelSerializer):
    is_valid_now = serializers.SerializerMethodField()

    class Meta:
        model = Coupon
        fields = "__all__"

    def get_is_valid_now(self, obj):
        now = timezone.now()
        return obj.is_active and obj.starts_at <= now <= obj.ends_at and (obj.max_uses == 0 or obj.used_count < obj.max_uses)

