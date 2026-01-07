from django.urls import path
from .views import (MemberDetailView, ListDetailView, UserDashboardView,
                    MarkPurchasedView, CompleteListView, CategorySpendView,
                    HeadDashboardView, EditPurchaseView, DeletePurchaseView)

app_name = "dashboard"

urlpatterns = [
    path("user-profile/", UserDashboardView.as_view(), name="user_dashboard"),
    path("list/<int:pk>/", ListDetailView.as_view(), name="list_detail"),
    path("mark/<int:pk>/", MarkPurchasedView.as_view(), name="mark_purchased"),
    path("complete/<int:pk>/", CompleteListView.as_view(), name="complete_list"),
    path("category-spend/", CategorySpendView.as_view(), name="category_spend"),
    path("head-dashboard/", HeadDashboardView.as_view(), name="head_dashboard"),
    path("member/<int:pk>/", MemberDetailView.as_view(), name="member_detail"),
    path("purchase/<int:pk>/edit/", EditPurchaseView.as_view(), name="edit_purchase"),
    path("purchase/<int:pk>/delete/", DeletePurchaseView.as_view(), name="delete_purchase"),
]