"""Database models: the whole data model is two tables plus Django's user table.

Every row belongs to exactly one user, which is what makes the API safe:
queries are always filtered by ``request.user`` (see views.py).
"""
from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone


# 🎬 1:55 · DATA MODEL — point at: "class Category" (name, colour, emoji, owner)
class Category(models.Model):
    """A spending bucket such as "Food" or "Rent", private to one user."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="categories",
    )
    name = models.CharField(max_length=50)
    color = models.CharField(
        max_length=7,
        default="#6366f1",
        help_text="Hex colour used by the dashboard charts.",
    )
    icon = models.CharField(
        max_length=32,
        default="💸",
        help_text="A single emoji shown next to the name.",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        # Two users may both have a "Food" category, but one user may not
        # create the same name twice. This is enforced by the database, not
        # only by the serializer, so it also holds for direct ORM writes.
        # 🎬 2:10 · point at: UNIQUE (LOWER(name), user) — case-insensitive, per user
        constraints = [
            # Case-insensitive at the database level: "Food" and "food" would
            # otherwise be two categories that look identical on the
            # dashboard and in the expense dropdown.
            models.UniqueConstraint(
                Lower("name"),
                "user",
                name="unique_category_name_per_user",
            )
        ]
        verbose_name_plural = "categories"

    def __str__(self) -> str:
        return f"{self.icon} {self.name}"


class Expense(models.Model):
    """One amount of money spent on one day, in one category."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="expenses",
    )
    # PROTECT: a category that still has expenses cannot be deleted, which
    # prevents silently orphaning (or cascading away) financial records.
    # 🎬 2:30 · point at: PROTECT — a category with expenses cannot be deleted
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="expenses",
    )
    # 🎬 2:50 · point at: DecimalField — money is a decimal, never a float
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    date = models.DateField(default=timezone.localdate)
    note = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-id"]
        # The dashboard always asks for "this user, newest first", so the
        # database stores the rows in that order instead of sorting on every
        # request.
        # 🎬 3:05 · point at: the (user, -date) index behind every list request
        indexes = [
            models.Index(fields=["user", "-date"], name="expense_user_date_idx")
        ]

    def __str__(self) -> str:
        return f"{self.amount} — {self.category.name} on {self.date}"
