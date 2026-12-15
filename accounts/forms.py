from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Department, User


class BootstrapMixin:
    """Adds Bootstrap classes to every widget."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            w = field.widget
            if isinstance(w, forms.CheckboxInput):
                w.attrs["class"] = "form-check-input"
            elif isinstance(w, (forms.Select, forms.SelectMultiple)):
                w.attrs["class"] = "form-select"
            else:
                w.attrs["class"] = "form-control"


class RegisterForm(BootstrapMixin, UserCreationForm):
    """Public sign-up. Always creates an Employee (role cannot be chosen)."""
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "phone", "department", "designation"]

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.EMPLOYEE
        if commit:
            user.save()
        return user


class UserCreateForm(BootstrapMixin, UserCreationForm):
    """Admin creates any role."""
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "role", "phone",
                  "department", "designation"]


class UserEditForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "role", "phone", "department",
                  "designation", "is_active"]

    def clean_phone(self):
        phone = self.cleaned_data["phone"]
        if phone and not phone.replace("+", "").replace(" ", "").isdigit():
            raise forms.ValidationError("Phone number may contain only digits, spaces and +.")
        return phone


class ProfileForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "phone", "designation"]


class DepartmentForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Department
        fields = ["name", "description"]
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}# ---------- Login form with role selection ----------
from django.contrib.auth.forms import AuthenticationForm


class RoleLoginForm(AuthenticationForm):
    """Normal username/password login, plus the user must pick the matching role."""
    role = forms.ChoiceField(choices=User.ROLE_CHOICES, initial=User.EMPLOYEE)

    def clean(self):
        cleaned = super().clean()          # checks the username and password
        user = self.get_user()
        role = self.cleaned_data.get("role")
        if user and user.role != role:
            label = dict(User.ROLE_CHOICES).get(role, role)
            raise forms.ValidationError(
                f"This account cannot sign in as {label}. Select the correct role and try again.")
        return cleaned

