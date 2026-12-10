"""Root URL configuration.

The whole JSON API lives under /api/ and is described in expenses/urls.py.
/api-auth/ adds the browsable-API login/logout links used during a demo.
"""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    # 🎬 3:20 · API — point at: "/api/" is a URL prefix, not a folder. It lives here.
    path("api/", include("expenses.urls")),
    path("api-auth/", include("rest_framework.urls")),
]
