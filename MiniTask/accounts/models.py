from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin

class CustomUserManager(BaseUserManager):
    def create_user(self, email, full_name, password=None, **extra_fields):
        if not email:
            raise ValueError("Email must be provided")

        email = self.normalize_email(email)
        extra_fields.setdefault("role", "member")
        user = self.model(email=email, full_name=full_name, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, full_name, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault("role", "head")
        return self.create_user(email, full_name, password, **extra_fields)

class CustomUser(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(max_length=80, unique=True)
    full_name = models.CharField(max_length=80)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    role = models.CharField(max_length=20, default="member")
    family_group = models.ForeignKey(
        "FamilyGroup",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="members"
    )
    monthly_budget = models.IntegerField(default=0)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    objects = CustomUserManager()

    def __str__(self):
        return f"{self.full_name} ({self.role})"

class FamilyGroup(models.Model):
    name = models.CharField(max_length=100)
    monthly_budget = models.IntegerField(default=0)

    def __str__(self):
        return self.name
    
    def assign_budget_to_members(self):
        for member in self.members.all():
            member.monthly_budget = self.monthly_budget
            member.save()