from django.urls import path
from . import views
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r"projects", views.ProjectViewSet, basename="project")

urlpatterns = [
    # User endpoints
    path("users/", views.UserListView.as_view(), name="user-list"),
    path("users/<int:pk>/", views.UserDetailView.as_view(), name="user-detail"),
    # Document endpoints
    path("documents/", views.DocumentListView.as_view(), name="document-list"),
    path(
        "documents/<int:pk>/",
        views.DocumentDetailView.as_view(),
        name="document-detail",
    ),
    # JWT endpoints
    path("token/", views.CustomTokenObtainPairView.as_view(), name="jwt-create"),
    path("token/refresh/", views.CustomTokenRefreshView.as_view(), name="jwt-refresh"),
    path("logout/", views.LogoutView.as_view(), name="logout"),
] + router.urls
