"""API views.

Two styles are used on purpose:

* ``ModelViewSet`` — generic CRUD (list/create/retrieve/update/delete) with
  almost no code, which is what DRF is for.
* hand-written ``APIView`` — for the places where the behaviour is not plain
  CRUD: registration, logout, "who am I", and the dashboard summary.

Security rule followed everywhere: a queryset never trusts an ID from the URL
or the request body. It always starts from ``request.user``, so user A cannot
read or edit user B's rows even by guessing IDs.
"""
from datetime import date
from decimal import Decimal

from django.db import IntegrityError
from django.db.models import Count, ProtectedError, Q, Sum
from django.db.models.functions import TruncMonth
from django.utils import timezone
from rest_framework import generics, status, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Category, Expense
from .serializers import CategorySerializer, ExpenseSerializer, RegisterSerializer


def parse_month(value: str) -> tuple[date, date]:
    """Turn ``"2026-12"`` into ``(2026-12-01, 2027-01-01)``.

    The half-open range ``[start, end)`` is what the ORM filters use, which is
    both index-friendly and avoids "last day of month" arithmetic.
    """
    try:
        year, month = (int(part) for part in value.split("-"))
        start = date(year, month, 1)
    except (ValueError, TypeError):
        raise ValidationError(
            {"month": "Use the format YYYY-MM, for example 2026-12."}
        )
    end = date(year + (month == 12), month % 12 + 1, 1)
    return start, end


def month_back(start: date, months: int) -> date:
    """First day of the month ``months`` before ``start``."""
    year, month = start.year, start.month - months
    while month <= 0:
        month += 12
        year -= 1
    return date(year, month, 1)


# 🎬 4:50 · SECURITY — point at: the view that hashes the password and returns a token
class RegisterView(generics.CreateAPIView):
    """POST /api/auth/register/ — create an account and return its token."""

    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response(
            {
                "token": token.key,
                "user": {"id": user.id, "username": user.username, "email": user.email},
            },
            status=status.HTTP_201_CREATED,
        )


# 🎬 5:10 · SECURITY — point at: logout deletes the token on the server
class LogoutView(APIView):
    """POST /api/auth/logout/ — invalidate the caller's token."""

    def post(self, request):
        Token.objects.filter(user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    """GET /api/auth/me/ — used by the front end to restore a session."""

    def get(self, request):
        return Response(
            {
                "id": request.user.id,
                "username": request.user.username,
                "email": request.user.email,
            }
        )


# 🎬 3:30 · API — point at: a viewset is CRUD in about ten lines
class CategoryViewSet(viewsets.ModelViewSet):
    """Full CRUD on /api/categories/ — a user only ever sees their own."""

    serializer_class = CategorySerializer

    def get_queryset(self):
        # annotate() drops Meta.ordering, so the alphabetical order (and the
        # stable pagination that depends on it) is requested explicitly.
        return (
            Category.objects.filter(user=self.request.user)
            .annotate(expense_count=Count("expenses"))
            .order_by("name", "id")
        )

    def perform_create(self, serializer):
        # The owner comes from the authenticated request, never from the body.
        # The unique constraint can still fire if two requests race past the
        # serializer's check; turn that into a normal 400, not a 500.
        try:
            serializer.save(user=self.request.user)
        except IntegrityError:
            raise ValidationError(
                {"name": "You already have a category with that name."}
            )

    def perform_update(self, serializer):
        try:
            serializer.save()
        except IntegrityError:
            raise ValidationError(
                {"name": "You already have a category with that name."}
            )

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {"detail": "This category still has expenses. Move them first."},
                status=status.HTTP_400_BAD_REQUEST,
            )


# 🎬 4:30 · point at: filters are query parameters (?month, ?category, ?search)
class ExpenseViewSet(viewsets.ModelViewSet):
    """Full CRUD on /api/expenses/ with optional filtering.

    Query parameters:
        ?month=2026-12         only that month
        ?category=3            only that category
        ?search=coffee         note or category name contains the text
    """

    serializer_class = ExpenseSerializer

    # 🎬 5:40 · point at: the invariant — every queryset starts from request.user
    def get_queryset(self):
        queryset = Expense.objects.filter(user=self.request.user).select_related(
            "category"
        )

        month = self.request.query_params.get("month")
        if month:
            start, end = parse_month(month)
            queryset = queryset.filter(date__gte=start, date__lt=end)

        category = self.request.query_params.get("category")
        if category:
            # str.isdigit() also accepts Unicode digits such as "²", which
            # int() then rejects — so convert and catch instead of trusting it.
            try:
                category_id = int(category)
            except (TypeError, ValueError):
                raise ValidationError({"category": "Use a numeric category id."})
            queryset = queryset.filter(category_id=category_id)

        search = self.request.query_params.get("search")
        if search:
            queryset = queryset.filter(
                Q(note__icontains=search) | Q(category__name__icontains=search)
            )

        return queryset

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


# 🎬 6:15 · CHARTS — point at: one endpoint, and SQL does the arithmetic
class SummaryView(APIView):
    """GET /api/summary/?month=2026-12 — every number the dashboard needs.

    One request returns the month total, a per-category breakdown, a per-day
    series and a six-month trend, so the React dashboard does not have to
    stitch five responses together (or download every expense to add them up
    in JavaScript).
    """

    def get(self, request):
        month = request.query_params.get("month") or timezone.localdate().strftime(
            "%Y-%m"
        )
        start, end = parse_month(month)

        expenses = Expense.objects.filter(
            user=request.user, date__gte=start, date__lt=end
        )
        total = expenses.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
        count = expenses.count()

        by_category = (
            expenses.values(
                "category_id", "category__name", "category__color", "category__icon"
            )
            .annotate(total=Sum("amount"))
            .order_by("-total")
        )

        # ``date`` is already a DateField, so it is its own day bucket: no
        # TruncDate() needed. (TruncDate is for DateTimeFields; on SQLite it
        # routes the value through a timezone-conversion UDF that cannot
        # handle a plain date.)
        by_day = (
            expenses.values("date")
            .annotate(total=Sum("amount"))
            .order_by("date")
        )

        # Six buckets ending at the selected month, zeros included: otherwise
        # a month without expenses disappears from the chart instead of
        # showing as "nothing spent".
        totals_by_month = {
            row["month"]: float(row["total"])
            for row in Expense.objects.filter(
                user=request.user, date__gte=month_back(start, 5), date__lt=end
            )
            .annotate(month=TruncMonth("date"))
            .values("month")
            .annotate(total=Sum("amount"))
        }
        trend = [
            {
                "month": month_back(start, offset).strftime("%Y-%m"),
                "total": totals_by_month.get(month_back(start, offset), 0.0),
            }
            for offset in range(5, -1, -1)
        ]

        total_float = float(total)
        return Response(
            {
                "month": f"{start.year:04d}-{start.month:02d}",
                "total": total_float,
                "count": count,
                "average": round(total_float / count, 2) if count else 0.0,
                "by_category": [
                    {
                        "id": row["category_id"],
                        "name": row["category__name"],
                        "color": row["category__color"],
                        "icon": row["category__icon"],
                        "total": float(row["total"]),
                        "share": round(float(row["total"]) / total_float * 100, 1)
                        if total_float
                        else 0.0,
                    }
                    for row in by_category
                ],
                "by_day": [
                    {"date": row["date"].isoformat(), "total": float(row["total"])}
                    for row in by_day
                ],
                "trend": trend,
            }
        )
