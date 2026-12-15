import os
from collections.abc import Callable
from typing import Any
from unittest.mock import MagicMock
from uuid import UUID

import pytest

from mex.common.backend_api.connector import BackendApiConnector
from mex.common.ldap.connector import LDAPConnector
from mex.common.ldap.models import LDAPActor, LDAPFunctionalAccount, LDAPPerson
from mex.common.ldap.transform import (
    transform_ldap_functional_account_to_extracted_contact_point,
    transform_ldap_person_to_extracted_person,
)
from mex.common.models import (
    ExtractedContactPoint,
    ExtractedOrganization,
    ExtractedOrganizationalUnit,
    ExtractedPerson,
    PaginatedItemsContainer,
)
from mex.common.settings import BaseSettings
from mex.common.types import MergedPrimarySourceIdentifier


@pytest.fixture
def ldap_roland_resolved() -> LDAPPerson:
    """Return an LDAPPerson for Roland Resolved."""
    return LDAPPerson(
        sAMAccountName="ResolvedR",
        employeeID="00000000-0000-4000-8000-000000000001",
        sn="Resolved",
        givenName=["Roland"],
        displayName="Resolved, Roland",
        objectGUID=UUID(int=1, version=4),
        department="parent-unit",
        departmentNumber="fg99",
        mail=["resolvedr@rki.de"],
    )


@pytest.fixture
def roland_resolved(
    ldap_roland_resolved: LDAPPerson,
    mocked_units_by_identifier_in_primary_source: dict[
        str, ExtractedOrganizationalUnit
    ],
    extracted_organization_rki: ExtractedOrganization,
    extracted_primary_source_ids: dict[str, MergedPrimarySourceIdentifier],
) -> ExtractedPerson:
    """Return an ExtractedPerson for Roland Resolved."""
    return transform_ldap_person_to_extracted_person(
        ldap_roland_resolved,
        extracted_primary_source_ids["ldap"],
        mocked_units_by_identifier_in_primary_source,
        extracted_organization_rki.stableTargetId,
    )


@pytest.fixture
def ldap_juturna_felicitas() -> LDAPPerson:
    """Return an LDAPPerson for Juturna Felicitás."""
    return LDAPPerson(
        sAMAccountName="FelicitasJ",
        employeeID="00000000-0000-4000-8000-000000000002",
        sn="Felicitás",
        givenName=["Juturna"],
        displayName="Felicitás, Juturna",
        objectGUID=UUID(int=2, version=4),
        department="fg99",
        mail=["felicitasj@rki.de"],
    )


@pytest.fixture
def juturna_felicitas(
    ldap_juturna_felicitas: LDAPPerson,
    mocked_units_by_identifier_in_primary_source: dict[
        str, ExtractedOrganizationalUnit
    ],
    extracted_organization_rki: ExtractedOrganization,
    extracted_primary_source_ids: dict[str, MergedPrimarySourceIdentifier],
) -> ExtractedPerson:
    """Return an ExtractedPerson for Juturna Felicitás."""
    return transform_ldap_person_to_extracted_person(
        ldap_juturna_felicitas,
        extracted_primary_source_ids["ldap"],
        mocked_units_by_identifier_in_primary_source,
        extracted_organization_rki.stableTargetId,
    )


@pytest.fixture
def ldap_frieda_fictitious() -> LDAPPerson:
    """Return an LDAPPerson for Frieda Fictitious."""
    return LDAPPerson(
        sAMAccountName="FictitiousF",
        employeeID="00000000-0000-4000-8000-000000000003",
        sn="Fictitious",
        givenName=["Frieda"],
        displayName="Fictitious, Frieda, Dr.",
        objectGUID=UUID(int=3, version=4),
        department="fg99",
        mail=["fictitiousf@rki.de"],
    )


@pytest.fixture
def frieda_fictitious(
    ldap_frieda_fictitious: LDAPPerson,
    mocked_units_by_identifier_in_primary_source: dict[
        str, ExtractedOrganizationalUnit
    ],
    extracted_organization_rki: ExtractedOrganization,
    extracted_primary_source_ids: dict[str, MergedPrimarySourceIdentifier],
) -> ExtractedPerson:
    """Return an LDAPPerson for Frieda Fictitious."""
    return transform_ldap_person_to_extracted_person(
        ldap_frieda_fictitious,
        extracted_primary_source_ids["ldap"],
        mocked_units_by_identifier_in_primary_source,
        extracted_organization_rki.stableTargetId,
    )


@pytest.fixture
def ldap_contact_point() -> LDAPFunctionalAccount:
    """Return an LDAPFunctionalAccount for a dummy contact point."""
    return LDAPFunctionalAccount(
        sAMAccountName="contactc",
        objectGUID=UUID(int=4, version=4),
        mail=["contactc@rki.de"],
        ou=["Funktion"],
    )


@pytest.fixture
def ldap_maxi_mueller() -> LDAPPerson:
    """Return an LDAPPerson for Maxi Mueller."""
    return LDAPPerson(
        sAMAccountName="MuellerM",
        employeeID="00000000-0000-4000-8000-0000000001b0",
        sn="Mueller",
        givenName=["Maxi"],
        displayName="Maxi Mueller",
        objectGUID=UUID(int=432, version=4),
        department="fg99",
        departmentNumber="Abteilung_21",
        mail=["muellerm@rki.de"],
    )


@pytest.fixture
def ldap_eidur_example() -> LDAPPerson:
    """Return an LDAPPerson for Eiður Example."""
    return LDAPPerson(
        sAMAccountName="ExampleE",
        employeeID="00000000-0000-4000-8000-000000000315",
        sn="Example",
        givenName=["Eiður"],
        displayName="Eiður Example",
        objectGUID=UUID(int=789, version=4),
        department="fg99",
        departmentNumber="Fachgebiet_99",
        mail=["examplee@rki.de"],
    )


@pytest.fixture
def ldap_other_functional_accounts() -> list[LDAPFunctionalAccount]:
    """Return the remaining functional accounts of the mock server's default seed."""
    return [
        LDAPFunctionalAccount(
            sAMAccountName=name,
            objectGUID=UUID(int=number, version=4),
            mail=[mail],
            ou=["Funktion"],
        )
        for name, number, mail in [
            ("opendata", 5, "opendata@rki.de"),
            ("help", 123, "help@account.test"),
            ("info", 543, "info@mail.provider"),
        ]
    ]


@pytest.fixture
def contact_point(
    ldap_contact_point: LDAPFunctionalAccount,
    extracted_primary_source_ids: dict[str, MergedPrimarySourceIdentifier],
) -> ExtractedContactPoint:
    """Return an ExtractedContactPoint for a dummy contact point."""
    return transform_ldap_functional_account_to_extracted_contact_point(
        ldap_contact_point,
        extracted_primary_source_ids["ldap"],
    )


# mapping from `get_persons` search kwargs to the LDAP attributes they filter on
_SEARCH_ATTR_BY_KWARG = {
    "display_name": "displayName",
    "employee_id": "employeeID",
    "given_name": "givenName",
    "mail": "mail",
    "object_guid": "objectGUID",
    "sam_account_name": "sAMAccountName",
    "surname": "sn",
}


def _attribute_values(actor: LDAPActor, attribute: str) -> list[str]:
    """Return an actor's attribute values as a list of strings."""
    value = getattr(actor, attribute, None)
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item) for item in value]
    return [str(value)]


def _actor_matches(actor: LDAPActor, **kwargs: str) -> bool:
    """Check whether an actor matches all non-wildcard search filters."""
    for kwarg, value in kwargs.items():
        if value == "*":
            continue
        attribute = _SEARCH_ATTR_BY_KWARG[kwarg]
        values = [v.lower() for v in _attribute_values(actor, attribute)]
        if value.lower() not in values:
            return False
    return True


def ldap_mock_searcher(actors: list[LDAPActor]) -> Callable[..., Any]:
    """Create a mocked attribute search that faithfully filters the given actors."""

    def mock_search(
        _self: LDAPConnector,
        *,
        limit: int = 10,
        offset: int = 0,
        **kwargs: str,
    ) -> PaginatedItemsContainer[LDAPActor]:
        matched = [actor for actor in actors if _actor_matches(actor, **kwargs)]
        return PaginatedItemsContainer[LDAPActor](
            items=matched[offset : offset + limit], total=len(matched)
        )

    return mock_search


def ldap_mock_query_searcher(actors: list[LDAPActor]) -> Callable[..., Any]:
    """Create a mocked query search over display names and functional account mails."""

    def mock_search(
        _self: LDAPConnector,
        *,
        query: str = "*",
        limit: int = 10,
        offset: int = 0,
    ) -> PaginatedItemsContainer[LDAPActor]:
        def matches(actor: LDAPActor) -> bool:
            if query == "*":
                return True
            if isinstance(actor, LDAPFunctionalAccount):
                fields = _attribute_values(actor, "mail")
            else:
                fields = _attribute_values(actor, "displayName")
            return query.lower() in [field.lower() for field in fields]

        matched = [actor for actor in actors if matches(actor)]
        return PaginatedItemsContainer[LDAPActor](
            items=matched[offset : offset + limit], total=len(matched)
        )

    return mock_search


def backend_actor_mock_searcher(
    pairs: list[tuple[LDAPActor, ExtractedPerson | ExtractedContactPoint]],
) -> Callable[..., Any]:
    """Create a mocked `BackendApiConnector` list method for canned actors.

    Filters the given `(raw LDAPActor, already-transformed Extracted item)` pairs
    by the same attribute-matching rules `ldap_mock_searcher` uses, but returns the
    already-transformed `ExtractedPerson`/`ExtractedContactPoint` instead of the raw
    LDAP actor - mirroring what the real `BackendApiConnector.get_persons`/
    `.get_functional_accounts` return.
    """

    def mock_search(
        _self: BackendApiConnector,
        *,
        limit: int = 10,
        offset: int = 0,
        **kwargs: str,
    ) -> PaginatedItemsContainer[ExtractedPerson | ExtractedContactPoint]:
        matched = [
            extracted for raw, extracted in pairs if _actor_matches(raw, **kwargs)
        ]
        return PaginatedItemsContainer[ExtractedPerson | ExtractedContactPoint](
            items=matched[offset : offset + limit], total=len(matched)
        )

    return mock_search


@pytest.fixture
def mocked_backend_ldap(  # noqa: PLR0913, PLR0917
    monkeypatch: pytest.MonkeyPatch,
    ldap_contact_point: LDAPFunctionalAccount,
    contact_point: ExtractedContactPoint,
    ldap_roland_resolved: LDAPPerson,
    roland_resolved: ExtractedPerson,
    ldap_juturna_felicitas: LDAPPerson,
    juturna_felicitas: ExtractedPerson,
    ldap_frieda_fictitious: LDAPPerson,
    frieda_fictitious: ExtractedPerson,
) -> None:
    """Mock `BackendApiConnector`'s LDAP lookup methods with canned actors.

    Patches `get_persons` and `get_functional_accounts` to filter the same canned
    actors `mocked_ldap` uses, but returns them as already-identified
    `ExtractedPerson`/`ExtractedContactPoint` instances, as the real backend
    endpoints would. `get_person`/`get_functional_account` are deliberately left
    unpatched - they call through to the patched list methods, exercising the real
    uniqueness-check logic. For consumers that resolve persons/functional accounts
    via `mex-backend`'s API instead of a direct LDAP connection.
    """
    monkeypatch.setattr(
        BackendApiConnector,
        "__init__",
        lambda self: setattr(self, "session", MagicMock()),
    )
    monkeypatch.setattr(
        BackendApiConnector,
        "get_functional_accounts",
        backend_actor_mock_searcher([(ldap_contact_point, contact_point)]),
    )
    monkeypatch.setattr(
        BackendApiConnector,
        "get_persons",
        backend_actor_mock_searcher(
            [
                (ldap_roland_resolved, roland_resolved),
                (ldap_juturna_felicitas, juturna_felicitas),
                (ldap_frieda_fictitious, frieda_fictitious),
            ]
        ),
    )


@pytest.fixture(params=["ldap_patched_connector", "ldap_mock_server"])
def mocked_ldap(  # noqa: PLR0913, PLR0917
    request: pytest.FixtureRequest,
    monkeypatch: pytest.MonkeyPatch,
    ldap_contact_point: LDAPFunctionalAccount,
    ldap_roland_resolved: LDAPPerson,
    ldap_juturna_felicitas: LDAPPerson,
    ldap_frieda_fictitious: LDAPPerson,
    ldap_maxi_mueller: LDAPPerson,
    ldap_eidur_example: LDAPPerson,
    ldap_other_functional_accounts: list[LDAPFunctionalAccount],
) -> None:
    """Run each test with patched connector and/or against a mock server.

    The patched connector serves the same actors as the default seed of
    `ghcr.io/robert-koch-institut/mex-testing/slapd`.
    """
    persons: list[LDAPActor] = [
        ldap_roland_resolved,
        ldap_juturna_felicitas,
        ldap_frieda_fictitious,
        ldap_maxi_mueller,
        ldap_eidur_example,
    ]
    accounts: list[LDAPActor] = [ldap_contact_point, *ldap_other_functional_accounts]
    if request.param == "ldap_patched_connector":
        monkeypatch.setattr(
            LDAPConnector,
            "__init__",
            lambda self: setattr(self, "_connection", MagicMock()),
        )
        monkeypatch.setattr(
            LDAPConnector,
            "get_functional_accounts",
            ldap_mock_searcher(accounts),
        )
        monkeypatch.setattr(
            LDAPConnector,
            "get_persons",
            ldap_mock_searcher(persons),
        )
        monkeypatch.setattr(
            LDAPConnector,
            "get_persons_or_functional_accounts",
            ldap_mock_query_searcher([*persons, *accounts]),
        )
    elif request.param == "ldap_mock_server":
        if "MEX_LDAP_SEARCH_BASE" not in os.environ:
            pytest.skip("Ldap mock server not configured")
        else:
            # the mock server uses a self-signed certificate, so disable TLS
            # verification to allow connecting to it during testing
            monkeypatch.setattr(BaseSettings.get(), "verify_session", False)
