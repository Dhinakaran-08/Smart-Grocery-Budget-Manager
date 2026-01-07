from .models import ShoppingList, Purchase
from django import forms    

class ShoppingListForm(forms.ModelForm):
    class Meta:
        model = ShoppingList
        fields = ["name", "date"]

    name = forms.CharField(
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "List name"})
    )
    date = forms.CharField(
        widget=forms.DateInput(attrs={"class": "form-control", "placeholder": "Date", "type": "date"})
    )

class PurchaseForm(forms.ModelForm):
    class Meta:
        model = Purchase
        fields = ["quantity", "shopping_list"]
        widgets = {
            "quantity": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter quantity (kg/liter)"
                }
            ),
            "shopping_list": forms.Select(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields["shopping_list"].queryset = ShoppingList.objects.filter(
                user=user, is_completed=False
            )
        self.fields["shopping_list"].empty_label = None