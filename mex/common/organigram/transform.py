from collections.abc import Iterable
from graphlib import CycleError, TopologicalSorter

from mex.common.exceptions import MExError
from mex.common.identity import get_provider
from mex.common.logging import logger
from mex.common.models import (
    ExtractedOrganizationalUnit,
)
from mex.common.seed.models import SeedOrganizationalUnit
from mex.common.types import (
    MergedOrganizationalUnitIdentifier,
    MergedOrganizationIdentifier,
    MergedPrimarySourceIdentifier,
)


def transform_organigram_unit_to_extracted_organizational_unit(
    organigram_unit: SeedOrganizationalUnit,
    primary_source_id: MergedPrimarySourceIdentifier,
    rki_organization_id: MergedOrganizationIdentifier,
    parent_unit: MergedOrganizationalUnitIdentifier | None = None,
) -> ExtractedOrganizationalUnit:
    """Transform an organigram unit into an ExtractedOrganizationalUnit.

    Args:
        organigram_unit: Iterable of organigram units coming from the JSON file
        primary_source_id: Primary source identifier for organigram
        rki_organization_id: identifier of RKI organization to which the unit belongs
        parent_unit: stable target id of the parent unit, if any

    Returns:
        ExtractedOrganizationalUnit
    """
    return ExtractedOrganizationalUnit(
        identifierInPrimarySource=organigram_unit.identifier,
        hadPrimarySource=primary_source_id,
        alternativeName=organigram_unit.alternativeName,
        unitOf=[rki_organization_id],
        email=organigram_unit.email,
        name=organigram_unit.name,
        parentUnit=parent_unit,
        shortName=organigram_unit.shortName,
        website=organigram_unit.website,
    )


def _sort_parents_first(
    units_by_id: dict[str, SeedOrganizationalUnit],
) -> list[SeedOrganizationalUnit]:
    """Order units so that every parent unit comes before its children.

    Args:
        units_by_id: Organigram units by their identifier

    Raises:
        MExError: When the parent units form a cycle

    Returns:
        List of organigram units, parents first
    """
    parent_ids_by_id = {
        unit_id: [unit.parentUnit]
        if unit.parentUnit and unit.parentUnit in units_by_id
        else []
        for unit_id, unit in units_by_id.items()
    }
    try:
        sorted_ids = list(TopologicalSorter(parent_ids_by_id).static_order())
    except CycleError as error:
        msg = f"Found a cycle in the organigram parent units: {error.args[1]}"
        raise MExError(msg) from error
    return [units_by_id[unit_id] for unit_id in sorted_ids]


def transform_organigram_units_to_organizational_units(
    organigram_units: Iterable[SeedOrganizationalUnit],
    primary_source_id: MergedPrimarySourceIdentifier,
    rki_organization_id: MergedOrganizationIdentifier,
) -> list[ExtractedOrganizationalUnit]:
    """Transform organigram units into ExtractedOrganizationalUnits.

    The output lists every parent unit before its children, so the units can be
    ingested in order.

    Args:
        organigram_units: Iterable of organigram units coming from the JSON file
        primary_source_id: Primary source for organigram
        rki_organization_id: identifier of RKI organization to which the units belong

    Raises:
        MExError: When the parent units form a cycle

    Returns:
        List of ExtractedOrganizationalUnit, parents first
    """
    organigram_unit_by_id_in_primary_source = {
        unit.identifier: unit for unit in organigram_units
    }
    identity_provider = get_provider()
    extracted_units = [
        transform_organigram_unit_to_extracted_organizational_unit(
            unit,
            primary_source_id,
            rki_organization_id,
            parent_unit=MergedOrganizationalUnitIdentifier(
                identity_provider.assign(
                    primary_source_id, unit.parentUnit
                ).stableTargetId
            )
            if unit.parentUnit in organigram_unit_by_id_in_primary_source
            else None,
        )
        for unit in _sort_parents_first(organigram_unit_by_id_in_primary_source)
    ]
    logger.info("transformed %s organizational units", len(extracted_units))
    return extracted_units
