from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Ingredient, MenuItem, RecipeItem, Order, OrderItem

# Register the custom user model with the default UserAdmin UI
admin.site.register(User, UserAdmin)

# Allow adding ingredients directly when creating a MenuItem
class RecipeInline(admin.TabularInline):
    model = RecipeItem
    extra = 1

@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'is_available')
    list_filter = ('category', 'is_available')
    inlines = [RecipeInline]

@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ('name', 'stock_quantity', 'unit')

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'table_number', 'order_type', 'status', 'total_amount', 'created_at')
    list_filter = ('status', 'order_type')
    inlines = [OrderItemInline]