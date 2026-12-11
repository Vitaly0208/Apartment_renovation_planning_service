from django.urls import path
from . import views

app_name = "estimates"

urlpatterns = [
    path("create/", views.EstimateCreateView.as_view(), name="estimate_create"),
    path("<int:estimate_id>/edit/", views.EstimateUpdateView.as_view(),
         name="estimate_edit"),
    path("<int:estimate_id>/cancel/", views.estimate_cancel, name="estimate_cancel"),
    path("", views.EstimateListView.as_view(), name="estimates_list"),
    path("<int:estimate_id>/", views.EstimateDetailView.as_view(),
         name="estimate_detail"),
    path("statistics/", views.statistics, name="statistics"),
]
