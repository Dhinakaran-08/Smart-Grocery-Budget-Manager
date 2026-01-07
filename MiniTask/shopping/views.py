from django.urls import reverse_lazy
from .models import ShoppingList,Purchase
from django.http import JsonResponse
from .forms import ShoppingListForm, PurchaseForm
from grocery.models import Product
from django.contrib import messages
from django.views.generic import CreateView
from django.contrib.auth.mixins import LoginRequiredMixin

# Create your views here.
class ShoppingListView(LoginRequiredMixin, CreateView):
    model = ShoppingList
    form_class = ShoppingListForm
    template_name = "shopping/list.html"
    success_url = reverse_lazy("dashboard:user_dashboard")

    def form_valid(self, form):
        form.instance.user = self.request.user
        response = super().form_valid(form)

        messages.success(
            self.request,
            "List created successfully! Mail has been sent to your head."
        )
        return response

class PurchaseCreateView(LoginRequiredMixin, CreateView):
    model = Purchase
    form_class = PurchaseForm
    template_name = "shopping/buy.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        product = Product.objects.get(pk=self.kwargs["pk"])
        context["product"] = product
        return context

    def form_valid(self, form):
        form.instance.product_id = self.kwargs["pk"]
        form.instance.user = self.request.user
        form.save()
        return JsonResponse({
            "success": True,
            "message": "Product added to list successfully!"
        })

    def form_invalid(self, form):
        return JsonResponse({
            "success": False,
            "errors": form.errors
        }, status=400)