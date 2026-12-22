from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework.validators import UniqueValidator
from django.core.exceptions import ValidationError

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    isAdmin = serializers.BooleanField(source='is_admin', read_only=True)
    
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'role', 'permissions', 'avatar', 'gender', 'birthday', 'isAdmin')
        read_only_fields = ('id', 'email', 'role', 'permissions', 'isAdmin')

class UserRegisterSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(
        required=True,
        validators=[UniqueValidator(queryset=User.objects.all())]
    )
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    confirm_password = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ('username', 'password', 'confirm_password', 'email')

    def validate(self, attrs):
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError({"password": "两次输入的密码不匹配"})
        try:
            validate_password(attrs['password'])
        except ValidationError as e:
            raise serializers.ValidationError(str(e))
        return attrs

    def create(self, validated_data):
        validated_data.pop('confirm_password')
        user = User.objects.create_user(**validated_data)
        return user

class UserLoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

class UserDetailSerializer(serializers.ModelSerializer):
    """用户详细信息序列化器"""
    isAdmin = serializers.BooleanField(source='is_admin', read_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'role', 'permissions', 'avatar', 'gender', 'birthday', 'isAdmin', 'is_staff', 'is_active', 'date_joined', 'last_login']
        read_only_fields = ['id', 'email', 'role', 'permissions', 'isAdmin', 'date_joined', 'last_login']

class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, data):
        if data['new_password'] != data['confirm_password']:
            raise serializers.ValidationError("两次输入的新密码不一致")
        try:
            validate_password(data['new_password'])
        except ValidationError as e:
            raise serializers.ValidationError(str(e))
        return data

class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()

class ResetPasswordSerializer(serializers.Serializer):
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, data):
        if data['new_password'] != data['confirm_password']:
            raise serializers.ValidationError("两次输入的新密码不一致")
        try:
            validate_password(data['new_password'])
        except ValidationError as e:
            raise serializers.ValidationError(str(e))
        return data 