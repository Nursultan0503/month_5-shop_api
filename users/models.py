import random
from django.conf import settings
from django.db import models


def generate_six_digit_code() -> str:
    rng = random.SystemRandom()
    return f"{rng.randint(0, 999999):06d}"


class ConfirmationCode(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='confirmation_code',
        verbose_name='Пользователь',
    )
    code = models.CharField(
        max_length=6,
        verbose_name='6-значный код подтверждения',
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания',
    )

    def __str__(self):
        return f"{self.user.username} — {self.code}"

    class Meta:
        verbose_name = 'Код подтверждения'
        verbose_name_plural = 'Коды подтверждения'