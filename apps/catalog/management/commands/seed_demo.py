from decimal import Decimal

from django.core.management.base import BaseCommand

from apps.catalog.models import Category, Product, ProductVariant


class Command(BaseCommand):
    help = "Seed demo categories and products for local development."

    def handle(self, *args, **options):
        catalog = {
            "Tech Studio": [
                ("Nebula ANC Headphones", "A luxury wireless headset with adaptive noise control.", "7999.00"),
                ("PulseFit Smart Watch", "AMOLED fitness watch with health tracking and fast charging.", "5499.00"),
            ],
            "Home Luxe": [
                ("AeroMist Purifier", "Quiet air purifier for bedrooms and studio apartments.", "12999.00"),
                ("Luma Desk Lamp", "Minimal lamp with touch dimming and USB-C charging.", "2499.00"),
            ],
            "Style Vault": [
                ("Vertex Travel Backpack", "Weather-resistant backpack with laptop protection.", "3499.00"),
                ("CyanFlex Sneakers", "Lightweight everyday sneakers with cushioned soles.", "4299.00"),
            ],
        }
        created = 0
        for category_name, products in catalog.items():
            category, _ = Category.objects.get_or_create(name=category_name)
            for name, description, price in products:
                product, product_created = Product.objects.get_or_create(
                    name=name,
                    defaults={
                        "category": category,
                        "brand": "Aurora",
                        "description": description,
                        "price": Decimal(price),
                        "compare_at_price": Decimal(price) + Decimal("900.00"),
                        "is_featured": True,
                        "is_trending": True,
                    },
                )
                ProductVariant.objects.get_or_create(product=product, sku=f"SKU-{product.slug[:16].upper()}", defaults={"stock": 40})
                created += int(product_created)
        self.stdout.write(self.style.SUCCESS(f"Seeded demo catalog. New products: {created}"))

