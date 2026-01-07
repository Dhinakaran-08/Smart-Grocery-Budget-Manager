from django.views.generic import TemplateView, View, DetailView, UpdateView, DeleteView
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from shopping.models import ShoppingList, Purchase
from django.http import JsonResponse
from django.contrib import messages
from accounts.models import CustomUser

class ListDetailView(LoginRequiredMixin, DetailView):
    model = ShoppingList
    template_name = "dashboard/list_detail.html"
    context_object_name = "list"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        shopping_list = self.get_object()
        user = self.request.user

        purchases = Purchase.objects.filter(shopping_list=shopping_list, is_purchased=True)
        total_spent = sum(p.product.price * p.quantity for p in purchases)

        remaining_balance = user.monthly_budget - sum(
            p.product.price * p.quantity
            for p in Purchase.objects.filter(shopping_list__user=user, is_purchased=True)
        )
        budget_warning = remaining_balance <= 0

        context.update({
            "total_spent": total_spent,
            "remaining_balance": remaining_balance,
            "budget_warning": budget_warning,
        })
        return context

class UserDashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/user_dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = CustomUser.objects.get(pk=self.request.user.pk)
        lists = ShoppingList.objects.filter(user=user)

        total_spent = sum(
            purchase.product.price * purchase.quantity
            for purchase in Purchase.objects.filter(shopping_list__user=user, is_purchased=True)
        )
        remaining_balance = user.monthly_budget - total_spent

        context.update({
            "user": user,
            "lists": lists,
            "total_spent": total_spent,
            "remaining_balance": remaining_balance,
        })
        return context

class CategorySpendView(LoginRequiredMixin, View):
    def get(self, request):
        category = request.GET.get("category")
        user = request.user

        if not category:
            return JsonResponse({"success": False, "message": "No category selected"})

        purchases = Purchase.objects.filter(
            shopping_list__user=user,
            product__category__name=category,
            is_purchased=True
        )
        category_spent = sum(p.product.price * p.quantity for p in purchases)

        return JsonResponse({
            "success": True,
            "category": category,
            "amount": float(category_spent)
        })

class MarkPurchasedView(LoginRequiredMixin, View):
    def post(self, request, pk):
        purchase = get_object_or_404(
            Purchase,
            pk=pk,
            shopping_list__user=request.user
        )
        user = request.user

        total_spent = sum(
            p.product.price * p.quantity
            for p in Purchase.objects.filter(
                shopping_list__user=user,
                is_purchased=True
            )
        )
        purchase_cost = purchase.product.price * purchase.quantity

        if total_spent + purchase_cost > user.monthly_budget:
            return JsonResponse({
                "success": False,
                "message": "Budget exceeded!"
            })

        purchase.is_purchased = True
        purchase.save()
        return JsonResponse({
            "success": True,
            "message": "Item marked as done!"
        })

class EditPurchaseView(LoginRequiredMixin, UpdateView):
    model = Purchase
    fields = ["quantity"]   
    template_name = "dashboard/edit_purchase.html"

    def post(self, request, pk):
        purchase = get_object_or_404(Purchase, pk=pk)
        qty = int(request.POST.get("quantity", purchase.quantity))
        purchase.quantity = qty
        purchase.save()
        return JsonResponse({
            "success": True,
            "message": f"Quantity updated for {purchase.product.name}!",
            "new_qty": purchase.quantity
        })

class DeletePurchaseView(LoginRequiredMixin, DeleteView):
    model = Purchase
    template_name = "dashboard/delete_purchase.html"

    def post(self, request, pk):
        purchase = get_object_or_404(Purchase, pk=pk)
        product_name = purchase.product.name
        purchase.delete()
        return JsonResponse({
            "success": True,
            "message": f"{product_name} deleted successfully!"
        })
    
class CompleteListView(LoginRequiredMixin, View):
    def post(self, request, pk):
        shopping_list = get_object_or_404(
            ShoppingList,
            pk=pk,
            user=request.user
        )
        purchases = shopping_list.purchase_set.all()
        if not purchases.exists():
            return JsonResponse({
                "success": False,
                "message": "No products in this list."
            })
        if purchases.filter(is_purchased=False).exists():
            return JsonResponse({
                "success": False,
                "message": "Please mark all products as done before completing the trip."
            })
        shopping_list.is_completed = True
        shopping_list.save()

        return JsonResponse({
            "success": True,
            "message": "Shopping trip completed successfully!"
        })
    
class HeadDashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/head_dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        head = self.request.user
        family_group = head.family_group
        members = family_group.members.filter(role="member") if family_group else []

        member_data = []
        for member in members:
            purchases = Purchase.objects.filter(shopping_list__user=member, is_purchased=True)
            total_spent = sum(p.product.price * p.quantity for p in purchases)

            member_data.append({
                "member": member,
                "total_spent": total_spent,
                "remaining_balance": member.monthly_budget - total_spent,
                "purchases": purchases,
            })

        context.update({
            "head": head,
            "family_group": family_group,
            "member_data": member_data,
            "monthly_budget": family_group.monthly_budget if family_group else head.monthly_budget,
        })
        return context

    def post(self, request, *args, **kwargs):
        head = request.user
        family_group = head.family_group

        try:
            new_budget = float(request.POST.get("monthly_budget"))
            head.monthly_budget = new_budget
            head.save(update_fields=["monthly_budget"])
            if family_group:
                family_group.monthly_budget = new_budget
                family_group.save(update_fields=["monthly_budget"])
                family_group.members.filter(role="member").update(monthly_budget=new_budget)

            messages.success(request, "Monthly budget updated for head and all members!")
        except (TypeError, ValueError):
            messages.error(request, "Invalid budget value.")

        return redirect("dashboard:head_dashboard")

    
class MemberDetailView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/member_detail.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        member_id = kwargs.get("pk")
        member = get_object_or_404(CustomUser, pk=member_id, role="member")

        purchases = Purchase.objects.filter(shopping_list__user=member, is_purchased=True)
        total_spent = sum(p.product.price * p.quantity for p in purchases)
        remaining_balance = member.monthly_budget - total_spent

        context.update({
            "member": member,
            "purchases": purchases,
            "total_spent": total_spent,
            "remaining_balance": remaining_balance,
        })
        return context