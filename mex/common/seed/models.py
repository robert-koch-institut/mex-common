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

# Seed models describe hand-maintained raw-data JSON files. They mirror the fields of
# their respective extracted models, with these differences:
# - `identifier` holds the `identifierInPrimarySource` of the item
# - reference fields hold `identifierInPrimarySource` strings, not merged identifiers
# - provenance fields (`hadPrimarySource`, `stableTargetId`) and `entityType`,
#   `stemType` and `supersededBy` are left out


class SeedContactPoint(BaseModel):
    """Contact points in the format of the raw-data JSON file."""

    identifier: str
    email: Annotated[Sequence[ContactPointEmailStr], Field(min_length=1)]


class SeedOrganizationalUnit(BaseModel):
    """Organizational units in the format of the organigram JSON file."""

    identifier: str
    alternativeName: Sequence[Text] = []
    email: Sequence[OrganizationalUnitEmailStr] = []
    name: Annotated[Sequence[Text], Field(min_length=1)]
    parentUnit: str | None = None
    shortName: Sequence[Text] = []
    unitOf: Sequence[str] = []
    website: Sequence[Link] = []


class SeedPerson(BaseModel):
    """Persons in the format of the raw-data JSON file."""

    identifier: str
    affiliation: Sequence[str] = []
    email: Sequence[PersonEmailStr] = []
    familyName: Sequence[FamilyNameStr] = []
    fullName: Annotated[Sequence[FullNameStr], Field(min_length=1)]
    givenName: Sequence[GivenNameStr] = []
    isniId: Sequence[IsniIdStr] = []
    memberOf: Sequence[str] = []
    orcidId: Sequence[OrcidIdStr] = []


class SeedPrimarySource(BaseModel):
    """Primary sources in the format of the raw-data JSON file."""

    identifier: str
    alternativeTitle: Sequence[Text] = []
    contact: Sequence[str] = []
    contributor: Sequence[str] = []
    description: Sequence[Text] = []
    documentation: Sequence[Link] = []
    locatedAt: Sequence[Link] = []
    title: Annotated[Sequence[Text], Field(min_length=1)]
    unitInCharge: Sequence[str] = []
    version: VersionStr | None = None
