from django.shortcuts import render, redirect
from django.contrib import messages
from .models import MenuItem, OrderItem
from .services import place_order

from django.utils import timezone
from django.db.models import Sum
from .models import Order 


def home(request):
    return render(request, 'restaurant/home.html')

def waiter_dashboard(request):
    menu_items = MenuItem.objects.filter(is_available=True)
    
    if request.method == 'POST':
        table_number = request.POST.get('table_number')
        item_id = request.POST.get('menu_item')
        quantity = int(request.POST.get('quantity', 1))
        
        try:
            # Format the data and send it to our transaction service
            menu_item = MenuItem.objects.get(id=item_id)
            order_data = [{'menu_item': menu_item, 'quantity': quantity}]
            
            place_order(table_number, order_data)
            messages.success(request, f"Order sent to kitchen for Table {table_number}!")
            return redirect('waiter_dashboard')
            
        except Exception as e:
            # If inventory is too low, this catches our ValidationError
            messages.error(request, str(e))
            
    return render(request, 'restaurant/waiter_dashboard.html', {'menu_items': menu_items})

def kitchen_queue(request):
    # Fetch items that are not yet served
    pending_items = OrderItem.objects.filter(status__in=['PENDING', 'PREPARING', 'READY']).order_by('order__created_at')
    
    if request.method == 'POST':
        item_id = request.POST.get('item_id')
        new_status = request.POST.get('status')
        
        item = OrderItem.objects.get(id=item_id)
        item.status = new_status
        item.save()
        return redirect('kitchen_queue')
        
    return render(request, 'restaurant/kitchen_queue.html', {'pending_items': pending_items})

def billing_dashboard(request):
    # Fetch all orders that haven't been paid yet
    pending_orders = Order.objects.filter(status='PENDING')
    
    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        order = Order.objects.get(id=order_id)
        order.status = 'PAID'
        order.save()
        messages.success(request, f"Table {order.table_number} bill settled!")
        return redirect('billing_dashboard')
        
    return render(request, 'restaurant/billing_dashboard.html', {'pending_orders': pending_orders})

def daily_sales_report(request):
    # Get today's date and filter only paid orders
    today = timezone.localdate()
    paid_orders = Order.objects.filter(status='PAID', created_at__date=today)
    
    # Calculate the total revenue using Django's database aggregation
    total_revenue = paid_orders.aggregate(Sum('total_amount'))['total_amount__sum'] or 0.00
    
    return render(request, 'restaurant/sales_report.html', {
        'today': today,
        'paid_orders': paid_orders,
        'total_revenue': total_revenue
    })

def billing_dashboard(request):
    # Fetch orders that haven't been paid yet
    active_orders = Order.objects.filter(status='PENDING').prefetch_related('items__menu_item')
    
    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        tip = request.POST.get('tip', 0.00)
        
        order = Order.objects.get(id=order_id)
        order.tip_amount = float(tip)
        order.status = 'PAID'
        order.save()
        messages.success(request, f"Order for Table {order.table_number} marked as PAID!")
        return redirect('billing_dashboard')
        
    return render(request, 'restaurant/billing_dashboard.html', {'active_orders': active_orders})

def daily_sales_report(request):
    today = timezone.now().date()
    # Filter paid orders for the current day
    today_orders = Order.objects.filter(status='PAID', created_at__date=today)
    
    # Aggregate the totals
    total_sales = today_orders.aggregate(Sum('total_amount'))['total_amount__sum'] or 0.00
    total_tips = today_orders.aggregate(Sum('tip_amount'))['tip_amount__sum'] or 0.00
    
    context = {
        'today': today,
        'total_sales': total_sales,
        'total_tips': total_tips,
        'order_count': today_orders.count(),
    }
    return render(request, 'restaurant/daily_sales_report.html', context)