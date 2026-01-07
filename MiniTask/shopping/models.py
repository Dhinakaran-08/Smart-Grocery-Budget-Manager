from django.db import models
from django.conf import settings
from grocery.models import Product

# Create your models here.
class ShoppingList(models.Model):
    name = models.CharField(max_length=50)
    date = models.DateField()
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    is_completed = models.BooleanField(default=False) 

    def __str__(self):
        return f"{self.name} ({self.date})"


class Purchase(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    shopping_list = models.ForeignKey(ShoppingList, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    date = models.DateTimeField(auto_now_add=True)
    is_purchased = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.product.name} x {self.quantity} in {self.shopping_list.name}"