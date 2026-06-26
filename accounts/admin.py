from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'role', 'is_active']
    list_filter = ['role', 'is_active', 'date_joined']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'employee_id']
    fieldsets = UserAdmin.fieldsets + (
        ('Portal Details', {
            'fields': ('role', 'employee_id', 'phone', 'department', 'location', 'profile_picture')
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Portal Details', {
            'fields': ('role', 'employee_id', 'email', 'first_name', 'last_name', 'phone')
        }),
    )
