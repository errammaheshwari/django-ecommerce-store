from django.core.management.base import BaseCommand
from django.utils.text import slugify
from shop.models import Product

PRODUCTS = [
    ("Halo Desk Lamp", "Lighting", "7565.00", "lamp", True, "A sculptural adjustable desk lamp with a warm, focused glow. Its matte finish and compact base fit comfortably on any desk."),
    ("Studio Wireless Headphones", "Audio", "10965.00", "headphones", True, "Immersive wireless listening with soft cushioned ear cups and a lightweight adjustable headband."),
    ("Pebble Bluetooth Speaker", "Audio", "6715.00", "speaker", True, "A portable speaker with a woven grille and balanced sound for your everyday listening."),
    ("Field Canvas Backpack", "Accessories", "8330.00", "bag", False, "A durable canvas backpack with a padded laptop sleeve and thoughtfully organized pockets."),
    ("Tempo Watch", "Accessories", "12325.00", "watch", False, "A clean analog watch with a brushed metal case and comfortable strap."),
    ("Arc Table Light", "Lighting", "8925.00", "lamp-alt", False, "A gentle ambient table light with a curved silhouette and warm diffused illumination."),
    ("Pocket Digital Camera", "Home", "18615.00", "camera", False, "A compact digital camera for capturing daily moments, with intuitive controls and a crisp display."),
    ("Sunday Mini Speaker", "Home", "5015.00", "speaker-alt", False, "A small wireless speaker designed for shelves, bedside tables and easy listening."),
]

class Command(BaseCommand):
    help = "Create the sample catalog without overwriting existing products."

    def handle(self, *args, **options):
        created = 0
        for name, category, price, art, featured, description in PRODUCTS:
            _, is_new = Product.objects.get_or_create(slug=slugify(name), defaults={
                "name": name, "category": category, "price": price, "art": art,
                "featured": featured, "description": description, "stock": 20,
            })
            created += int(is_new)
        self.stdout.write(self.style.SUCCESS(f"Created {created} sample products."))
