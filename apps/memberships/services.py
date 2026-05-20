from decimal import Decimal

from django.db import transaction

from .models import CashbackTransaction


@transaction.atomic
def award_order_cashback(order):
    membership = order.user.membership
    wallet = order.user.wallet
    cashback = (order.total * membership.cashback_percent / Decimal("100")).quantize(Decimal("0.01"))
    points = int(order.total // Decimal("100"))
    wallet.balance += cashback
    wallet.save(update_fields=["balance", "updated_at"])
    membership.lifetime_spend += order.total
    membership.reward_points += points
    membership.sync_tier()
    membership.save(update_fields=["lifetime_spend", "reward_points", "tier", "updated_at"])
    CashbackTransaction.objects.create(
        user=order.user,
        order=order,
        transaction_type=CashbackTransaction.Type.CASHBACK,
        amount=cashback,
        points=points,
        note=f"{membership.cashback_percent}% {membership.tier.title()} cashback",
    )
    return cashback

