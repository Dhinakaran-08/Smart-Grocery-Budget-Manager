from django.shortcuts import render
from django.views.generic import ListView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Category, Product


class CategoryListView(LoginRequiredMixin, ListView):
    model = Category
    template_name = "grocery/list.html"
    context_object_name = "categories"

class ProductListView(LoginRequiredMixin, ListView):
    model = Product
    template_name = "grocery/category.html"
    context_object_name = "products"

    def get_queryset(self):
        category_id = self.kwargs["pk"]
        return Product.objects.filter(category_id=category_id)