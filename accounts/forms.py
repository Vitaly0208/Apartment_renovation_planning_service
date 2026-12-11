from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import User


class EmailFormMixin:
    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exclude(
                pk=self.instance.pk).exists():
            raise forms.ValidationError("Этот адрес уже используется.")
        return email


class SignupForm(EmailFormMixin, UserCreationForm):
    email = forms.EmailField(label="Электронная почта")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "first_name", "last_name")


class ProfileForm(EmailFormMixin, forms.ModelForm):
    email = forms.EmailField(label="Электронная почта")

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")


class LoginForm(AuthenticationForm):
    username = forms.CharField(label="Имя пользователя", max_length=150)
