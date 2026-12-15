from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from .decorators import role_required
from .forms import (DepartmentForm, ProfileForm, RegisterForm, UserCreateForm,
                    UserEditForm)
from .models import Department, User


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome! Your account has been created.")
        return redirect("dashboard")
    return render(request, "accounts/register.html", {"form": form})


@login_required
def profile(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profile updated.")
        return redirect("profile")
    return render(request, "form.html", {"form": form, "title": "My profile"})


# ---------- Employee / user management (Admin only) ----------
@role_required(User.ADMIN)
def user_list(request):
    users = User.objects.select_related("department").order_by("first_name", "username")
    q = request.GET.get("q", "").strip()
    dept = request.GET.get("department", "")
    role = request.GET.get("role", "")
    if q:
        users = users.filter(Q(username__icontains=q) | Q(first_name__icontains=q) |
                             Q(last_name__icontains=q) | Q(email__icontains=q))
    if dept:
        users = users.filter(department_id=dept)
    if role:
        users = users.filter(role=role)
    return render(request, "accounts/user_list.html", {
        "users": users, "departments": Department.objects.all(),
        "roles": User.ROLE_CHOICES, "q": q, "dept": dept, "role": role})


@role_required(User.ADMIN)
def user_create(request):
    form = UserCreateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "User added.")
        return redirect("user_list")
    return render(request, "form.html", {"form": form, "title": "Add user"})


@role_required(User.ADMIN)
def user_edit(request, pk):
    user = get_object_or_404(User, pk=pk)
    form = UserEditForm(request.POST or None, instance=user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "User updated.")
        return redirect("user_list")
    return render(request, "form.html", {"form": form, "title": f"Edit {user.display_name}"})


@role_required(User.ADMIN)
def user_delete(request, pk):
    user = get_object_or_404(User, pk=pk)
    if user == request.user:
        messages.error(request, "You cannot delete your own account.")
        return redirect("user_list")
    if request.method == "POST":
        user.delete()
        messages.success(request, "User deleted.")
        return redirect("user_list")
    return render(request, "confirm_delete.html", {"object": user.display_name, "cancel": "user_list"})


@login_required
def user_detail(request, pk):
    if request.user.role != User.ADMIN and request.user.pk != pk:
        return render(request, "403.html", status=403)
    user = get_object_or_404(User, pk=pk)
    return render(request, "accounts/user_detail.html", {
        "person": user, "enrollments": user.enrollments.select_related("program")})


# ---------- Departments (Admin only) ----------
@role_required(User.ADMIN)
def department_list(request):
    q = request.GET.get("q", "").strip()
    depts = Department.objects.annotate(total=Count("members"))
    if q:
        depts = depts.filter(name__icontains=q)
    return render(request, "accounts/department_list.html", {"departments": depts, "q": q})


@role_required(User.ADMIN)
def department_create(request):
    form = DepartmentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Department added.")
        return redirect("department_list")
    return render(request, "form.html", {"form": form, "title": "Add department"})


@role_required(User.ADMIN)
def department_edit(request, pk):
    dept = get_object_or_404(Department, pk=pk)
    form = DepartmentForm(request.POST or None, instance=dept)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Department updated.")
        return redirect("department_list")
    return render(request, "form.html", {"form": form, "title": f"Edit {dept.name}"})


@role_required(User.ADMIN)
def department_delete(request, pk):
    dept = get_object_or_404(Department, pk=pk)
    if request.method == "POST":
        dept.delete()
        messages.success(request, "Department deleted.")
        return redirect("department_list")
    return render(request, "confirm_delete.html", {"object": dept.name, "cancel": "department_list"})
