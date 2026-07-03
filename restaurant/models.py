from django.db import models
from django.contrib.auth.models import AbstractUser

# --- STAFF ROLES ---
class User(AbstractUser):
    ROLE_CHOICES = (
        ('WAITER', 'Waiter'),
        ('CHEF', 'Chef'),
        ('CASHIER', 'Cashier'),
        ('MANAGER', 'Manager'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='WAITER')

# --- INVENTORY & MENU ---
class Ingredient(models.Model):
    name = models.CharField(max_length=100)
    stock_quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=20, help_text="e.g., kg, liters, pieces")

    def __str__(self):
        return f"{self.name} ({self.stock_quantity} {self.unit})"

class MenuItem(models.Model):
    CATEGORY_CHOICES = (
        ('STARTER', 'Starter'),
        ('MAIN', 'Main Course'),
        ('DESSERT', 'Dessert'),
        ('BEVERAGE', 'Beverage'),
    )
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class RecipeItem(models.Model):
    """Maps a menu item to the raw ingredients required to make it."""
    menu_item = models.ForeignKey(MenuItem, related_name='recipe', on_delete=models.CASCADE)
    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE)
    quantity_required = models.DecimalField(max_digits=8, decimal_places=2)

# --- ORDERS & WORKFLOW ---
class Order(models.Model):
    ORDER_TYPE = (
        ('TABLE', 'Table'),
        ('ONLINE', 'Online'),
    )
    table_number = models.IntegerField(null=True, blank=True)
    order_type = models.CharField(max_length=10, choices=ORDER_TYPE, default='TABLE')
    status = models.CharField(max_length=20, default='PENDING') # PENDING, PAID, CANCELLED
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    tip_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    created_at = models.DateTimeField(auto_now_add=True)

class OrderItem(models.Model):
    """Individual dishes inside an order to track kitchen queue status."""
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('PREPARING', 'Preparing'),
        ('READY', 'Ready'),
        ('SERVED', 'Served'),
    )
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    menu_item = models.ForeignKey(MenuItem, on_delete=models.PROTECT)
    quantity = models.IntegerField(default=1)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')