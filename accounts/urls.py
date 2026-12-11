from django.contrib.auth import views
from django.urls import path, reverse_lazy
from django.views.generic import TemplateView

from .forms import LoginForm
from .views import ProfileView, SignupView

app_name = "accounts"
urlpatterns = [
    path("signup/", SignupView.as_view(), name="signup"),
    path("signup/done/", TemplateView.as_view(
        template_name="accounts/signup_done.html"), name="signup_done"),
    path("login/", views.LoginView.as_view(authentication_form=LoginForm),
         name="login"),
    path("logout/", views.LogoutView.as_view(), name="logout"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("password/change/", views.PasswordChangeView.as_view(
        success_url=reverse_lazy("accounts:password_change_done")),
         name="password_change"),
    path("password/change/done/", views.PasswordChangeDoneView.as_view(),
         name="password_change_done"),
    path("password/reset/", views.PasswordResetView.as_view(
        success_url=reverse_lazy("accounts:password_reset_done")),
         name="password_reset"),
    path("password/reset/done/", views.PasswordResetDoneView.as_view(),
         name="password_reset_done"),
    path("password/reset/<uidb64>/<token>/", views.PasswordResetConfirmView.as_view(
        success_url=reverse_lazy("accounts:password_reset_complete")),
        name="password_reset_confirm"),
    path("password/reset/complete/", views.PasswordResetCompleteView.as_view(),
         name="password_reset_complete"),
]
