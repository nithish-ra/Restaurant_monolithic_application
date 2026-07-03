from django.db import transaction
from django.core.exceptions import ValidationError
from .models import Order, OrderItem, RecipeItem, Ingredient

def place_order(table_number, order_items_data):
    """
    Expects order_items_data as a list of dictionaries: 
    [{'menu_item': MenuItem_Instance, 'quantity': 2}]
    """
    # transaction.atomic() ensures that if anything fails (like a stock shortage), 
    # the entire operation rolls back and no partial orders are saved.
    with transaction.atomic():
        
        # 1. Initialize the parent Order
        order = Order.objects.create(table_number=table_number, order_type='TABLE')
        total_amount = 0

        for item_data in order_items_data:
            menu_item = item_data['menu_item']
            quantity = item_data['quantity']

            # 2. Calculate and deduct inventory based on recipes
            recipes = RecipeItem.objects.filter(menu_item=menu_item)
            
            for recipe in recipes:
                # select_for_update() locks this specific row in MySQL against concurrent edits
                ingredient = Ingredient.objects.select_for_update().get(id=recipe.ingredient.id)
                
                required_qty = recipe.quantity_required * quantity
                
                if ingredient.stock_quantity < required_qty:
                    raise ValidationError(f"Not enough {ingredient.name} in stock!")
                
                ingredient.stock_quantity -= required_qty
                ingredient.save()

            # 3. Add to the Kitchen Queue (OrderItem)
            OrderItem.objects.create(
                order=order,
                menu_item=menu_item,
                quantity=quantity,
                status='PENDING'
            )
            
            total_amount += (menu_item.price * quantity)

        # 4. Finalize the billing total
        order.total_amount = total_amount
        order.save()

        return order