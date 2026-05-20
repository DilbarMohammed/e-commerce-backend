from apps.orders.models import OrderItem
from rest_framework import permissions, viewsets

from .models import Review
from .serializers import ReviewSerializer


class ReviewViewSet(viewsets.ModelViewSet):
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filterset_fields = ["product", "rating", "is_approved"]

    def get_queryset(self):
        qs = Review.objects.select_related("user", "product")
        return qs if self.request.user.is_staff else qs.filter(is_approved=True)

    def perform_create(self, serializer):
        product = serializer.validated_data["product"]
        verified = OrderItem.objects.filter(order__user=self.request.user, order__status="DELIVERED", product=product).exists()
        serializer.save(user=self.request.user, verified_purchase=verified)

