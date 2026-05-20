from rest_framework import decorators, permissions, response, viewsets

from .models import CashbackTransaction, Membership, Referral, Wallet
from .serializers import CashbackTransactionSerializer, MembershipSerializer, ReferralSerializer, WalletSerializer


class WalletViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = WalletSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Wallet.objects.filter(user=self.request.user)

    def list(self, request):
        return response.Response(self.get_serializer(request.user.wallet).data)

    @decorators.action(detail=False, methods=["get"])
    def transactions(self, request):
        data = CashbackTransactionSerializer(CashbackTransaction.objects.filter(user=request.user), many=True).data
        return response.Response(data)


class MembershipViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = MembershipSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Membership.objects.filter(user=self.request.user)

    def list(self, request):
        return response.Response(self.get_serializer(request.user.membership).data)


class ReferralViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ReferralSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Referral.objects.filter(referrer=self.request.user)

