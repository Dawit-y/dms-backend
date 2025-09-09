from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from rest_framework import generics, permissions
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.views import APIView, status
from rest_framework.viewsets import ModelViewSet
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.views import TokenRefreshView

from .models import User, Document, Project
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
                    secure=False,  # Use True in production with HTTPS
                    samesite="Lax",
                    path="/api/token/refresh",
                )
        return response


@method_decorator(csrf_exempt, name="dispatch")
class CustomTokenRefreshView(TokenRefreshView):
    def post(self, request, *args, **kwargs):
        refresh_token = request.COOKIES.get("refresh_token")
        if not refresh_token:
            return Response(
                {"detail": "Refresh token not provided."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        mutable_data = request.data.copy()
        mutable_data["refresh"] = refresh_token
        request._full_data = mutable_data

        # Call the parent post method to get the tokens
        response = super().post(request, *args, **kwargs)

        if response.status_code == 200:
            # Get user from token
            access_token = response.data.get("access")
            if access_token:
                from rest_framework_simplejwt.tokens import AccessToken

                token = AccessToken(access_token)
                user_id = token.payload.get("user_id")

                if user_id:
                    user = User.objects.get(id=user_id)
                    user_data = UserSerializer(user).data
                    response.data["user"] = user_data

            # Set refresh token as cookie
            refresh = response.data.pop("refresh", None)
            if refresh:
                response.set_cookie(
                    key="refresh_token",
                    value=refresh,
                    httponly=True,
                    secure=False,  # Set to False in development if HTTPS is not used
                    samesite="Lax",
                    max_age=7 * 24 * 60 * 60,
                    path="/api/token/refresh",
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
        response.delete_cookie("refresh_token")
        return response


class UserListView(generics.ListCreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]


class UserDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]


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
