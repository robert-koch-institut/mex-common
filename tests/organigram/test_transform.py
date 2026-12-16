import pytest

from mex.common.exceptions import MExError
from mex.common.organigram.transform import (
    transform_organigram_units_to_organizational_units,
)
from mex.common.seed.models import SeedOrganizationalUnit
from mex.common.testing import Joker
from mex.common.types import (
    LinkLanguage,
    MergedOrganizationIdentifier,
    MergedPrimarySourceIdentifier,
    Text,
    TextLanguage,
)


def test_transform_organigram_units_to_organizational_units(
    child_unit: SeedOrganizationalUnit,
    parent_unit: SeedOrganizationalUnit,
    extracted_primary_source_ids: dict[str, MergedPrimarySourceIdentifier],
    rki_organization_id: MergedOrganizationIdentifier,
) -> None:
    extracted_units = transform_organigram_units_to_organizational_units(
        [child_unit, parent_unit],
        extracted_primary_source_ids["organigram"],
        rki_organization_id,
    )

    # look up by ids, because order is not guaranteed
    extracted_units_by_id = {u.identifierInPrimarySource: u for u in extracted_units}
    assert len(extracted_units_by_id) == 2
    child_extracted_unit = extracted_units_by_id["child-unit"]
    parent_extracted_unit = extracted_units_by_id["parent-unit"]

    # check parent relation is resolved
    assert parent_extracted_unit.parentUnit is None
    assert child_extracted_unit.parentUnit is not None
    assert child_extracted_unit.parentUnit == parent_extracted_unit.stableTargetId

    # check name languages are set
    assert child_extracted_unit.name == [
        Text(value="CHLD Unterabteilung", language=TextLanguage.DE),
        Text(value="C1: Sub Unit", language=TextLanguage.EN),
    ]

    # check serialized as expected
    assert parent_extracted_unit.model_dump(exclude_none=True) == {
        "identifier": Joker(),
        "hadPrimarySource": extracted_primary_source_ids["organigram"],
        "identifierInPrimarySource": "parent-unit",
        "stableTargetId": Joker(),
        "alternativeName": [
            {"value": "PRNT Abteilung", "language": TextLanguage.DE},
            {"value": "PARENT Dept."},
        ],
        "email": ["pu@example.com", "PARENT@example.com"],
        "name": [
            {"value": "Abteilung", "language": TextLanguage.DE},
            {"value": "Department", "language": TextLanguage.EN},
        ],
        "shortName": [{"value": "PRNT"}],
        "unitOf": ["bFQoRhcVH5DK7x"],
        "website": [
            {
                "language": LinkLanguage.EN,
                "title": "Example | Parent Department",
                "url": "https://www.example.com/departments/parent.html",
            }
        ],
        "entityType": "ExtractedOrganizationalUnit",
    }


def test_transform_organigram_units_to_organizational_units_parents_first(
    child_unit: SeedOrganizationalUnit,
    parent_unit: SeedOrganizationalUnit,
    extracted_primary_source_ids: dict[str, MergedPrimarySourceIdentifier],
    rki_organization_id: MergedOrganizationIdentifier,
) -> None:
    grandchild_unit = SeedOrganizationalUnit(
        identifier="grandchild-unit",
        name=[Text(value="Grandchild Unit", language=TextLanguage.EN)],
        parentUnit="child-unit",
    )
    extracted_units = transform_organigram_units_to_organizational_units(
        [grandchild_unit, child_unit, parent_unit],
        extracted_primary_source_ids["organigram"],
        rki_organization_id,
    )

    assert [u.identifierInPrimarySource for u in extracted_units] == [
        "parent-unit",
        "child-unit",
        "grandchild-unit",
    ]


def test_transform_organigram_units_to_organizational_units_cycle(
    extracted_primary_source_ids: dict[str, MergedPrimarySourceIdentifier],
    rki_organization_id: MergedOrganizationIdentifier,
) -> None:
    units = [
        SeedOrganizationalUnit(
            identifier=identifier,
            name=[Text(value=identifier, language=TextLanguage.EN)],
            parentUnit=parent,
        )
        for identifier, parent in [("unit-a", "unit-b"), ("unit-b", "unit-a")]
    ]
    with pytest.raises(MExError, match="cycle"):
        transform_organigram_units_to_organizational_units(
            units,
            extracted_primary_source_ids["organigram"],
            rki_organization_id,
        )
