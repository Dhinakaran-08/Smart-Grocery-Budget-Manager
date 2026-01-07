from django.contrib import admin
from .models import CustomUser, FamilyGroup

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ("id", "email", "full_name", "role", "family_group", "monthly_budget")
    list_filter = ("role", "family_group")
    search_fields = ("email", "full_name")

    def save_model(self, request, obj, form, change):
        if form.cleaned_data.get("password"):
            obj.set_password(form.cleaned_data["password"])  
        super().save_model(request, obj, form, change)

@admin.register(FamilyGroup)
class FamilyGroupAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "monthly_budget")

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        obj.assign_budget_to_members()