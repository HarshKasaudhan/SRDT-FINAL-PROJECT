from django.db import models
from django.contrib.auth.models import User

class Product(models.Model):
    CATEGORY_CHOICES = [
        ("chargers", "Chargers"),
        ("phones", "Phones"),
        ("laptops", "Laptops"),
        ("accessories", "Accessories"),
    ]
    CONDITION_CHOICES = [
        ("Working", "Working"),
        ("Damaged", "Damaged"),
        ("Mixed", "Mixed"),
    ]
    name = models.CharField(max_length=200)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    condition = models.CharField(max_length=50, choices=CONDITION_CHOICES, default="Working")
    credits = models.PositiveIntegerField(default=0)  # credits earned on recycle
    image = models.CharField(max_length=50, blank=True)  # emoji or URL

    def __str__(self):
        return self.name

class CreditWallet(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="wallet")
    balance = models.PositiveIntegerField(default=0)

class CartItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="cart_items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    qty = models.PositiveIntegerField(default=1)

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    created_at = models.DateTimeField(auto_now_add=True)
    credits_earned = models.PositiveIntegerField(default=0)

class Redemption(models.Model):
    PLATFORM_CHOICES = [("amazon", "Amazon"), ("flipkart", "Flipkart"), ("paytm", "PayTM")]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="redemptions")
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES)
    amount = models.PositiveIntegerField()
    code = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)

class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
