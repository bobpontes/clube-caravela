from django.core.exceptions import ValidationError
from django.db import connection, transaction
from django.utils import timezone

from .models import Family, FamilyGuardian, Guardian

def _lock_family_domain():
    """
    Acquires a transaction-level lock for family domain operations.
    """

    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT pg_advisory_xact_lock(%s, %s)",
            [73142, 1],
        )

@transaction.atomic
def create_family(
    *,
    guardian: Guardian,
    address=None,
) -> Family:
    """
    Creates a family with its primary guardian atomically.
    """
    _lock_family_domain()

    if not isinstance(guardian, Guardian) or guardian.pk is None:
        raise ValidationError(
            "A family must have a previously registered guardian."
        )

    family = Family.objects.create(
        address=address,
        is_active=True,
    )

    FamilyGuardian.objects.create(
        family=family,
        guardian=guardian,
        is_primary=True,
    )

    return family

@transaction.atomic
def set_primary_guardian(
    *,
    family: Family,
    guardian: Guardian,
) -> FamilyGuardian:
    """
    Sets an existing active family guardian as the primary guardian.
    """

    _lock_family_domain()

    locked_family = Family.objects.select_for_update().get(
        pk=family.pk,
    )

    guardian_link = (
        FamilyGuardian.objects.select_for_update()
        .filter(
            family=locked_family,
            guardian=guardian,
            ended_at__isnull=True,
        )
        .first()
    )

    if guardian_link is None:
        raise ValidationError(
            "The guardian must have an active link with the family."
        )

    if guardian_link.is_primary:
        return guardian_link

    FamilyGuardian.objects.filter(
        family=locked_family,
        is_primary=True,
        ended_at__isnull=True,
    ).update(is_primary=False)

    guardian_link.is_primary = True
    guardian_link.save(update_fields=["is_primary", "updated_at"])

    return guardian_link

@transaction.atomic
def end_guardian_link(
    *,
    family: Family,
    guardian: Guardian,
) -> FamilyGuardian:
    """
    Ends an active guardian link with a family.
    """
    _lock_family_domain()

    locked_family = Family.objects.select_for_update().get(
        pk=family.pk,
    )

    guardian_link = (
        FamilyGuardian.objects.select_for_update()
        .filter(
            family=locked_family,
            guardian=guardian,
            ended_at__isnull=True,
        )
        .first()
    )

    if guardian_link is None:
        raise ValidationError(
            "The guardian does not have an active link with the family."
        )

    if locked_family.is_active and guardian_link.is_primary:
        raise ValidationError(
            "An active family must have a primary guardian."
        )

    guardian_link.ended_at = timezone.now()
    guardian_link.save(update_fields=["ended_at", "updated_at"])

    return guardian_link

@transaction.atomic
def deactivate_family(
    *,
    family: Family,
) -> Family:
    """
    Deactivates a family without ending its guardian links.
    """

    _lock_family_domain()

    locked_family = Family.objects.select_for_update().get(
        pk=family.pk,
    )

    if not locked_family.is_active:
        return locked_family

    locked_family.is_active = False
    locked_family.save(update_fields=["is_active", "updated_at"])

    return locked_family

@transaction.atomic
def activate_family(
    *,
    family: Family,
) -> Family:
    """
    Activates a family if it has exactly one active primary guardian.
    """
    _lock_family_domain()

    locked_family = Family.objects.select_for_update().get(
        pk=family.pk,
    )

    if locked_family.is_active:
        return locked_family

    primary_guardians_count = FamilyGuardian.objects.filter(
        family=locked_family,
        is_primary=True,
        ended_at__isnull=True,
    ).count()

    if primary_guardians_count != 1:
        raise ValidationError(
            "A family must have exactly one active primary guardian."
        )

    locked_family.is_active = True
    locked_family.save(update_fields=["is_active", "updated_at"])

    return locked_family