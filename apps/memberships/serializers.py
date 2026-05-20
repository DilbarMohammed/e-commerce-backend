from rest_framework import serializers

from .models import CashbackTransaction, Membership, Referral, Wallet


class MembershipSerializer(serializers.ModelSerializer):
    cashback_percent = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    next_tier_spend = serializers.SerializerMethodField()

    class Meta:
        model = Membership
        fields = ["tier", "cashback_percent", "lifetime_spend", "reward_points", "next_tier_spend"]

    def get_next_tier_spend(self, obj):
        thresholds = list(obj.THRESHOLDS.items())
        for tier, spend in thresholds:
            if spend > obj.lifetime_spend:
                return {"tier": tier, "required_spend": spend, "remaining": spend - obj.lifetime_spend}
        return None


class WalletSerializer(serializers.ModelSerializer):
    transactions = serializers.SerializerMethodField()

    class Meta:
        model = Wallet
        fields = ["balance", "locked_balance", "transactions"]

    def get_transactions(self, obj):
        tx = CashbackTransaction.objects.filter(user=obj.user)[:20]
        return CashbackTransactionSerializer(tx, many=True).data


class CashbackTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = CashbackTransaction
        fields = "__all__"


class ReferralSerializer(serializers.ModelSerializer):
    class Meta:
        model = Referral
        fields = "__all__"
        read_only_fields = ["referrer", "rewarded"]

