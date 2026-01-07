from django.urls import path
from . import views

app_name = 'grocery'

urlpatterns = [
    path('', views.CategoryListView.as_view(), name='list'),
    path("category/<int:pk>/", views.ProductListView.as_view(), name="category"),
]