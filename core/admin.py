from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Vendor, Order, Payment

class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Role Information', {'fields': ('role',)}),
    )
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'role')

admin.site.register(User, CustomUserAdmin)
admin.site.register(Vendor)
admin.site.register(Order)
admin.site.register(Payment)