from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('waiter/', views.waiter_dashboard, name='waiter_dashboard'),
    path('kitchen/', views.kitchen_queue, name='kitchen_queue'),
    path('billing/', views.billing_dashboard, name='billing_dashboard'), # New
    path('sales/', views.daily_sales_report, name='daily_sales_report'), # New
    
]