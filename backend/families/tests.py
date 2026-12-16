from datetime import date
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase, TransactionTestCase
from django.utils import timezone

from .services import (
    create_family,
    set_primary_guardian,
    end_guardian_link,
    deactivate_family,
    activate_family,
)
from .models import Family, FamilyGuardian, Guardian



class FamilyServicesTests(TestCase):

    def setUp(self):
        self.guardian = Guardian.objects.create(
            full_name="João da Silva",
            phone="91999999999",
            birth_date=date(1990, 5, 15),
        )

    def test_create_family_with_primary_guardian(self):
        family = create_family(guardian=self.guardian)

        self.assertIsNotNone(family.pk)
        self.assertTrue(family.is_active)

        guardian_link = FamilyGuardian.objects.get(
            family=family,
        )

        self.assertEqual(guardian_link.guardian, self.guardian)
        self.assertTrue(guardian_link.is_primary)
        self.assertIsNone(guardian_link.ended_at)

    def test_cannot_create_family_without_valid_guardian(self):
        guardian = Guardian(
            full_name="Responsável não cadastrado",
            phone="91988888888",
            birth_date=date(1990, 5, 15),
        )

        with self.assertRaises(ValidationError):
            create_family(guardian=guardian)

        self.assertEqual(Family.objects.count(), 0)

    @patch("families.services.FamilyGuardian.objects.create")
    def test_family_creation_rolls_back_if_guardian_link_fails(
        self,
        mock_create,
    ):
        mock_create.side_effect = Exception("Simulated failure")

        with self.assertRaises(Exception):
            create_family(guardian=self.guardian)

        self.assertEqual(Family.objects.count(), 0)

    def test_cannot_create_duplicate_active_guardian_link(self):
        family = create_family(guardian=self.guardian)

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                FamilyGuardian.objects.create(
                    family=family,
                    guardian=self.guardian,
                    is_primary=False,
                )

    def test_set_primary_guardian(self):
        family = create_family(guardian=self.guardian)

        second_guardian = Guardian.objects.create(
            full_name="Maria da Silva",
            phone="91977777777",
            birth_date=date(1992, 8, 20),
        )

        FamilyGuardian.objects.create(
            family=family,
            guardian=second_guardian,
            is_primary=False,
        )

        new_primary = set_primary_guardian(
            family=family,
            guardian=second_guardian,
        )

        old_primary = FamilyGuardian.objects.get(
            family=family,
            guardian=self.guardian,
        )

        self.assertTrue(new_primary.is_primary)
        self.assertFalse(old_primary.is_primary)
        self.assertIsNone(old_primary.ended_at)

    def test_cannot_set_unlinked_guardian_as_primary(self):
        family = create_family(guardian=self.guardian)

        unlinked_guardian = Guardian.objects.create(
            full_name="Pedro da Silva",
            phone="91966666666",
            birth_date=date(1995, 3, 10),
        )

        with self.assertRaises(ValidationError):
            set_primary_guardian(
                family=family,
                guardian=unlinked_guardian,
            )

    def test_can_change_primary_guardian_of_inactive_family(self):
        family = create_family(guardian=self.guardian)

        second_guardian = Guardian.objects.create(
            full_name="Maria da Silva",
            phone="91977777777",
            birth_date=date(1992, 8, 20),
        )

        FamilyGuardian.objects.create(
            family=family,
            guardian=second_guardian,
            is_primary=False,
        )

        family.is_active = False
        family.save(update_fields=["is_active"])

        new_primary = set_primary_guardian(
            family=family,
            guardian=second_guardian,
        )

        old_primary = FamilyGuardian.objects.get(
            family=family,
            guardian=self.guardian,
        )

        self.assertTrue(new_primary.is_primary)
        self.assertFalse(old_primary.is_primary)

    def test_setting_same_primary_guardian_changes_nothing(self):
        family = create_family(guardian=self.guardian)

        result = set_primary_guardian(
            family=family,
            guardian=self.guardian,
        )

        self.assertTrue(result.is_primary)

        self.assertEqual(
            FamilyGuardian.objects.filter(
                family=family,
                is_primary=True,
                ended_at__isnull=True,
            ).count(),
            1,
        )

    def test_end_non_primary_guardian_link(self):
        family = create_family(guardian=self.guardian)

        second_guardian = Guardian.objects.create(
            full_name="Maria da Silva",
            phone="91977777777",
            birth_date=date(1992, 8, 20),
        )

        FamilyGuardian.objects.create(
            family=family,
            guardian=second_guardian,
            is_primary=False,
        )

        ended_link = end_guardian_link(
            family=family,
            guardian=second_guardian,
        )

        self.assertIsNotNone(ended_link.ended_at)
        self.assertFalse(ended_link.is_primary)

    def test_cannot_end_primary_guardian_link_of_active_family(self):
        family = create_family(guardian=self.guardian)

        with self.assertRaises(ValidationError):
            end_guardian_link(
                family=family,
                guardian=self.guardian,
            )

        guardian_link = FamilyGuardian.objects.get(
            family=family,
            guardian=self.guardian,
        )

        self.assertIsNone(guardian_link.ended_at)

    def test_cannot_end_already_ended_guardian_link(self):
        family = create_family(guardian=self.guardian)

        family.is_active = False
        family.save(update_fields=["is_active"])

        guardian_link = FamilyGuardian.objects.get(
            family=family,
            guardian=self.guardian,
        )

        guardian_link.ended_at = timezone.now()
        guardian_link.save(update_fields=["ended_at"])

        with self.assertRaises(ValidationError):
            end_guardian_link(
                family=family,
                guardian=self.guardian,
            )

    def test_deactivate_family_preserves_guardian_links(self):
        family = create_family(guardian=self.guardian)

        deactivated_family = deactivate_family(family=family)

        guardian_link = FamilyGuardian.objects.get(
            family=family,
            guardian=self.guardian,
        )

        self.assertFalse(deactivated_family.is_active)
        self.assertTrue(guardian_link.is_primary)
        self.assertIsNone(guardian_link.ended_at)

    def test_deactivate_already_inactive_family(self):
        family = create_family(guardian=self.guardian)

        family.is_active = False
        family.save(update_fields=["is_active"])

        deactivated_family = deactivate_family(family=family)

        self.assertFalse(deactivated_family.is_active)

    def test_activate_family_with_valid_primary_guardian(self):
        family = create_family(guardian=self.guardian)

        deactivate_family(family=family)

        activated_family = activate_family(family=family)

        self.assertTrue(activated_family.is_active)

        guardian_link = FamilyGuardian.objects.get(
            family=family,
            guardian=self.guardian,
        )

        self.assertTrue(guardian_link.is_primary)
        self.assertIsNone(guardian_link.ended_at)

    def test_cannot_activate_family_without_primary_guardian(self):
        family = create_family(guardian=self.guardian)

        deactivate_family(family=family)

        end_guardian_link(
            family=family,
            guardian=self.guardian,
        )

        with self.assertRaises(ValidationError):
            activate_family(family=family)

        family.refresh_from_db()

        self.assertFalse(family.is_active)

    def test_activate_already_active_family(self):
        family = create_family(guardian=self.guardian)

        activated_family = activate_family(family=family)

        self.assertTrue(activated_family.is_active)

class FamilyDatabaseConstraintTests(TransactionTestCase):

    def setUp(self):
        self.guardian = Guardian.objects.create(
            full_name="Maria da Silva",
            phone="91988888888",
            birth_date=date(1985, 3, 20),
        )

        self.family = create_family(
            guardian=self.guardian,
        )

    def test_database_rejects_active_family_without_primary_guardian(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                FamilyGuardian.objects.filter(
                    family=self.family,
                    is_primary=True,
                    ended_at__isnull=True,
                ).update(is_primary=False)