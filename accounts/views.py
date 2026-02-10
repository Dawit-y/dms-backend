from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from rest_framework import generics, permissions
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.views import APIView, status
from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.views import TokenRefreshView
from django.contrib.auth.models import Group, Permission
from rest_framework.permissions import IsAdminUser

from dms import settings
from .serializers import (
    GroupSerializer,
    PermissionSerializer,
    ProductSerializer,
    ProjectPaymentSerializer,
)
from .pagination import CustomPagination


from .models import Product, ProjectPayment, User, Document, Project
from .serializers import DocumentSerializer, ProjectSerializer
from .user_serializer import UserSerializer
from .filters import ProjectFilter
from .user_serializer import MyTokenObtainPairSerializer

from drf_spectacular.utils import extend_schema


@method_decorator(csrf_exempt, name="dispatch")
class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == status.HTTP_200_OK:
            user = User.objects.get(email=request.data.get("email"))
            user_data = UserSerializer(user).data

            # Include user data in the response
            response.data["user"] = user_data

            # Set refresh token as cookie
            refresh_token = response.data.pop("refresh", None)
            if refresh_token:
                response.set_cookie(
                    key="refresh_token",
                    value=refresh_token,
                    httponly=True,
                    secure=not settings.DEBUG,  # Use True in production with HTTPS
                    samesite="Lax",
                    max_age=7 * 24 * 60 * 60,  # 7 days
                    path="/",
                )
        return response


@method_decorator(csrf_exempt, name="dispatch")
class CustomTokenRefreshView(TokenRefreshView):
    def post(self, request, *args, **kwargs):
        refresh_token = request.COOKIES.get("refresh_token")

        if not refresh_token:
            return Response(
                {"detail": "Refresh token not provided."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        # Pass the refresh token directly to the serializer
        serializer = self.get_serializer(data={"refresh": refresh_token})

        try:
            serializer.is_valid(raise_exception=True)
        except Exception:
            return Response(
                {"detail": "Token is invalid or expired", "code": "token_not_valid"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        response_data = serializer.validated_data

        # Get user from token if access token is present
        access_token = response_data.get("access")
        if access_token:
            from rest_framework_simplejwt.tokens import AccessToken

            token = AccessToken(access_token)
            user_id = token.payload.get("user_id")

            if user_id:
                user = User.objects.get(id=user_id)
                user_data = UserSerializer(user).data
                response_data["user"] = user_data

        response = Response(response_data, status=status.HTTP_200_OK)

        # Set new refresh token as cookie if rotation is enabled
        refresh = response_data.pop("refresh", None)
        if refresh:
            response.set_cookie(
                key="refresh_token",
                value=refresh,
                httponly=True,
                secure=not settings.DEBUG,
                samesite="Lax",
                max_age=7 * 24 * 60 * 60,
                path="/",
            )
        return response


@method_decorator(csrf_exempt, name="dispatch")
class LogoutView(APIView):
    @extend_schema(
        request=None,
        responses={
            200: {"type": "object", "properties": {"message": {"type": "string"}}}
        },
    )
    def post(self, request, *args, **kwargs):
        response = Response(
            {"message": "Logged out successfully"}, status=status.HTTP_200_OK
        )
        response.delete_cookie("refresh_token", path="/")
        return response


class UserListView(generics.ListCreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = CustomPagination


class UserDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = CustomPagination


class DocumentListView(generics.ListCreateAPIView):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def get_queryset(self):
        return Document.objects.filter(user=self.request.user)


class DocumentDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Document.objects.filter(user=self.request.user)


class ProjectViewSet(ModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    filterset_class = ProjectFilter
    pagination_class = CustomPagination


class ProductViewSet(ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    pagination_class = CustomPagination


class PermissionViewSet(ReadOnlyModelViewSet):
    """
    API endpoint that allows listing of permissions.
    """

    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [IsAdminUser]


class GroupViewSet(ModelViewSet):
    """
    API endpoint that allows groups to be viewed or edited.
    """

    queryset = Group.objects.all()
    serializer_class = GroupSerializer
    permission_classes = [IsAdminUser]


class ProjectPaymentViewSet(ModelViewSet):
    serializer_class = ProjectPaymentSerializer
    pagination_class = CustomPagination

    def get_queryset(self):
        return ProjectPayment.objects.filter(project_id=self.kwargs["project__pk"])

    def perform_create(self, serializer):
        serializer.save(project_id=self.kwargs["project__pk"])
