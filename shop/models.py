from django.conf import settings
from django.db import models
from django.urls import reverse

class Product(models.Model):
    CATEGORIES = [("Audio", "Audio"), ("Lighting", "Lighting"),
                  ("Accessories", "Accessories"), ("Home", "Home")]
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    category = models.CharField(max_length=30, choices=CATEGORIES)
    description = models.TextField()
    price = models.DecimalField(max_digits=9, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    art = models.CharField(max_length=40, default="speaker")
    featured = models.BooleanField(default=False)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("product", args=[self.slug])

class Order(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    address = models.TextField()
    total = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default="INR", choices=[("INR", "INR"), ("USD", "USD")])
    created = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default="Confirmed")

    def __str__(self):
        return f"Order #{self.pk}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=9, decimal_places=2)

    @property
    def subtotal(self):
        return self.unit_price * self.quantity
