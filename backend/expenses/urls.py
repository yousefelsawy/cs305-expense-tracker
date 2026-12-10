"""URL map for the expenses app, mounted at /api/ by config/urls.py.

The router generates the standard CRUD routes automatically:

    GET    /api/categories/          list
    POST   /api/categories/          create
    GET    /api/categories/<id>/     detail
    PUT    /api/categories/<id>/     full update
    PATCH  /api/categories/<id>/     partial update
    DELETE /api/categories/<id>/     delete

    ... and the same six for /api/expenses/.
"""
from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers import DefaultRouter

from . import views

# 🎬 3:25 · point at: two register() calls become twelve REST routes
router = DefaultRouter()
router.register("categories", views.CategoryViewSet, basename="category")
router.register("expenses", views.ExpenseViewSet, basename="expense")

urlpatterns = [
    # Authentication: register returns a token, login exchanges credentials
    # for one, logout throws it away.
    path("auth/register/", views.RegisterView.as_view(), name="register"),
    path("auth/login/", obtain_auth_token, name="login"),
    path("auth/logout/", views.LogoutView.as_view(), name="logout"),
    path("auth/me/", views.MeView.as_view(), name="me"),
    # Dashboard aggregates.
    path("summary/", views.SummaryView.as_view(), name="summary"),
    # Router-generated CRUD routes.
    path("", include(router.urls)),
]
