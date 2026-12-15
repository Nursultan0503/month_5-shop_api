from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import ConfirmationCode, generate_six_digit_code

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password']

    def _unique_code(self) -> str:
        code = generate_six_digit_code()
        while ConfirmationCode.objects.filter(code=code).exists():
            code = generate_six_digit_code()
        return code

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password'],
            is_active=False,
        )
        ConfirmationCode.objects.create(user=user, code=self._unique_code())
        return user


class ConfirmUserSerializer(serializers.Serializer):
    code = serializers.CharField(min_length=6, max_length=6)

    def validate_code(self, value):
        cleaned = value.strip()
        if not cleaned.isdigit() or len(cleaned) != 6:
            raise serializers.ValidationError("Код должен состоять ровно из 6 цифр.")
        try:
            confirmation = ConfirmationCode.objects.select_related('user').get(code=cleaned)
        except ConfirmationCode.DoesNotExist:
            raise serializers.ValidationError("Неверный код подтверждения.")
        self.context['confirmation'] = confirmation
        return cleaned

    def save(self, **kwargs):
        confirmation = self.context['confirmation']
        user = confirmation.user
        user.is_active = True
        user.save(update_fields=['is_active'])
        confirmation.delete()
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')

        try:
            user_obj = User.objects.get(username=username)
        except User.DoesNotExist:
            raise serializers.ValidationError("Неверный логин или пароль.")

        if not user_obj.check_password(password):
            raise serializers.ValidationError("Неверный логин или пароль.")

        if not user_obj.is_active:
            raise serializers.ValidationError(
                "Аккаунт не подтверждён. Подтвердите регистрацию через /api/v1/users/confirm/."
            )

        attrs['user'] = user_obj
        return attrs