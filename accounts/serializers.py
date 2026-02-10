from rest_framework import serializers
from .models import Product, ProjectPayment, User, Document, Project
from django.contrib.auth.models import Group, Permission


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "phone_number",
            "is_staff",
            "is_active",
        ]
        read_only_fields = ["is_staff", "is_active"]


class DocumentSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    size = serializers.IntegerField(read_only=True)
    type = serializers.CharField(read_only=True)

    class Meta:
        model = Document
        fields = [
            "id",
            "title",
            "file",
            "size",
            "type",
            "user",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["size", "type", "user", "created_at", "updated_at"]


class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = [
            "id",
            "title",
            "budget",
            "status",
            "description",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ("id", "name", "codename")


class GroupSerializer(serializers.ModelSerializer):
    permissions = serializers.SlugRelatedField(
        slug_field="codename", queryset=Permission.objects.all(), many=True
    )

    class Meta:
        model = Group
        fields = ("id", "name", "permissions")


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "price",
            "description",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]


class ProjectPaymentSerializer(serializers.ModelSerializer):
    # Display the string label for choices in the API if preferred
    payment_method_display = serializers.CharField(
        source="get_payment_method_display", read_only=True
    )
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = ProjectPayment
        fields = [
            "id",
            "uuid",
            "project",
            "amount",
            "payment_date",
            "payment_method",
            "payment_method_display",
            "status",
            "status_display",
            "receipt_number",
            "description",
        ]
        read_only_fields = ["id"]
