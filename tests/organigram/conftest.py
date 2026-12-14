import pytest

from mex.common.models import (
    ExtractedOrganizationalUnit,
)
from mex.common.organigram.transform import (
    transform_organigram_units_to_organizational_units,
)
from mex.common.seed.models import SeedOrganizationalUnit
from mex.common.types import (
    Link,
    LinkLanguage,
    MergedOrganizationIdentifier,
    MergedPrimarySourceIdentifier,
    Text,
)


@pytest.fixture
def parent_unit() -> SeedOrganizationalUnit:
    """Return a parent unit corresponding to the test_data."""
    return SeedOrganizationalUnit(
        shortName=[Text(value="PRNT")],
        alternativeName=[Text(value="PRNT Abteilung"), Text(value="PARENT Dept.")],
        identifier="parent-unit",
        name=[
            Text(value="Abteilung", language="de"),
            Text(value="Department", language="en"),
        ],
        email=["pu@example.com", "PARENT@example.com"],
        website=[
            Link(
                language=LinkLanguage.EN,
                title="Example | Parent Department",
                url="https://www.example.com/departments/parent.html",
            )
        ],
    )


@pytest.fixture
def extracted_parent_unit(
    parent_unit: SeedOrganizationalUnit,
    extracted_primary_source_ids: dict[str, MergedPrimarySourceIdentifier],
    rki_organization_id: MergedOrganizationIdentifier,
) -> ExtractedOrganizationalUnit:
    """Return the parent unit transformed to an ExtractedOrganizationalUnit."""
    return transform_organigram_units_to_organizational_units(
        [parent_unit], extracted_primary_source_ids["organigram"], rki_organization_id
    )[0]


@pytest.fixture
def child_unit() -> SeedOrganizationalUnit:
    """Return a child unit corresponding to the test_data."""
    return SeedOrganizationalUnit(
        shortName=[Text(value="C1")],
        alternativeName=[
            Text(value="CHLD"),
            Text(value="C1 Sub-Unit"),
            Text(value="C1 Unterabteilung"),
        ],
        identifier="child-unit",
        name=[
            Text(value="CHLD Unterabteilung", language="de"),
            Text(value="C1: Sub Unit", language="en"),
        ],
        parentUnit="parent-unit",
    )


@pytest.fixture
def extracted_child_unit(
    child_unit: SeedOrganizationalUnit,
    parent_unit: SeedOrganizationalUnit,
    extracted_primary_source_ids: dict[str, MergedPrimarySourceIdentifier],
    rki_organization_id: MergedOrganizationIdentifier,
) -> ExtractedOrganizationalUnit:
    """Return the child unit transformed to an ExtractedOrganizationalUnit."""
    units = transform_organigram_units_to_organizational_units(
        [child_unit, parent_unit],
        extracted_primary_source_ids["organigram"],
        rki_organization_id,
    )
    return next(
        unit for unit in units if unit.identifierInPrimarySource == "child-unit"
    )


@pytest.fixture
def rki_organization_id() -> MergedOrganizationIdentifier:
    """Return a mock RKI organization id for testing."""
    return MergedOrganizationIdentifier.generate(seed=12345)
