"""Free CRUD screens for the admin at /admin/ — no code needed per field."""
from django.contrib import admin

from .models import Category, Expense


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "icon", "user", "created_at")
    list_filter = ("user",)
    search_fields = ("name", "user__username")


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ("date", "user", "category", "amount", "note")
    list_filter = ("category", "date", "user")
    date_hierarchy = "date"
    search_fields = ("note", "category__name", "user__username")
    autocomplete_fields = ("category",)
