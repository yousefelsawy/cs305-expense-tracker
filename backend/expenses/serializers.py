"""Serializers turn model instances into JSON and back.

They are also the validation layer: bad input (negative amounts, someone
else's category) is rejected here with a 400 response, before it reaches the
database.
"""
import re

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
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

    # default=0 keeps the key present on create, when no annotation ran.
    expense_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Category
        fields = ["id", "name", "color", "icon", "expense_count", "created_at"]
        read_only_fields = ["id", "created_at"]
        # Let validate_icon turn "" into the default emoji instead of DRF
        # rejecting a blank string before validators run.
        extra_kwargs = {"icon": {"allow_blank": True}}

    def validate_name(self, value: str) -> str:
        """Reject a duplicate name with a 400 instead of letting the database
        raise an IntegrityError (which would become a 500)."""
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Give the category a name.")

        request = self.context.get("request")
        if request is not None:
            duplicates = Category.objects.filter(
                user=request.user, name__iexact=value
            )
            if self.instance is not None:
                duplicates = duplicates.exclude(pk=self.instance.pk)
            if duplicates.exists():
                raise serializers.ValidationError(
                    "You already have a category with that name."
                )
        return value

    def validate_color(self, value: str) -> str:
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
            raise serializers.ValidationError("Use a hex colour like #22d3ee.")
        return value.lower()

    def validate_icon(self, value: str) -> str:
        value = (value or "").strip()
        return value or "💸"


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
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    # 🎬 4:15 · point at: another user's category is rejected, on POST and on PATCH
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
    email = serializers.EmailField(required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ["username", "email", "password"]

    # 🎬 5:30 · point at: Django's validators actually run here (they did not, once)
    def validate_password(self, value: str) -> str:
        """Run Django's configured password validators.

        ``create_user`` hashes the password but does not validate it, so
        without this the validators in settings would never run and
        "password" would be accepted.
        """
        validate_password(value, self.instance)
        return value

    def validate_email(self, value: str) -> str:
        value = value.strip()
        if value and User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "An account with that email already exists."
            )
        return value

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
