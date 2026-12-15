from django.conf import settings
from django.db import models
from django.db.models import Q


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

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Família {self.pk}"

class FamilyGuardian(models.Model):
    family = models.ForeignKey(
        Family,
        on_delete=models.PROTECT,
        related_name="guardian_links",
    )

    guardian = models.ForeignKey(
        Guardian,
        on_delete=models.PROTECT,
        related_name="family_links",
    )

    is_primary = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    ended_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["family"],
                condition=Q(
                    is_primary=True,
                    ended_at__isnull=True,
                ),
                name="unique_active_primary_guardian_per_family",
            ),

            models.UniqueConstraint(
                fields=["family", "guardian"],
                condition=Q(ended_at__isnull=True),
                name="unique_active_guardian_per_family",
            ),
        ]

    def __str__(self):
        return f"{self.guardian.full_name} - {self.family}"

class Child(models.Model):
    full_name = models.CharField(max_length=255)

    birth_date = models.DateField()

    family = models.ForeignKey(
        Family,
        on_delete=models.PROTECT,
        related_name="children",
    )

    address = models.ForeignKey(
        Address,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="children",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.full_name

class ChildGuardian(models.Model):
    child = models.ForeignKey(
        Child,
        on_delete=models.PROTECT,
        related_name="guardian_links",
    )

    guardian = models.ForeignKey(
        Guardian,
        on_delete=models.PROTECT,
        related_name="child_links",
    )

    relationship = models.CharField(max_length=50)

    is_legal_guardian = models.BooleanField(default=False)

    can_pick_up = models.BooleanField(default=False)

    receives_notifications = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    ended_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    def __str__(self):
        return f"{self.guardian.full_name} - {self.child.full_name}"