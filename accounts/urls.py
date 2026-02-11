from django.urls import path
from . import views
from rest_framework_nested import routers

router = routers.DefaultRouter()
router.register(r"projects", views.ProjectViewSet, basename="project")

projects_router = routers.NestedSimpleRouter(router, r"projects", lookup="project")
projects_router.register(
    r"payments", views.ProjectPaymentViewSet, basename="project-payments"
)

router.register(r"products", views.ProductViewSet, basename="product")
router.register(r"permissions", views.PermissionViewSet, basename="permission")
router.register(r"groups", views.GroupViewSet, basename="group")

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
    path("auth/me/", views.CurrentUserView.as_view(), name="current_user"),
] + router.urls
