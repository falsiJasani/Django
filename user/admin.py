from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, OTPMaster

# Register your models here.

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    filter_horizontal = ()

    list_display = ['id', 'email', 'username']
    list_filter = ('is_active', 'is_staff', 'is_superuser')

    fieldsets = (
        ('Personal info', {'fields': (
            'email', 'password', 'username', 'address', 'image', 'role', 'language', 'deviceType',
            'deviceToken',
            'isGoogle', 'googleId', 'isApple', 'appleId', 'deletedAt', 'deleteReason'
        )}),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser',)
        })
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2'),
        }),
    )
    
@admin.register(OTPMaster)
class OTPMasterAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'email', 'otp_code', 'purpose', 'role',
        'is_used', 'attempts', 'expires_at', 'createdAt'
    ]

    search_fields = ['email', 'otp_code']
    ordering = ['-createdAt']
    
