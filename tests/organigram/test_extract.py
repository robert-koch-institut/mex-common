from mex.common.models import ExtractedOrganizationalUnit
from mex.common.organigram.extract import (
    extract_organigram_units,
    get_extracted_unit_by_synonyms,
    get_unit_merged_ids_by_emails,
    get_unit_merged_ids_by_synonyms,
)
from mex.common.seed.models import SeedOrganizationalUnit
from mex.common.types import Text


def test_extract_organigram_units(
    child_unit: SeedOrganizationalUnit, parent_unit: SeedOrganizationalUnit
) -> None:
    units = list(extract_organigram_units())
    assert units == [child_unit, parent_unit]


def test_get_extracted_unit_by_synonyms(
    extracted_child_unit: ExtractedOrganizationalUnit,
    extracted_parent_unit: ExtractedOrganizationalUnit,
) -> None:
    mapping = get_extracted_unit_by_synonyms(
        [extracted_child_unit, extracted_parent_unit]
    )

    assert (
        mapping["Abteilung"][0].stableTargetId == extracted_parent_unit.stableTargetId
    )
    assert mapping["C1"][0].stableTargetId == extracted_child_unit.stableTargetId


def test_get_unit_merged_ids_by_synonyms(
    extracted_child_unit: ExtractedOrganizationalUnit,
    extracted_parent_unit: ExtractedOrganizationalUnit,
) -> None:
    mapping = get_unit_merged_ids_by_synonyms(
        [extracted_child_unit, extracted_parent_unit]
    )
    child_id = extracted_child_unit.stableTargetId
    parent_id = extracted_parent_unit.stableTargetId
    assert mapping == {
        "Abteilung": [parent_id],
        "C1": [child_id],
        "C1 Sub-Unit": [child_id],
        "C1 Unterabteilung": [child_id],
        "C1: Sub Unit": [child_id],
        "CHLD": [child_id],
        "CHLD Unterabteilung": [child_id],
        "child-unit": [child_id],
        "Department": [parent_id],
        "PARENT Dept.": [parent_id],
        "PRNT": [parent_id],
        "PRNT Abteilung": [parent_id],
        "parent-unit": [parent_id],
    }


def test_get_extracted_unit_by_synonyms_multiple_units_same_label(
    extracted_child_unit: ExtractedOrganizationalUnit,
    extracted_parent_unit: ExtractedOrganizationalUnit,
) -> None:
    shared_name = Text(value="SHARED Dept.")
    extracted_child_unit = extracted_child_unit.model_copy_validated(
        {"name": [*extracted_child_unit.name, shared_name]}
    )
    extracted_parent_unit = extracted_parent_unit.model_copy_validated(
        {"name": [*extracted_parent_unit.name, shared_name]}
    )

    mapping = get_extracted_unit_by_synonyms(
        [extracted_child_unit, extracted_parent_unit]
    )

    assert "SHARED Dept." in mapping
    assert len(mapping["SHARED Dept."]) == 2
    assert extracted_child_unit in mapping["SHARED Dept."]
    assert extracted_parent_unit in mapping["SHARED Dept."]


def test_get_unit_merged_ids_by_synonyms_multiple_units_same_label(
    extracted_child_unit: ExtractedOrganizationalUnit,
    extracted_parent_unit: ExtractedOrganizationalUnit,
) -> None:
    shared_name = Text(value="SHARED Dept.")
    extracted_child_unit = extracted_child_unit.model_copy_validated(
        {"name": [*extracted_child_unit.name, shared_name]}
    )
    extracted_parent_unit = extracted_parent_unit.model_copy_validated(
        {"name": [*extracted_parent_unit.name, shared_name]}
    )

    mapping = get_unit_merged_ids_by_synonyms(
        [extracted_child_unit, extracted_parent_unit]
    )

    assert "SHARED Dept." in mapping
    assert len(mapping["SHARED Dept."]) == 2
    assert extracted_child_unit.stableTargetId in mapping["SHARED Dept."]
    assert extracted_parent_unit.stableTargetId in mapping["SHARED Dept."]


def test_get_unit_merged_ids_by_emails(
    extracted_child_unit: ExtractedOrganizationalUnit,
    extracted_parent_unit: ExtractedOrganizationalUnit,
) -> None:
    mapping = get_unit_merged_ids_by_emails(
        [extracted_child_unit, extracted_parent_unit]
    )
    assert mapping == {
        "parent@example.com": [extracted_parent_unit.stableTargetId],
        "pu@example.com": [extracted_parent_unit.stableTargetId],
        # child unit has no emails
    }


def test_get_unit_merged_ids_by_emails_multiple_units_same_email(
    extracted_child_unit: ExtractedOrganizationalUnit,
    extracted_parent_unit: ExtractedOrganizationalUnit,
) -> None:
    """Test that multiple units with the same email are all included in the list."""
    extracted_child_unit = extracted_child_unit.model_copy_validated(
        update={"email": ["shared@example.com"]}
    )
    extracted_parent_unit = extracted_parent_unit.model_copy_validated(
        update={"email": ["shared@example.com", "parent@example.com"]}
    )

    mapping = get_unit_merged_ids_by_emails(
        [extracted_child_unit, extracted_parent_unit]
    )

    assert "shared@example.com" in mapping
    assert len(mapping["shared@example.com"]) == 2
    assert extracted_child_unit.stableTargetId in mapping["shared@example.com"]
    assert extracted_parent_unit.stableTargetId in mapping["shared@example.com"]

    assert mapping["parent@example.com"] == [extracted_parent_unit.stableTargetId]
