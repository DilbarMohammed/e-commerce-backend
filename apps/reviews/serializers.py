from rest_framework import serializers

from .models import Review


class ReviewSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Review
        fields = ["id", "product", "user_name", "rating", "title", "body", "is_approved", "verified_purchase", "created_at"]
        read_only_fields = ["user_name", "is_approved", "verified_purchase"]

