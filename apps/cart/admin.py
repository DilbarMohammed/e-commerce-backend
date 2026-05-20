from django.contrib import admin

from .models import CartItem, Coupon, WishlistItem

admin.site.register(CartItem)
admin.site.register(WishlistItem)
admin.site.register(Coupon)

