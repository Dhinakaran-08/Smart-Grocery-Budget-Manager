from django.test import TestCase
from django.contrib.auth.models import Group
from django.urls import reverse
from .models import CustomUser


class AccountsSimpleTests(TestCase):

    def setUp(self):
        Group.objects.create(name="Regular User")
        Group.objects.create(name="Supplier")

    def test_register_creates_user(self):
        data = {
            "email": "testuser@example.com",
            "full_name": "Test User",
            "phone_number": "1234567890",
            "role": "family member",
            "password1": "TestPass123!",
            "password2": "TestPass123!"
        }
        response = self.client.post(reverse("accounts:register"), data)
        self.assertEqual(response.status_code, 302) 
        user = CustomUser.objects.filter(email="testuser@example.com").first()
        self.assertIsNotNone(user)
        self.assertTrue(user.check_password("TestPass123!"))
        self.assertEqual(user.groups.first().name, "Author")

    def test_login_user(self):
        user = CustomUser.objects.create_user(
            email="loginuser@example.com",
            full_name="Login User",
            password="LoginPass123!"
        )
        login_data = {
            "email": "loginuser@example.com",
            "password": "LoginPass123!"
        }
        response = self.client.post(reverse("accounts:login"), login_data)
        self.assertEqual(response.status_code, 302)  
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_login_invalid_credentials(self):
        login_data = {
            "email": "wrong@example.com",
            "password": "WrongPass!"
        }
        response = self.client.post(reverse("accounts:login"), login_data)
        self.assertEqual(response.status_code, 200)  
        self.assertContains(response, "Invalid email or password.")
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_logout_user(self):
        user = CustomUser.objects.create_user(
            email="logoutuser@example.com",
            full_name="Logout User",
            password="LogoutPass123!"
        )
        self.client.login(email="logoutuser@example.com", password="LogoutPass123!")
        response = self.client.get(reverse("accounts:logout"))
        self.assertEqual(response.status_code, 302)
        response = self.client.get(reverse("accounts:login"))
        self.assertFalse(response.wsgi_request.user.is_authenticated)