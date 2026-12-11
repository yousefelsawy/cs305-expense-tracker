"""Create a demo account filled with six months of realistic expenses.

    python manage.py seed_demo
    python manage.py seed_demo --admin --today 2026-12-10

The random sample is fixed (seed 42), but the *dates* are relative to "today", and
the current month is capped at today's day number — so the same command produces
different totals when run on different days. Pass ``--today`` to pin the anchor
and make the data byte-for-byte reproducible (that is how the screenshots and the
figures in the report and the video script were produced).
"""
import random
from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from expenses.models import Category, Expense

User = get_user_model()

CATEGORIES = [
    # name, colour, icon, (min, max) amount
    ("Food", "#f97316", "🍔", (25, 180)),
    ("Groceries", "#22c55e", "🛒", (80, 450)),
    ("Transport", "#0ea5e9", "🚗", (15, 120)),
    ("Rent", "#6366f1", "🏠", (3000, 3000)),
    ("Entertainment", "#ec4899", "🎬", (40, 250)),
    ("Health", "#14b8a6", "💊", (30, 400)),
]

NOTES = {
    "Food": ["lunch", "coffee", "dinner with friends", "takeaway"],
    "Groceries": ["weekly shop", "supermarket", "vegetables"],
    "Transport": ["fuel", "taxi", "bus pass"],
    "Rent": ["monthly rent"],
    "Entertainment": ["cinema", "cinema", "football match"],
    "Health": ["pharmacy", "dentist"],
}


class Command(BaseCommand):
    help = "Create (or reset) the demo user with sample expenses."

    def add_arguments(self, parser):
        parser.add_argument("--username", default="demo")
        parser.add_argument("--password", default="demo12345")
        parser.add_argument(
            "--admin",
            action="store_true",
            help="Also grant staff/superuser so the demo account can open /admin/.",
        )
        parser.add_argument(
            "--today",
            default=None,
            metavar="YYYY-MM-DD",
            help="Pin the anchor date so the generated data is reproducible across days.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        rng = random.Random(42)  # deterministic sample data
        username = options["username"]

        user, created = User.objects.get_or_create(
            username=username, defaults={"email": f"{username}@example.com"}
        )
        user.set_password(options["password"])
        # Off by default: a superuser demo account is a local convenience,
        # not something a public deployment should hand out.
        user.is_staff = bool(options["admin"])
        user.is_superuser = bool(options["admin"])
        user.save()

        # Reset so the command can be re-run without duplicating rows.
        Expense.objects.filter(user=user).delete()
        Category.objects.filter(user=user).delete()

        categories = {
            name: Category.objects.create(user=user, name=name, color=color, icon=icon)
            for name, color, icon, _ in CATEGORIES
        }

        today = (
            date.fromisoformat(options["today"])
            if options["today"]
            else timezone.localdate()
        )
        # Walk back through the current month and the five before it.
        for offset in range(5, -1, -1):
            year, month = today.year, today.month - offset
            while month <= 0:
                month += 12
                year -= 1
            first = date(year, month, 1)
            days_in_month = (date(year + (month == 12), month % 12 + 1, 1) - first).days
            days_in_month = min(days_in_month, today.day) if offset == 0 else days_in_month

            for _ in range(rng.randint(14, 22)):
                name, _, _, (low, high) = rng.choice(CATEGORIES)
                if name == "Rent":
                    day = 1
                    amount = Decimal("3000.00")
                else:
                    day = rng.randint(1, max(days_in_month, 1))
                    amount = Decimal(rng.randint(low, high)).quantize(Decimal("0.01"))
                Expense.objects.create(
                    user=user,
                    category=categories[name],
                    amount=amount,
                    date=date(year, month, day),
                    note=rng.choice(NOTES[name]),
                )

        total = Expense.objects.filter(user=user).count()
        self.stdout.write(
            self.style.SUCCESS(
                f"Demo user '{username}' ({options['password']}) ready with {total} expenses."
            )
        )
