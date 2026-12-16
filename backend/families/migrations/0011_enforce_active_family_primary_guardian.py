from django.db import migrations


FORWARD_SQL = """
-- 1. Validate existing data before installing the triggers.

DO $$
BEGIN
    IF EXISTS (
        SELECT 1
        FROM families_family f
        LEFT JOIN families_familyguardian fg
            ON fg.family_id = f.id
            AND fg.is_primary = TRUE
            AND fg.ended_at IS NULL
        WHERE f.is_active = TRUE
        GROUP BY f.id
        HAVING COUNT(fg.id) <> 1
    ) THEN
        RAISE EXCEPTION
            'Existing data violates the active family primary guardian rule.';
    END IF;
END;
$$;


-- 2. Serialize family domain changes using a transaction-level advisory lock.

CREATE OR REPLACE FUNCTION families_lock_domain()
RETURNS TRIGGER AS $$
BEGIN
    PERFORM pg_advisory_xact_lock(73142, 1);

    RETURN NULL;
END;
$$ LANGUAGE plpgsql;


CREATE TRIGGER families_lock_family_domain_trigger
BEFORE INSERT OR UPDATE OR DELETE
ON families_family
FOR EACH STATEMENT
EXECUTE FUNCTION families_lock_domain();


CREATE TRIGGER families_lock_familyguardian_domain_trigger
BEFORE INSERT OR UPDATE OR DELETE
ON families_familyguardian
FOR EACH STATEMENT
EXECUTE FUNCTION families_lock_domain();


-- 3. Validate active families at transaction commit.

CREATE OR REPLACE FUNCTION families_check_primary_guardian()
RETURNS TRIGGER AS $$
DECLARE
    family_id_to_check BIGINT;
    family_ids BIGINT[];
    family_is_active BOOLEAN;
    primary_count BIGINT;
BEGIN
    IF TG_TABLE_NAME = 'families_family' THEN
        family_ids := ARRAY[NEW.id];

    ELSIF TG_OP = 'INSERT' THEN
        family_ids := ARRAY[NEW.family_id];

    ELSIF TG_OP = 'DELETE' THEN
        family_ids := ARRAY[OLD.family_id];

    ELSE
        family_ids := ARRAY[OLD.family_id, NEW.family_id];
    END IF;

    FOR family_id_to_check IN
        SELECT DISTINCT family_id
        FROM unnest(family_ids) AS items(family_id)
        WHERE family_id IS NOT NULL
        ORDER BY family_id
    LOOP
        SELECT is_active
        INTO family_is_active
        FROM families_family
        WHERE id = family_id_to_check;

        IF NOT FOUND OR family_is_active = FALSE THEN
            CONTINUE;
        END IF;

        SELECT COUNT(*)
        INTO primary_count
        FROM families_familyguardian
        WHERE family_id = family_id_to_check
          AND is_primary = TRUE
          AND ended_at IS NULL;

        IF primary_count <> 1 THEN
            RAISE EXCEPTION
                'Active family % must have exactly one active primary guardian.',
                family_id_to_check
                USING ERRCODE = '23514';
        END IF;
    END LOOP;

    RETURN NULL;
END;
$$ LANGUAGE plpgsql;


CREATE CONSTRAINT TRIGGER families_family_primary_guardian_check
AFTER INSERT OR UPDATE
ON families_family
DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW
EXECUTE FUNCTION families_check_primary_guardian();


CREATE CONSTRAINT TRIGGER families_guardian_primary_check
AFTER INSERT OR UPDATE OR DELETE
ON families_familyguardian
DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW
EXECUTE FUNCTION families_check_primary_guardian();
"""


REVERSE_SQL = """
DROP TRIGGER IF EXISTS families_guardian_primary_check
ON families_familyguardian;

DROP TRIGGER IF EXISTS families_family_primary_guardian_check
ON families_family;

DROP TRIGGER IF EXISTS families_lock_familyguardian_domain_trigger
ON families_familyguardian;

DROP TRIGGER IF EXISTS families_lock_family_domain_trigger
ON families_family;

DROP FUNCTION IF EXISTS families_check_primary_guardian();

DROP FUNCTION IF EXISTS families_lock_domain();
"""

class Migration(migrations.Migration):

    dependencies = [
        (
            "families",
            "0010_familyguardian_unique_active_guardian_per_family",
        ),
    ]

    operations = [
        migrations.RunSQL(
            sql=FORWARD_SQL,
            reverse_sql=REVERSE_SQL,
        ),
    ]