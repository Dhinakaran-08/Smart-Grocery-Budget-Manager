from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from .forms import RegisterForm, LoginForm

class RegisterView(View):
    template_name = "accounts/register.html"

    def get(self, request):
        return render(request, self.template_name, {"form": RegisterForm()})

    def post(self, request):
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend="accounts.backends.EmailBackend")
            messages.success(request, "Account created successfully!")
            return redirect("dashboard:user_dashboard")

        return render(request, self.template_name, {"form": form})

class LoginView(View):
    template_name = "accounts/login.html"

    def get(self, request):
        return render(request, self.template_name, {"form": LoginForm()})

    def post(self, request):
        form = LoginForm(request.POST)

        if form.is_valid():
            user = form.cleaned_data["user"]
            login(request, user, backend="accounts.backends.EmailBackend")
            messages.success(request, f"Welcome back {user.full_name}!")
            if user.role == "head":
                return redirect("dashboard:head_dashboard")
            else:
                return redirect("dashboard:user_dashboard")
        return render(request, self.template_name, {"form": form})


class LogoutView(LoginRequiredMixin, View):
    login_url = "accounts:login"

    def get(self, request):
        logout(request)
        messages.info(request, "Logged out successfully.")
        return redirect("accounts:login")