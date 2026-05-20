from django.contrib.auth import authenticate, get_user_model
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Address

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    referral_code = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ["id", "username", "email", "phone", "password", "referral_code"]

    def create(self, validated_data):
        referral_code = validated_data.pop("referral_code", "")
        user = User.objects.create_user(**validated_data)
        if referral_code:
            from apps.memberships.models import Referral

            referrer = User.objects.filter(referral_code=referral_code).first()
            if referrer and referrer != user:
                Referral.objects.create(referrer=referrer, referred=user)
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(username=attrs["email"], password=attrs["password"])
        if not user:
            raise serializers.ValidationError("Invalid email or password.")
        refresh = RefreshToken.for_user(user)
        return {"access": str(refresh.access_token), "refresh": str(refresh), "user": UserSerializer(user).data}


class UserSerializer(serializers.ModelSerializer):
    membership = serializers.SerializerMethodField()
    wallet_balance = serializers.DecimalField(source="wallet.balance", max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "email", "phone", "avatar", "email_verified", "referral_code", "membership", "wallet_balance"]
        read_only_fields = ["email", "email_verified", "referral_code"]

    def get_membership(self, obj):
        membership = getattr(obj, "membership", None)
        if not membership:
            return None
        return {
            "tier": membership.tier,
            "cashback_percent": membership.cashback_percent,
            "lifetime_spend": membership.lifetime_spend,
            "reward_points": membership.reward_points,
        }


class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = "__all__"
        read_only_fields = ["user"]

