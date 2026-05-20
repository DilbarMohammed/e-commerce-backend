from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from apps.cart.views import CartViewSet, CouponViewSet, WishlistViewSet
from apps.catalog.views import CategoryViewSet, ProductViewSet
from apps.dashboard.views import AnalyticsViewSet
from apps.memberships.views import MembershipViewSet, ReferralViewSet, WalletViewSet
from apps.orders.views import OrderViewSet
from apps.payments.views import PaymentViewSet
from apps.reviews.views import ReviewViewSet
from apps.users.views import AddressViewSet, LoginView, PasswordResetView, RegisterView, UserProfileView

router = DefaultRouter()
router.register("categories", CategoryViewSet, basename="category")
router.register("products", ProductViewSet, basename="product")
router.register("cart", CartViewSet, basename="cart")
router.register("wishlist", WishlistViewSet, basename="wishlist")
router.register("coupons", CouponViewSet, basename="coupon")
router.register("orders", OrderViewSet, basename="order")
router.register("payments", PaymentViewSet, basename="payment")
router.register("reviews", ReviewViewSet, basename="review")
router.register("wallet", WalletViewSet, basename="wallet")
router.register("memberships", MembershipViewSet, basename="membership")
router.register("referrals", ReferralViewSet, basename="referral")
router.register("dashboard/analytics", AnalyticsViewSet, basename="analytics")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/register/", RegisterView.as_view()),
    path("api/auth/login/", LoginView.as_view()),
    path("api/auth/refresh/", TokenRefreshView.as_view()),
    path("api/auth/password-reset/", PasswordResetView.as_view()),
    path("api/users/me/", UserProfileView.as_view()),
    path("api/users/addresses/", AddressViewSet.as_view({"get": "list", "post": "create"})),
    path("api/users/addresses/<int:pk>/", AddressViewSet.as_view({"put": "update", "patch": "partial_update", "delete": "destroy"})),
    path("api/", include(router.urls)),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

