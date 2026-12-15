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

    address = models.ForeignKey(
        "Address",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="guardians",
    )

class Address(models.Model):
    postal_code = models.CharField(max_length=8)
    street = models.CharField(max_length=255)
    number = models.CharField(max_length=20)
    complement = models.CharField(
        max_length=255,
        blank=True,
    )
    neighborhood = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=2)
    country = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.street}, {self.number} - {self.city}/{self.state}"


class Family(models.Model):
    address = models.ForeignKey(
        Address,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="families",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Família {self.pk}"