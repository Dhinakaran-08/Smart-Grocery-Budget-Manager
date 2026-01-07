from django.urls import path
from . import views

app_name = 'shopping'

urlpatterns = [
    path("createlist/", views.ShoppingListView.as_view(), name="list"),
    path("buy/<int:pk>/", views.PurchaseCreateView.as_view(), name="buy"),
]