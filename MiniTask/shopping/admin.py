from django.contrib import admin
from .models import ShoppingList, Purchase

# Register your models here.
admin.site.register(ShoppingList)
admin.site.register(Purchase)