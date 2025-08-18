from django.urls import path
from .views import order_create, orders_history

urlpatterns = [
    path('create/', order_create, name='order_create'),
    path('history/', orders_history, name='orders_history'),
]
