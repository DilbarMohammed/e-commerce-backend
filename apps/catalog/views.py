from django.db.models import Q
from rest_framework import decorators, permissions, response, viewsets

from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = CategorySerializer
    queryset = Category.objects.filter(is_active=True, parent__isnull=True).prefetch_related("children")
    lookup_field = "slug"


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"
    filterset_fields = ["category__slug", "brand", "is_featured", "is_trending"]
    search_fields = ["name", "brand", "description", "category__name"]
    ordering_fields = ["price", "created_at", "rating_average"]

    def get_queryset(self):
        queryset = Product.objects.filter(is_active=True).select_related("category").prefetch_related("images", "variants")
        q = self.request.query_params.get("q")
        min_price = self.request.query_params.get("min_price")
        max_price = self.request.query_params.get("max_price")
        if q:
            queryset = queryset.filter(Q(name__icontains=q) | Q(brand__icontains=q) | Q(description__icontains=q))
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
        return queryset

    @decorators.action(detail=True, methods=["get"])
    def related(self, request, slug=None):
        product = self.get_object()
        related = self.get_queryset().filter(category=product.category).exclude(id=product.id)[:8]
        return response.Response(ProductSerializer(related, many=True, context={"request": request}).data)

