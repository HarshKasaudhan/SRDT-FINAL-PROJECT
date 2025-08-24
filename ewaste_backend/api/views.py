from django.shortcuts import render

# Create your views here.
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db.models import F
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .models import Product, CartItem, CreditWallet, Order, Redemption, ContactMessage
from .serializers import (
    ProductSerializer, CartItemSerializer, WalletSerializer,
    OrderSerializer, RedemptionSerializer, UserSerializer, ContactSerializer
)

def ensure_wallet(user):
    wallet, _ = CreditWallet.objects.get_or_create(user=user)
    return wallet

# ---------- FRONTEND (single website) ----------
@ensure_csrf_cookie
def index(request):
    # serves templates/index.html (your uploaded frontend)
    return render(request, "index.html", {})

# ---------- AUTH ----------
@api_view(["POST"])
@permission_classes([AllowAny])
def signup(request):
    email = request.data.get("email")
    password = request.data.get("password")
    name = request.data.get("name", "")
    if not email or not password:
        return Response({"detail":"email & password required"}, status=400)
    if User.objects.filter(username=email).exists():
        return Response({"detail":"email already registered"}, status=400)
    user = User.objects.create_user(username=email, email=email, password=password, first_name=name)
    ensure_wallet(user)
    return Response(UserSerializer(user).data)

@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    email = request.data.get("email")
    password = request.data.get("password")
    user = authenticate(username=email, password=password)
    if not user:
        return Response({"detail":"invalid credentials"}, status=400)
    login(request, user)
    return Response(UserSerializer(user).data)

@api_view(["POST"])
def logout_view(request):
    logout(request)
    return Response({"detail": "logged out"})

@api_view(["GET"])
def me(request):
    if not request.user.is_authenticated:
        return Response({"user": None})
    return Response({"user": UserSerializer(request.user).data})

# ---------- PRODUCTS ----------
@api_view(["GET"])
def products_list(request):
    q = request.GET.get("q", "").strip()
    qs = Product.objects.all()
    if q:
        qs = qs.filter(name__icontains=q) | qs.filter(category__icontains=q)
    return Response(ProductSerializer(qs.order_by("id"), many=True).data)

# ---------- CART / CHECKOUT / WALLET ----------
@api_view(["GET", "POST", "DELETE"])
def cart(request):
    if not request.user.is_authenticated:
        return Response({"detail":"auth required"}, status=401)

    if request.method == "POST":
        pid = request.data.get("product_id")
        qty = int(request.data.get("qty", 1))
        item, created = CartItem.objects.get_or_create(user=request.user, product_id=pid, defaults={"qty": qty})
        if not created:
            item.qty = F("qty") + qty
            item.save()
        # return current cart
    elif request.method == "DELETE":
        # delete one item by id
        iid = request.data.get("id")
        CartItem.objects.filter(user=request.user, id=iid).delete()

    items = CartItem.objects.filter(user=request.user).select_related("product")
    return Response(CartItemSerializer(items, many=True).data)

@api_view(["POST"])
def checkout(request):
    if not request.user.is_authenticated:
        return Response({"detail":"auth required"}, status=401)
    items = CartItem.objects.filter(user=request.user).select_related("product")
    earned = sum(i.product.credits * i.qty for i in items)
    wallet = ensure_wallet(request.user)
    wallet.balance = F("balance") + earned
    wallet.save(); wallet.refresh_from_db()
    items.delete()
    order = Order.objects.create(user=request.user, credits_earned=earned)
    return Response({"order": OrderSerializer(order).data, "wallet": WalletSerializer(wallet).data})

@api_view(["GET"])
def wallet_view(request):
    if not request.user.is_authenticated:
        return Response({"balance": 0})
    return Response(WalletSerializer(ensure_wallet(request.user)).data)

# ---------- REDEEM ----------
@api_view(["POST"])
def redeem(request):
    if not request.user.is_authenticated:
        return Response({"detail":"auth required"}, status=401)
    platform = request.data.get("platform")
    amount = int(request.data.get("amount", 0))
    wallet = ensure_wallet(request.user)
    if amount <= 0 or wallet.balance < amount:
        return Response({"detail":"insufficient credits"}, status=400)
    wallet.balance = F("balance") - amount
    wallet.save(); wallet.refresh_from_db()
    code = f"{platform[:3].upper()}-{request.user.id:04d}-{wallet.balance:05d}"
    red = Redemption.objects.create(user=request.user, platform=platform, amount=amount, code=code)
    return Response(RedemptionSerializer(red).data)

# ---------- CONTACT ----------
@api_view(["POST"])
@permission_classes([AllowAny])
def contact(request):
    ser = ContactSerializer(data=request.data)
    ser.is_valid(raise_exception=True)
    ser.save()
    return Response({"ticket": f"EW-{ser.data['id']:05d}"}, status=201)
