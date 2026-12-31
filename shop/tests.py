from decimal import Decimal
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Product, Order

class StoreTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.product = Product.objects.create(name="Test lamp", slug="test-lamp",
            category="Lighting", description="A desk lamp", price=Decimal("25.00"), stock=3, art="lamp")
        cls.user = get_user_model().objects.create_user(username="shopper", password="A-good-test-password-92")

    def test_catalog_and_product(self):
        self.assertContains(self.client.get(reverse("catalog")), "Test lamp")
        self.assertContains(self.client.get(reverse("product", args=["test-lamp"])), "A desk lamp")
        self.assertNotContains(self.client.get(reverse("catalog"), {"category": "Audio"}), "Test lamp")

    def test_cart_limits_and_update(self):
        url = reverse("add_to_cart", args=[self.product.pk])
        self.client.post(url, {"quantity": 2})
        self.assertContains(self.client.get(reverse("cart")), "₹50")
        self.client.post(url, {"quantity": 2})
        self.assertEqual(self.client.session["cart"][str(self.product.pk)], 2)
        self.client.post(reverse("update_cart", args=[self.product.pk]), {"quantity": 0})
        self.assertEqual(self.client.session["cart"], {})

    def test_checkout_and_stock(self):
        self.client.post(reverse("add_to_cart", args=[self.product.pk]), {"quantity": 2})
        self.assertEqual(self.client.get(reverse("checkout")).status_code, 302)
        self.client.force_login(self.user)
        response = self.client.post(reverse("checkout"), {"address": "12 Example Street"})
        order = Order.objects.get(user=self.user)
        self.assertRedirects(response, reverse("order_detail", args=[order.pk]))
        self.assertEqual(order.total, Decimal("50.00"))
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 1)
        self.assertEqual(self.client.session["cart"], {})

    def test_stock_rechecked_at_checkout(self):
        self.client.post(reverse("add_to_cart", args=[self.product.pk]), {"quantity": 3})
        Product.objects.filter(pk=self.product.pk).update(stock=1)
        self.client.force_login(self.user)
        self.client.post(reverse("checkout"), {"address": "12 Example Street"})
        self.assertFalse(Order.objects.exists())

    def test_registration_and_private_orders(self):
        response = self.client.post(reverse("register"), {"username": "newuser", "email": "new@example.com",
            "password1": "Example-password-457!", "password2": "Example-password-457!"})
        self.assertRedirects(response, reverse("catalog"))
        order = Order.objects.create(user=self.user, address="Private", total=Decimal("1.00"))
        self.assertEqual(self.client.get(reverse("order_detail", args=[order.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse("insights")).status_code, 302)

    def test_staff_insights(self):
        self.user.is_staff = True
        self.user.save()
        self.client.force_login(self.user)
        self.assertContains(self.client.get(reverse("insights")), "Units by category")

    def test_profile_requires_login_and_updates_own_details(self):
        self.assertEqual(self.client.get(reverse("profile")).status_code, 302)
        self.client.force_login(self.user)
        self.assertContains(self.client.get(reverse("profile")), "shopper")
        response = self.client.post(reverse("profile"), {"first_name": "Alex", "last_name": "Patel", "email": "alex@example.com"})
        self.assertRedirects(response, reverse("profile"))
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "Alex")
        self.assertEqual(self.user.email, "alex@example.com")
