from django.db import models
from decimal import Decimal

class Category(models.Model):
    name = models.CharField(max_length=20)
    grocery_picture = models.ImageField(upload_to='grocery_picture/')
    description = models.TextField()

    def __str__(self):
        return self.name
    
class Product(models.Model):
    name = models.CharField(max_length=50)              
    image = models.ImageField(upload_to='product_images/')
    description = models.TextField()
    price = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal("0.00"))
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="products")

    def __str__(self):
        return f"{self.name} ({self.category.name})"