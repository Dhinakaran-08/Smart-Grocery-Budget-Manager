from django import forms
from django.contrib.auth import authenticate
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password
from .models import CustomUser

class RegisterForm(forms.ModelForm):
    password1 = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "Password"})
    )
    password2 = forms.CharField(
        label="Confirm Password",
        widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "Confirm Password"})
    )

    class Meta:
        model = CustomUser
        fields = ["email", "full_name", "phone_number", "role", "family_group"]

        widgets = {
            "email": forms.EmailInput(attrs={"class": "input--style-4", "placeholder": "Email"}),
            "full_name": forms.TextInput(attrs={"class": "input--style-4", "placeholder": "Full Name"}),
            "phone_number": forms.TextInput(attrs={"class": "input--style-4", "placeholder": "Phone number"}),
            "role": forms.TextInput(attrs={"class": "input--style-4", "readonly": "readonly"}),
            "family_group": forms.Select(attrs={"class": "input--style-4"}),
            "password1": forms.PasswordInput(attrs={"class": "input--style-4"}),
            "password2": forms.PasswordInput(attrs={"class": "input--style-4"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["family_group"].empty_label = None

    def clean(self):
        cleaned_data = super().clean()
        family_group = cleaned_data.get("family_group") 
        if family_group is None:
            self.add_error("family_group", "Family Member must select a Family Group.")
        return cleaned_data

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")

        if password1 and password2 and password1 != password2:
            raise ValidationError("Passwords do not match.")

        validate_password(password1)
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        user.role = "member"
        if user.family_group:
            user.monthly_budget = user.family_group.monthly_budget
        if commit:
            user.save()
        return user
    

class LoginForm(forms.Form):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            "class": "input--style-4",
            "placeholder": "Email"
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            "class": "input--style-4",
            "placeholder": "Password"
        })
    )

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        password = cleaned_data.get("password")

        user = authenticate(email=email, password=password)
        if user is None:
            raise forms.ValidationError("Invalid email or password.")
        if not user.is_active:
            raise forms.ValidationError("This account is inactive. Please contact admin.")

        cleaned_data["user"] = user
        return cleaned_data