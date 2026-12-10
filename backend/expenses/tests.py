"""API tests — run with:  python manage.py test

These are the "does the security actually hold?" tests: the interesting cases
are not the happy path but cross-user access, bad input, and aggregation maths.
"""
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .models import Category, Expense

User = get_user_model()


# 🎬 7:35 · TESTS — point at: 28 tests; "the interesting ones are not happy paths"
class ExpenseApiTests(APITestCase):
    def setUp(self):
        self.alice = User.objects.create_user("alice", password="sup3r-secret-pw")
        self.bob = User.objects.create_user("bob", password="sup3r-secret-pw")
        self.alice_food = Category.objects.create(
            user=self.alice, name="Food", color="#f97316", icon="🍔"
        )
        self.alice_rent = Category.objects.create(
            user=self.alice, name="Rent", color="#6366f1", icon="🏠"
        )
        self.bob_food = Category.objects.create(user=self.bob, name="Food")
        self.alice_token = Token.objects.create(user=self.alice)
        self.bob_token = Token.objects.create(user=self.bob)

    def login_as(self, user):
        token = self.alice_token if user is self.alice else self.bob_token
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

    # ---------------------------------------------------------------- auth
    def test_expense_list_requires_authentication(self):
        response = self.client.get(reverse("expense-list"))
        self.assertIn(response.status_code, (401, 403))

    def test_login_returns_a_token(self):
        response = self.client.post(
            reverse("login"), {"username": "alice", "password": "sup3r-secret-pw"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["token"], self.alice_token.key)

    def test_register_creates_user_and_returns_token(self):
        response = self.client.post(
            reverse("register"),
            {"username": "carol", "email": "carol@example.com", "password": "an0ther-secret"},
        )
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.data["token"])
        self.assertTrue(User.objects.filter(username="carol").exists())

    def test_register_gives_the_new_user_default_categories(self):
        self.client.post(
            reverse("register"),
            {"username": "dave", "email": "dave@example.com", "password": "an0ther-secret"},
        )
        dave = User.objects.get(username="dave")
        categories = Category.objects.filter(user=dave)
        self.assertEqual(categories.count(), 6)
        self.assertEqual(
            set(categories.values_list("name", flat=True)),
            {"Food", "Groceries", "Transport", "Rent", "Entertainment", "Health"},
        )
        # Nobody else's categories are touched.
        self.assertEqual(Category.objects.filter(user=self.alice).count(), 2)

    def test_cannot_move_an_expense_into_another_users_category(self):
        expense = Expense.objects.create(
            user=self.alice, category=self.alice_food, amount=Decimal("10.00"),
            date="2026-12-01",
        )
        self.login_as(self.alice)
        response = self.client.patch(
            reverse("expense-detail", args=[expense.id]),
            {"category": self.bob_food.id},
        )
        self.assertEqual(response.status_code, 400)
        expense.refresh_from_db()
        self.assertEqual(expense.category_id, self.alice_food.id)

    # ---------------------------------------------------------- isolation
    def test_user_only_sees_their_own_expenses(self):
        Expense.objects.create(
            user=self.alice, category=self.alice_food, amount=Decimal("10.00"),
            date="2026-12-01", note="lunch",
        )
        Expense.objects.create(
            user=self.bob, category=self.bob_food, amount=Decimal("99.00"),
            date="2026-12-01", note="bob's lunch",
        )

        self.login_as(self.alice)
        response = self.client.get(reverse("expense-list"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["note"], "lunch")

    def test_cannot_create_expense_in_another_users_category(self):
        self.login_as(self.alice)
        response = self.client.post(
            reverse("expense-list"),
            {"category": self.bob_food.id, "amount": "5.00", "date": "2026-12-02"},
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("category", response.data)

    # ------------------------------------------------------------- filters
    def test_filter_expenses_by_month(self):
        Expense.objects.create(
            user=self.alice, category=self.alice_food, amount=Decimal("10.00"),
            date="2026-01-15",
        )
        Expense.objects.create(
            user=self.alice, category=self.alice_food, amount=Decimal("20.00"),
            date="2026-02-15",
        )

        self.login_as(self.alice)
        response = self.client.get(reverse("expense-list"), {"month": "2026-01"})

        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["amount"], "10.00")

    def test_invalid_month_is_rejected(self):
        self.login_as(self.alice)
        response = self.client.get(reverse("expense-list"), {"month": "12-2026"})
        self.assertEqual(response.status_code, 400)

    # ------------------------------------------------------------- summary
    def test_summary_aggregates_the_selected_month(self):
        Expense.objects.create(
            user=self.alice, category=self.alice_rent, amount=Decimal("1000.00"),
            date="2026-12-01",
        )
        Expense.objects.create(
            user=self.alice, category=self.alice_food, amount=Decimal("40.00"),
            date="2026-12-02",
        )
        Expense.objects.create(
            user=self.alice, category=self.alice_food, amount=Decimal("60.00"),
            date="2026-12-02",
        )
        # Another month, must not be counted.
        Expense.objects.create(
            user=self.alice, category=self.alice_food, amount=Decimal("500.00"),
            date="2026-11-30",
        )

        self.login_as(self.alice)
        response = self.client.get(reverse("summary"), {"month": "2026-12"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total"], 1100.0)
        self.assertEqual(response.data["count"], 3)
        self.assertEqual(response.data["by_category"][0]["name"], "Rent")
        self.assertEqual(response.data["by_category"][0]["total"], 1000.0)
        # Two entries on 2026-12-02 are summed into one day.
        self.assertEqual(len(response.data["by_day"]), 2)

    # ------------------------------------------------------------ category
    def test_category_with_expenses_cannot_be_deleted(self):
        Expense.objects.create(
            user=self.alice, category=self.alice_food, amount=Decimal("10.00"),
            date="2026-12-01",
        )
        self.login_as(self.alice)
        response = self.client.delete(reverse("category-detail", args=[self.alice_food.id]))
        self.assertEqual(response.status_code, 400)
        self.assertTrue(Category.objects.filter(id=self.alice_food.id).exists())

    def test_category_creation_assigns_the_request_user(self):
        self.login_as(self.alice)
        response = self.client.post(
            reverse("category-list"), {"name": "Travel", "color": "#0ea5e9"}
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Category.objects.get(id=response.data["id"]).user, self.alice)

    def test_duplicate_category_name_is_rejected_not_a_500(self):
        self.login_as(self.alice)
        response = self.client.post(reverse("category-list"), {"name": "food"})
        # Case-insensitive: "food" collides with the existing "Food".
        self.assertEqual(response.status_code, 400)
        self.assertIn("name", response.data)
        self.assertEqual(Category.objects.filter(user=self.alice).count(), 2)

    def test_renaming_a_category_to_an_existing_name_is_rejected(self):
        self.login_as(self.alice)
        response = self.client.patch(
            reverse("category-detail", args=[self.alice_rent.id]), {"name": "Food"}
        )
        self.assertEqual(response.status_code, 400)
        self.alice_rent.refresh_from_db()
        self.assertEqual(self.alice_rent.name, "Rent")

    def test_can_rename_and_recolour_own_category(self):
        self.login_as(self.alice)
        response = self.client.patch(
            reverse("category-detail", args=[self.alice_rent.id]),
            {"name": "Housing", "color": "#0ea5e9", "icon": "🏠"},
        )
        self.assertEqual(response.status_code, 200)
        self.alice_rent.refresh_from_db()
        self.assertEqual(self.alice_rent.name, "Housing")
        self.assertEqual(self.alice_rent.color, "#0ea5e9")

    def test_category_colour_must_be_a_hex_value(self):
        self.login_as(self.alice)
        response = self.client.post(
            reverse("category-list"), {"name": "Travel", "color": "blue"}
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("color", response.data)

    def test_categories_are_listed_alphabetically(self):
        self.login_as(self.alice)
        response = self.client.get(reverse("category-list"))
        names = [row["name"] for row in response.data["results"]]
        self.assertEqual(names, sorted(names))

    def test_created_category_includes_an_expense_count(self):
        self.login_as(self.alice)
        response = self.client.post(reverse("category-list"), {"name": "Travel"})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["expense_count"], 0)

    def test_blank_icon_falls_back_to_the_default_emoji(self):
        self.login_as(self.alice)
        response = self.client.post(
            reverse("category-list"), {"name": "Travel", "icon": ""}
        )
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.data["icon"])

    def test_category_is_private_to_its_owner(self):
        self.login_as(self.bob)  # bob must not reach alice's categories
        detail = reverse("category-detail", args=[self.alice_food.id])

        self.assertEqual(self.client.get(detail).status_code, 404)
        self.assertEqual(
            self.client.patch(detail, {"name": "Hijacked"}).status_code, 404
        )
        self.assertEqual(self.client.delete(detail).status_code, 404)

        self.alice_food.refresh_from_db()
        self.assertEqual(self.alice_food.name, "Food")

    # ---------------------------------------------------------------- auth
    def test_weak_password_is_rejected(self):
        response = self.client.post(
            reverse("register"),
            {"username": "weak", "email": "weak@example.com", "password": "password"},
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("password", response.data)
        self.assertFalse(User.objects.filter(username="weak").exists())

    def test_duplicate_email_is_rejected(self):
        User.objects.create_user(
            "existing", email="same@example.com", password="sup3r-secret-pw"
        )
        response = self.client.post(
            reverse("register"),
            {"username": "another", "email": "same@example.com", "password": "an0ther-secret"},
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("email", response.data)

    def test_logout_invalidates_the_token(self):
        self.login_as(self.alice)
        self.assertEqual(self.client.get(reverse("me")).status_code, 200)

        self.assertEqual(self.client.post(reverse("logout")).status_code, 204)
        # The same header must now be refused.
        self.assertEqual(self.client.get(reverse("me")).status_code, 401)

    def test_me_returns_the_authenticated_user(self):
        self.login_as(self.bob)
        response = self.client.get(reverse("me"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["username"], "bob")

    # ------------------------------------------------------------- summary
    def test_summary_is_isolated_per_user(self):
        Expense.objects.create(
            user=self.alice, category=self.alice_food, amount=Decimal("30.00"),
            date="2026-12-01",
        )
        Expense.objects.create(
            user=self.bob, category=self.bob_food, amount=Decimal("42.00"),
            date="2026-12-01",
        )
        self.login_as(self.alice)
        response = self.client.get(reverse("summary"), {"month": "2026-12"})
        self.assertEqual(response.data["total"], 30.0)

    def test_summary_excludes_the_next_month(self):
        Expense.objects.create(
            user=self.alice, category=self.alice_food, amount=Decimal("10.00"),
            date="2026-12-31",
        )
        Expense.objects.create(
            user=self.alice, category=self.alice_food, amount=Decimal("99.00"),
            date="2027-01-01",
        )
        self.login_as(self.alice)
        response = self.client.get(reverse("summary"), {"month": "2026-12"})
        self.assertEqual(response.data["total"], 10.0)

    def test_trend_always_has_six_months_including_empty_ones(self):
        Expense.objects.create(
            user=self.alice, category=self.alice_food, amount=Decimal("10.00"),
            date="2026-12-01",
        )
        self.login_as(self.alice)
        response = self.client.get(reverse("summary"), {"month": "2026-12"})

        trend = response.data["trend"]
        self.assertEqual(len(trend), 6)
        self.assertEqual(trend[0]["month"], "2026-07")
        self.assertEqual(trend[-1]["month"], "2026-12")
        self.assertEqual([row["total"] for row in trend[:-1]], [0.0] * 5)

    def test_invalid_category_filter_is_a_400_not_a_500(self):
        self.login_as(self.alice)
        # "²" passes str.isdigit() but int() rejects it.
        response = self.client.get(reverse("expense-list"), {"category": "²"})
        self.assertEqual(response.status_code, 400)
