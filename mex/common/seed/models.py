"""Seed models describing hand-maintained raw-data JSON files.

Each seed model mirrors the fields of its respective base model, e.g. `SeedPerson`
mirrors `BasePerson`, with these differences:

- an additional `identifier` field holds the `identifierInPrimarySource` of the item
- reference fields hold `identifierInPrimarySource` values, not merged identifiers
- both are typed as `SeedIdentifier`
- there is no `stemType` class variable
"""

from collections.abc import Sequence
from typing import Annotated

from pydantic import Field

from mex.common.models import BaseModel
from mex.common.models.contact_point import EmailStr as ContactPointEmailStr
from mex.common.models.organizational_unit import (
    EmailStr as OrganizationalUnitEmailStr,
)
from mex.common.models.person import EmailStr as PersonEmailStr
from mex.common.models.person import (
    FamilyNameStr,
    FullNameStr,
    GivenNameStr,
    IsniIdStr,
    OrcidIdStr,
)
from mex.common.models.primary_source import VersionStr
from mex.common.types import Link, Text

SeedIdentifier = Annotated[
    str,
    Field(
        min_length=1,
        max_length=1000,
        pattern=r"^[^\n\r]+$",
    ),
]


class SeedContactPoint(BaseModel):
    """Contact points in the format of the raw-data JSON file."""

    identifier: SeedIdentifier
    email: Annotated[Sequence[ContactPointEmailStr], Field(min_length=1)]


class SeedOrganizationalUnit(BaseModel):
    """Organizational units in the format of the organigram JSON file."""

    identifier: SeedIdentifier
    alternativeName: Sequence[Text] = []
    email: Sequence[OrganizationalUnitEmailStr] = []
    name: Annotated[Sequence[Text], Field(min_length=1)]
    parentUnit: SeedIdentifier | None = None
    shortName: Sequence[Text] = []
    unitOf: Sequence[SeedIdentifier] = []
    website: Sequence[Link] = []


class SeedPerson(BaseModel):
    """Persons in the format of the raw-data JSON file."""

    identifier: SeedIdentifier
    affiliation: Sequence[SeedIdentifier] = []
    email: Sequence[PersonEmailStr] = []
    familyName: Sequence[FamilyNameStr] = []
    fullName: Annotated[Sequence[FullNameStr], Field(min_length=1)]
    givenName: Sequence[GivenNameStr] = []
    isniId: Sequence[IsniIdStr] = []
    memberOf: Sequence[SeedIdentifier] = []
    orcidId: Sequence[OrcidIdStr] = []


class SeedPrimarySource(BaseModel):
    """Primary sources in the format of the raw-data JSON file."""

    identifier: SeedIdentifier
    alternativeTitle: Sequence[Text] = []
    contact: Sequence[SeedIdentifier] = []
    contributor: Sequence[SeedIdentifier] = []
    description: Sequence[Text] = []
    documentation: Sequence[Link] = []
    locatedAt: Sequence[Link] = []
    title: Annotated[Sequence[Text], Field(min_length=1)]
    unitInCharge: Sequence[SeedIdentifier] = []
    version: VersionStr | None = None
