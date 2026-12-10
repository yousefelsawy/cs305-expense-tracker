"""Serializers turn model instances into JSON and back.

They are also the validation layer: bad input (negative amounts, someone
else's category) is rejected here with a 400 response, before it reaches the
database.
"""
from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers

from .models import Category, Expense

User = get_user_model()

# Categories every new account starts with (name, colour, icon).
DEFAULT_CATEGORIES = [
    {"name": "Food", "color": "#f97316", "icon": "🍔"},
    {"name": "Groceries", "color": "#22c55e", "icon": "🛒"},
    {"name": "Transport", "color": "#0ea5e9", "icon": "🚗"},
    {"name": "Rent", "color": "#6366f1", "icon": "🏠"},
    {"name": "Entertainment", "color": "#ec4899", "icon": "🎬"},
    {"name": "Health", "color": "#14b8a6", "icon": "💊"},
]


class CategorySerializer(serializers.ModelSerializer):
    """``expense_count`` is annotated by the view (see CategoryViewSet)."""

    expense_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = ["id", "name", "color", "icon", "expense_count", "created_at"]
        read_only_fields = ["id", "created_at"]


class ExpenseSerializer(serializers.ModelSerializer):
    # Read-only copies of joined fields, so the table can render a row
    # without a second request per expense.
    category_name = serializers.CharField(source="category.name", read_only=True)
    category_color = serializers.CharField(source="category.color", read_only=True)

    class Meta:
        model = Expense
        fields = [
            "id",
            "category",
            "category_name",
            "category_color",
            "amount",
            "date",
            "note",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate_category(self, category: Category) -> Category:
        """Stop a user from filing an expense under someone else's category."""
        request = self.context.get("request")
        if request is not None and category.user_id != request.user.id:
            raise serializers.ValidationError(
                "That category belongs to another user."
            )
        return category


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["username", "email", "password"]

    # Atomic: if creating the default categories fails, the account is not
    # left behind half-built (a retry would then fail on "username exists").
    @transaction.atomic
    def create(self, validated_data):
        # create_user hashes the password; the plain value is never stored.
        user = User.objects.create_user(**validated_data)
        # A brand-new account with no categories cannot record an expense, so
        # every user starts with a sensible set they can rename or delete.
        Category.objects.bulk_create(
            [Category(user=user, **defaults) for defaults in DEFAULT_CATEGORIES]
        )
        return user
