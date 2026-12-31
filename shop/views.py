from decimal import Decimal
from datetime import timedelta
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.db import transaction
from django.db.models import F, Q, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import CheckoutForm, RegisterForm, ProfileForm
from .models import Order, OrderItem, Product

def catalog(request):
    products = Product.objects.all().order_by("-featured", "id")
    category = request.GET.get("category", "")
    query = request.GET.get("q", "").strip()[:120]
    if category in dict(Product.CATEGORIES):
        products = products.filter(category=category)
    else:
        category = ""
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))
    return render(request, "shop/catalog.html", {
        "products": products, "categories": Product.CATEGORIES,
        "category": category, "query": query,
    })

def product(request, slug):
    item = get_object_or_404(Product, slug=slug)
    return render(request, "shop/product.html", {"product": item})

def cart_rows(request):
    cart_data = request.session.get("cart", {})
    products = Product.objects.filter(pk__in=cart_data.keys())
    rows = []
    total = Decimal("0.00")
    for item in products:
        quantity = cart_data[str(item.pk)]
        subtotal = item.price * quantity
        rows.append({"product": item, "quantity": quantity, "subtotal": subtotal})
        total += subtotal
    return rows, total

def cart(request):
    rows, total = cart_rows(request)
    return render(request, "shop/cart.html", {"rows": rows, "total": total})

def cart_response(request, message, ok=True):
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({"message": message, "count": sum(request.session.get("cart", {}).values()),
                             "ok": ok}, status=200 if ok else 400)
    (messages.success if ok else messages.error)(request, message)
    return redirect("cart")

@require_POST
def add_to_cart(request, pk):
    item = get_object_or_404(Product, pk=pk)
    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        return cart_response(request, "Invalid quantity.", False)
    data = request.session.get("cart", {})
    current = data.get(str(pk), 0)
    if quantity < 1 or current + quantity > item.stock:
        return cart_response(request, "That quantity is unavailable.", False)
    data[str(pk)] = current + quantity
    request.session["cart"] = data
    return cart_response(request, f"{item.name} added to your cart.")

@require_POST
def update_cart(request, pk):
    item = get_object_or_404(Product, pk=pk)
    data = request.session.get("cart", {})
    try:
        quantity = int(request.POST.get("quantity", 0))
    except (TypeError, ValueError):
        return cart_response(request, "Invalid quantity.", False)
    if quantity < 0 or quantity > item.stock:
        return cart_response(request, "That quantity is unavailable.", False)
    if quantity == 0:
        data.pop(str(pk), None)
    else:
        data[str(pk)] = quantity
    request.session["cart"] = data
    return cart_response(request, "Cart updated.")

class StockUnavailable(Exception):
    pass

@login_required
def checkout(request):
    rows, total = cart_rows(request)
    if not rows:
        messages.info(request, "Add a product before checking out.")
        return redirect("cart")
    form = CheckoutForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                order = Order.objects.create(user=request.user, address=form.cleaned_data["address"], total=total)
                for row in rows:
                    item, quantity = row["product"], row["quantity"]
                    updated = Product.objects.filter(pk=item.pk, stock__gte=quantity).update(stock=F("stock") - quantity)
                    if not updated:
                        raise StockUnavailable(item.name)
                    OrderItem.objects.create(order=order, product=item, quantity=quantity, unit_price=item.price)
        except StockUnavailable as exc:
            messages.error(request, f"{exc} no longer has enough stock. Please update your cart.")
            return redirect("cart")
        request.session["cart"] = {}
        return redirect("order_detail", pk=order.pk)
    return render(request, "shop/checkout.html", {"form": form, "rows": rows, "total": total})

@login_required
def orders(request):
    return render(request, "shop/orders.html", {"orders": Order.objects.filter(user=request.user).order_by("-created")})

@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, "shop/order_detail.html", {"order": order})

def register(request):
    if request.user.is_authenticated:
        return redirect("catalog")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Your account is ready.")
        return redirect("catalog")
    return render(request, "shop/register.html", {"form": form})

@login_required
def profile(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your profile has been updated.")
        return redirect("profile")
    return render(request, "shop/profile.html", {
        "form": form, "order_count": Order.objects.filter(user=request.user).count(),
    })

@staff_member_required
def insights(request):
    today = timezone.localdate()
    days = [today - timedelta(days=offset) for offset in range(6, -1, -1)]
    amounts = {day: Order.objects.filter(created__date=day, currency="INR").aggregate(value=Sum("total"))["value"] or Decimal("0") for day in days}
    peak = max(amounts.values()) or Decimal("1")
    sales = [{"label": day.strftime("%a"), "date": day, "amount": amounts[day],
              "height": round(amounts[day] / peak * 100)} for day in days]
    categories = []
    for name, _ in Product.CATEGORIES:
        quantity = OrderItem.objects.filter(product__category=name).aggregate(value=Sum("quantity"))["value"] or 0
        categories.append({"name": name, "quantity": quantity})
    largest = max((item["quantity"] for item in categories), default=0) or 1
    for item in categories:
        item["width"] = round(item["quantity"] / largest * 100)
    return render(request, "shop/insights.html", {
        "sales": sales, "categories": categories,
        "revenue": Order.objects.filter(currency="INR").aggregate(value=Sum("total"))["value"] or Decimal("0.00"),
        "order_count": Order.objects.count(), "product_count": Product.objects.count(),
    })
