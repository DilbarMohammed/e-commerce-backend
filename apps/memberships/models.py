from decimal import Decimal

from django.conf import settings
from django.db import models


class Membership(models.Model):
    class Tier(models.TextChoices):
        SILVER = "SILVER", "Silver"
        GOLD = "GOLD", "Gold"
        PLATINUM = "PLATINUM", "Platinum"
        DIAMOND = "DIAMOND", "Diamond"

    CASHBACK = {
        Tier.SILVER: Decimal("2.00"),
        Tier.GOLD: Decimal("5.00"),
        Tier.PLATINUM: Decimal("8.00"),
        Tier.DIAMOND: Decimal("12.00"),
    }
    THRESHOLDS = {
        Tier.SILVER: Decimal("0.00"),
        Tier.GOLD: Decimal("25000.00"),
        Tier.PLATINUM: Decimal("75000.00"),
        Tier.DIAMOND: Decimal("150000.00"),
    }

    user = models.OneToOneField(settings.AUTH_USER_MODEL, related_name="membership", on_delete=models.CASCADE)
    tier = models.CharField(max_length=20, choices=Tier.choices, default=Tier.SILVER, db_index=True)
    lifetime_spend = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    reward_points = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def cashback_percent(self):
        return self.CASHBACK[self.tier]

    def sync_tier(self):
        if self.lifetime_spend >= self.THRESHOLDS[self.Tier.DIAMOND]:
            self.tier = self.Tier.DIAMOND
        elif self.lifetime_spend >= self.THRESHOLDS[self.Tier.PLATINUM]:
            self.tier = self.Tier.PLATINUM
        elif self.lifetime_spend >= self.THRESHOLDS[self.Tier.GOLD]:
            self.tier = self.Tier.GOLD
        else:
            self.tier = self.Tier.SILVER


class Wallet(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, related_name="wallet", on_delete=models.CASCADE)
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    locked_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    updated_at = models.DateTimeField(auto_now=True)


class CashbackTransaction(models.Model):
    class Type(models.TextChoices):
        CASHBACK = "CASHBACK", "Cashback"
        REDEEM = "REDEEM", "Redeem"
        REFERRAL = "REFERRAL", "Referral"
        REVERSAL = "REVERSAL", "Reversal"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="cashback_transactions", on_delete=models.CASCADE)
    order = models.ForeignKey("orders.Order", null=True, blank=True, related_name="cashback_transactions", on_delete=models.SET_NULL)
    transaction_type = models.CharField(max_length=20, choices=Type.choices)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    points = models.IntegerField(default=0)
    note = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user", "transaction_type", "created_at"])]


class Referral(models.Model):
    referrer = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="sent_referrals", on_delete=models.CASCADE)
    referred = models.OneToOneField(settings.AUTH_USER_MODEL, related_name="referral", on_delete=models.CASCADE)
    reward_amount = models.DecimalField(max_digits=10, decimal_places=2, default=250)
    rewarded = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

