from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from estimates.models import Estimate
from .models import User


class OwnedEstimateInline(admin.TabularInline):
    model = Estimate
    fk_name = "owner"
    fields = ("room", "user", "status", "total")
    readonly_fields = fields
    extra = 0
    can_delete = False
    show_change_link = True

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(User)
class AccountAdmin(UserAdmin):
    inlines = [OwnedEstimateInline]
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {"fields": ("email", "first_name", "last_name")}),
    )
