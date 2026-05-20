from django.contrib import admin

from .models import CashbackTransaction, Membership, Referral, Wallet

admin.site.register(Membership)
admin.site.register(Wallet)
admin.site.register(CashbackTransaction)
admin.site.register(Referral)

