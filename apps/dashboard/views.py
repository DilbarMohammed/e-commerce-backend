from django.db.models import Count, Sum
from django.db.models.functions import TruncDay
from rest_framework import permissions, response, viewsets

from apps.orders.models import Order
from apps.users.models import User


class AnalyticsViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAdminUser]

    def list(self, request):
        revenue = Order.objects.exclude(status=Order.Status.CANCELLED).aggregate(total=Sum("total"))["total"] or 0
        daily = (
            Order.objects.exclude(status=Order.Status.CANCELLED)
            .annotate(day=TruncDay("created_at"))
            .values("day")
            .annotate(revenue=Sum("total"), orders=Count("id"))
            .order_by("day")[:30]
        )
        return response.Response({
            "revenue": revenue,
            "orders": Order.objects.count(),
            "customers": User.objects.filter(is_staff=False).count(),
            "daily": list(daily),
        })

