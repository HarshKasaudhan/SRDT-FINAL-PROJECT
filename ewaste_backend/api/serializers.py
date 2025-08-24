from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Product, CartItem, CreditWallet, Order, Redemption, ContactMessage

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = "__all__"

class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer()
    class Meta:
        model = CartItem
        fields = ("id","product","qty")

class WalletSerializer(serializers.ModelSerializer):
    class Meta:
        model = CreditWallet
        fields = ("balance",)

class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ("id","created_at","credits_earned")

class RedemptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Redemption
        fields = ("id","platform","amount","code","created_at")

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id","first_name","email")

class ContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = "__all__"
