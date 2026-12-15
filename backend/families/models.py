from django.conf import settings
from django.db import models


class Guardian(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="guardian",
    )

    full_name = models.CharField(max_length=255)

    cpf = models.CharField(
        max_length=11,
        null=True,
        blank=True,
    )

    email = models.EmailField(
        null=True,
        blank=True,
    )

    phone = models.CharField(max_length=20)

    secondary_phone = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )

    birth_date = models.DateField()

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)