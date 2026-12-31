from django.contrib.auth import views as auth_views
from django.urls import path
from django.views.generic import TemplateView
from . import views

urlpatterns = [
    path("", views.catalog, name="catalog"),
    path("products/<slug:slug>/", views.product, name="product"),
    path("cart/", views.cart, name="cart"),
    path("cart/add/<int:pk>/", views.add_to_cart, name="add_to_cart"),
    path("cart/update/<int:pk>/", views.update_cart, name="update_cart"),
    path("checkout/", views.checkout, name="checkout"),
    path("orders/", views.orders, name="orders"),
    path("orders/<int:pk>/", views.order_detail, name="order_detail"),
    path("insights/", views.insights, name="insights"),
    path("register/", views.register, name="register"),
    path("profile/", views.profile, name="profile"),
    path("photo-credits/", TemplateView.as_view(template_name="shop/photo_credits.html"), name="photo_credits"),
    path("login/", auth_views.LoginView.as_view(template_name="shop/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
]
