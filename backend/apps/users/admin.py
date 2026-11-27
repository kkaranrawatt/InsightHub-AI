from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    ordering= ('-created_at',)

    list_display= ('email', 'first_name', 'last_name', 'role', 'is_staff', 'is_active', 'created_at',)

    search_fields= ('email', 'first_name', 'last_name',)
    list_filter= ('role', 'is_staff', 'is_active',)
    fieldsets= (
        (None, {'fields': ('email', 'password')}),
        ('Personal Information', {'fields': ('first_name', 'last_name',)},),
        ('InsightHub', {'fields': ('role',)},),
        ('Permissions', {'fields':('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions',)},),
        ('Important Dates', {'fields': ('last_login', 'date_joined', 'created_at',)},),
        )
    add_fieldsets= (
        (None, {'classes': ('wide',),
                'fields': ('email', 'password1', 'password2', 'first_name', 'last_name', 'role',),},),
    )
