from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import RoleLoginForm

urlpatterns = [
    path("login/", auth_views.LoginView.as_view(template_name="registration/login.html",
                                                authentication_form=RoleLoginForm), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("profile/", views.profile, name="profile"),
    path("employees/", views.user_list, name="user_list"),
    path("employees/add/", views.user_create, name="user_create"),
    path("employees/<int:pk>/", views.user_detail, name="user_detail"),
    path("employees/<int:pk>/edit/", views.user_edit, name="user_edit"),
    path("employees/<int:pk>/delete/", views.user_delete, name="user_delete"),
    path("departments/", views.department_list, name="department_list"),
    path("departments/add/", views.department_create, name="department_create"),
    path("departments/<int:pk>/edit/", views.department_edit, name="department_edit"),
    path("departments/<int:pk>/delete/", views.department_delete, name="department_delete"),
]