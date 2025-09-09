from rest_framework import serializers
from .models import User, Document, Project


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
