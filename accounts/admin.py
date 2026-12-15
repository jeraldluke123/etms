from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Department, User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("ETMS", {"fields": ("role", "phone", "designation", "department")}),)
    list_display = ("username", "email", "role", "department")
    list_filter = ("role", "department")

admin.site.register(Department)
