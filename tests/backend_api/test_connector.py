import json
from unittest.mock import MagicMock, call

import pytest

from mex.common.backend_api.connector import (
    BackendApiConnector,
    LDAPBackendApiConnector,
    ReferenceFilter,
)
from mex.common.exceptions import EmptySearchResultError, FoundMoreThanOneError
from mex.common.models import (
    AnyExtractedModel,
    AnyPreviewModel,
    ExtractedContactPoint,
    ExtractedPerson,
    ItemsContainer,
    MergedPerson,
    PaginatedItemsContainer,
    PersonRuleSetResponse,
    PreviewPerson,
)
from mex.common.testing import Joker
from mex.common.types import MergedPersonIdentifier
from mex.common.types.identifier import MergedOrganizationIdentifier


@pytest.mark.usefixtures("mocked_backend")
def test_set_authentication_mocked() -> None:
    connector = BackendApiConnector.get()
    assert connector.session.headers["X-API-Key"] == "dummy_write_key"


def test_ingest_mocked(
    mocked_backend: MagicMock, extracted_person: ExtractedPerson
) -> None:
    mocked_return = {"items": [extracted_person]}
    mocked_backend.return_value.json.return_value = mocked_return

    connector = BackendApiConnector.get()
    connector.ingest([extracted_person])

    assert mocked_backend.call_args == call(
        "POST",
        "http://localhost:8080/v0/ingest",
        None,
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        data=Joker(),
        timeout=10,
    )
    assert (
        json.loads(mocked_backend.call_args.kwargs["data"])
        == ItemsContainer[AnyExtractedModel](items=[extracted_person]).model_dump()
    )


def test_fetch_extracted_items_mocked(
    mocked_backend: MagicMock, extracted_person: ExtractedPerson
) -> None:
    mocked_return = {"items": [extracted_person.model_dump()], "total": 3}
    mocked_backend.return_value.json.return_value = mocked_return

    connector = BackendApiConnector.get()
    response = connector.fetch_extracted_items(
        query_string="Tintzmann",
        entity_type=["ExtractedPerson", "ExtractedContactPoint"],
        skip=0,
        limit=1,
    )

    assert response.items == [extracted_person]
    assert response.total == 3

    assert mocked_backend.call_args == call(
        "GET",
        "http://localhost:8080/v0/extracted-item",
        {
            "q": "Tintzmann",
            "entityType": ["ExtractedPerson", "ExtractedContactPoint"],
            "skip": "0",
            "limit": "1",
        },
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
    )


def test_fetch_extracted_items_with_reference_filters_mocked(
    mocked_backend: MagicMock, extracted_person: ExtractedPerson
) -> None:
    mocked_return = {"items": [extracted_person.model_dump()], "total": 3}
    mocked_backend.return_value.json.return_value = mocked_return

    affiliation = str(MergedOrganizationIdentifier.generate(seed=300))

    connector = BackendApiConnector.get()
    response = connector.fetch_extracted_items(
        query_string="Tintzmann",
        entity_type=["ExtractedPerson", "ExtractedContactPoint"],
        reference_filters=[
            ReferenceFilter(field="affiliation", identifiers=[affiliation])
        ],
        limit=1,
    )

    assert response.items == [extracted_person]
    assert response.total == 3

    assert mocked_backend.call_args == call(
        "POST",
        "http://localhost:8080/v0/extracted-item/_search",
        None,
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
        data=json.dumps(
            {
                "q": "Tintzmann",
                "entityType": ["ExtractedPerson", "ExtractedContactPoint"],
                "referenceFilters": [
                    {"field": "affiliation", "identifiers": [affiliation]}
                ],
                "skip": 0,
                "limit": 1,
            }
        ),
    )


def test_fetch_all_extracted_items_mocked(
    mocked_backend: MagicMock, extracted_person: ExtractedPerson
) -> None:
    extracted_person_json = extracted_person.model_dump()
    mocked_backend.return_value.json.side_effect = [
        {"status": "ok"},  # status check
        {"items": [], "total": 103},  # call to gauge the total
        {"items": [extracted_person_json] * 100, "total": 103},  # first page 0-99
        {"items": [extracted_person_json] * 3, "total": 103},  # second page 100-103
    ]

    connector = BackendApiConnector.get()
    items = list(connector.fetch_all_extracted_items(query_string="Tintzmann"))

    # expect 4 calls: status check, get the total, and get two pages 0-99/100-103
    assert len(mocked_backend.call_args_list) == 4

    # expect all 103 persons to be there
    assert items == [extracted_person] * 103

    # expect the last call to be made with the correct parameters
    assert mocked_backend.call_args == call(
        "GET",
        "http://localhost:8080/v0/extracted-item",
        {
            "q": "Tintzmann",
            "entityType": None,
            "skip": "100",
            "limit": "100",
        },
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
    )


def test_get_extracted_item_mocked(
    mocked_backend: MagicMock, extracted_person: ExtractedPerson
) -> None:
    mocked_return = extracted_person.model_dump()
    mocked_backend.return_value.json.return_value = mocked_return

    connector = BackendApiConnector.get()
    response = connector.get_extracted_item("e3VhxMhEKyjqN5flzLpiEB")

    assert response == extracted_person

    assert mocked_backend.call_args == call(
        "GET",
        "http://localhost:8080/v0/extracted-item/e3VhxMhEKyjqN5flzLpiEB",
        None,
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
    )


def test_fetch_merged_items_mocked(
    mocked_backend: MagicMock, merged_person: MergedPerson
) -> None:
    mocked_return = {"items": [merged_person.model_dump()], "total": 3}
    mocked_backend.return_value.json.return_value = mocked_return

    connector = BackendApiConnector.get()
    response = connector.fetch_merged_items(
        query_string="Tintzmann",
        entity_type=["MergedPerson", "MergedContactPoint"],
        limit=1,
    )

    assert response.items == [merged_person]
    assert response.total == 3

    assert mocked_backend.call_args == call(
        "GET",
        "http://localhost:8080/v0/merged-item",
        {
            "q": "Tintzmann",
            "identifier": None,
            "entityType": ["MergedPerson", "MergedContactPoint"],
            "skip": "0",
            "limit": "1",
        },
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
    )


def test_fetch_merged_items_with_reference_filters_mocked(
    mocked_backend: MagicMock, merged_person: MergedPerson
) -> None:
    mocked_return = {"items": [merged_person.model_dump()], "total": 3}
    mocked_backend.return_value.json.return_value = mocked_return

    affiliation = str(MergedOrganizationIdentifier.generate(seed=300))

    connector = BackendApiConnector.get()
    response = connector.fetch_merged_items(
        query_string="Tintzmann",
        entity_type=["MergedPerson", "MergedContactPoint"],
        reference_filters=[
            ReferenceFilter(field="affiliation", identifiers=[affiliation])
        ],
        limit=1,
    )

    assert response.items == [merged_person]
    assert response.total == 3

    assert mocked_backend.call_args == call(
        "POST",
        "http://localhost:8080/v0/merged-item/_search",
        None,
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
        data=json.dumps(
            {
                "q": "Tintzmann",
                "identifier": None,
                "entityType": ["MergedPerson", "MergedContactPoint"],
                "referenceFilters": [
                    {"field": "affiliation", "identifiers": [affiliation]}
                ],
                "skip": 0,
                "limit": 1,
            }
        ),
    )


def test_fetch_all_merged_items_mocked(
    mocked_backend: MagicMock, merged_person: MergedPerson
) -> None:
    merged_person_json = merged_person.model_dump()
    mocked_backend.return_value.json.side_effect = [
        {"status": "ok"},  # status check
        {"items": [], "total": 103},  # call to gauge the total
        {"items": [merged_person_json] * 100, "total": 103},  # first page 0-99
        {"items": [merged_person_json] * 3, "total": 103},  # second page 100-103
    ]

    connector = BackendApiConnector.get()
    items = list(connector.fetch_all_merged_items(query_string="Tintzmann"))

    # expect 4 calls: status check, get the total, and get two pages 0-99/100-103
    assert len(mocked_backend.call_args_list) == 4

    # expect all 103 persons to be there
    assert items == [merged_person] * 103

    # expect the last call to be made with the correct parameters
    assert mocked_backend.call_args == call(
        "GET",
        "http://localhost:8080/v0/merged-item",
        {
            "q": "Tintzmann",
            "identifier": None,
            "entityType": None,
            "skip": "100",
            "limit": "100",
        },
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
    )


def test_get_merged_item_mocked(
    mocked_backend: MagicMock, merged_person: MergedPerson
) -> None:
    mocked_return = merged_person.model_dump()
    mocked_backend.return_value.json.return_value = mocked_return

    connector = BackendApiConnector.get()
    response = connector.get_merged_item("NGwfzG8ROsrvIiQIVDVy")

    assert response == merged_person

    assert mocked_backend.call_args == call(
        "GET",
        "http://localhost:8080/v0/merged-item/NGwfzG8ROsrvIiQIVDVy",
        None,
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
    )


def test_fetch_preview_items_mocked(
    mocked_backend: MagicMock,
    preview_person: PreviewPerson,
) -> None:
    preview_response = PaginatedItemsContainer[AnyPreviewModel](
        items=[preview_person], total=92
    )
    mocked_return = preview_response.model_dump()
    mocked_backend.return_value.json.return_value = mocked_return

    connector = BackendApiConnector.get()
    response = connector.fetch_preview_items(query_string="foobar", limit=1)

    assert response == preview_response

    assert mocked_backend.call_args == call(
        "GET",
        "http://localhost:8080/v0/preview-item",
        {
            "q": "foobar",
            "identifier": None,
            "entityType": None,
            "skip": "0",
            "limit": "1",
        },
        timeout=10,
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
    )


def test_get_preview_item_mocked(
    mocked_backend: MagicMock, preview_person: PreviewPerson
) -> None:
    mocked_return = preview_person.model_dump()
    mocked_backend.return_value.json.return_value = mocked_return

    connector = BackendApiConnector.get()
    response = connector.get_preview_item("NGwfzG8ROsrvIiQIVDVy")

    assert response == preview_person

    assert mocked_backend.call_args == call(
        "GET",
        "http://localhost:8080/v0/preview-item/NGwfzG8ROsrvIiQIVDVy",
        None,
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
    )


def test_fetch_preview_items_with_reference_filters_mocked(
    mocked_backend: MagicMock, preview_person: PreviewPerson
) -> None:
    mocked_return = {"items": [preview_person.model_dump()], "total": 3}
    mocked_backend.return_value.json.return_value = mocked_return

    affiliation = str(MergedOrganizationIdentifier.generate(seed=300))

    connector = BackendApiConnector.get()
    response = connector.fetch_preview_items(
        query_string="Tintzmann",
        entity_type=["PreviewPerson", "PreviewContactPoint"],
        reference_filters=[
            ReferenceFilter(field="affiliation", identifiers=[affiliation])
        ],
        limit=1,
    )

    assert response.items == [preview_person]
    assert response.total == 3

    assert mocked_backend.call_args == call(
        "POST",
        "http://localhost:8080/v0/preview-item/_search",
        None,
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
        data=json.dumps(
            {
                "q": "Tintzmann",
                "identifier": None,
                "entityType": ["PreviewPerson", "PreviewContactPoint"],
                "referenceFilters": [
                    {"field": "affiliation", "identifiers": [affiliation]}
                ],
                "skip": 0,
                "limit": 1,
            }
        ),
    )


def test_fetch_publishable_merged_items_mocked(
    mocked_backend: MagicMock, merged_person: MergedPerson
) -> None:
    mocked_return = {"items": [merged_person.model_dump()], "total": 3}
    mocked_backend.return_value.json.return_value = mocked_return

    connector = BackendApiConnector.get()
    response = connector.fetch_publishable_merged_items(
        publishing_target="invenio",
        query_string="Tintzmann",
        entity_type=["MergedPerson", "MergedContactPoint"],
        limit=1,
    )

    assert response.items == [merged_person]
    assert response.total == 3

    assert mocked_backend.call_args == call(
        "GET",
        "http://localhost:8080/v0/publishable-merged-item",
        {
            "publishingTarget": "invenio",
            "q": "Tintzmann",
            "identifier": None,
            "entityType": ["MergedPerson", "MergedContactPoint"],
            "skip": "0",
            "limit": "1",
        },
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
    )


def test_fetch_publishable_merged_items_with_reference_filters_mocked(
    mocked_backend: MagicMock, merged_person: MergedPerson
) -> None:
    mocked_return = {"items": [merged_person.model_dump()], "total": 3}
    mocked_backend.return_value.json.return_value = mocked_return

    affiliation = str(MergedOrganizationIdentifier.generate(seed=300))

    connector = BackendApiConnector.get()
    response = connector.fetch_publishable_merged_items(
        publishing_target="invenio",
        query_string="Tintzmann",
        entity_type=["MergedPerson", "MergedContactPoint"],
        reference_filters=[
            ReferenceFilter(field="affiliation", identifiers=[affiliation])
        ],
        limit=1,
    )

    assert response.items == [merged_person]
    assert response.total == 3

    assert mocked_backend.call_args == call(
        "POST",
        "http://localhost:8080/v0/publishable-merged-item/_search",
        None,
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
        data=json.dumps(
            {
                "publishingTarget": "invenio",
                "q": "Tintzmann",
                "identifier": None,
                "entityType": ["MergedPerson", "MergedContactPoint"],
                "referenceFilters": [
                    {"field": "affiliation", "identifiers": [affiliation]}
                ],
                "skip": 0,
                "limit": 1,
            }
        ),
    )


def test_fetch_all_publishable_merged_items_mocked(
    mocked_backend: MagicMock, merged_person: MergedPerson
) -> None:
    merged_person_json = merged_person.model_dump()
    mocked_backend.return_value.json.side_effect = [
        {"status": "ok"},  # status check
        {"items": [], "total": 103},  # call to gauge the total
        {"items": [merged_person_json] * 100, "total": 103},  # first page 0-99
        {"items": [merged_person_json] * 3, "total": 103},  # second page 100-103
    ]

    connector = BackendApiConnector.get()
    items = list(
        connector.fetch_all_publishable_merged_items(
            publishing_target="invenio", query_string="Tintzmann"
        ),
    )

    # expect 4 calls: status check, get the total, and get two pages 0-99/100-103
    assert len(mocked_backend.call_args_list) == 4

    # expect all 103 persons to be there
    assert items == [merged_person] * 103

    # expect the last call to be made with the correct parameters
    assert mocked_backend.call_args == call(
        "GET",
        "http://localhost:8080/v0/publishable-merged-item",
        {
            "publishingTarget": "invenio",
            "q": "Tintzmann",
            "identifier": None,
            "entityType": None,
            "skip": "100",
            "limit": "100",
        },
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
    )


def test_get_rule_set_mocked(
    mocked_backend: MagicMock, rule_set_response: PersonRuleSetResponse
) -> None:
    mocked_backend.return_value.json.return_value = rule_set_response.model_dump()

    connector = BackendApiConnector.get()
    response = connector.get_rule_set("NGwfzG8ROsrvIiQIVDVy")

    assert response == rule_set_response

    assert mocked_backend.call_args == call(
        "GET",
        "http://localhost:8080/v0/rule-set/NGwfzG8ROsrvIiQIVDVy",
        None,
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
    )


def test_merged_person_from_login_mocked(
    mocked_ldap_backend: MagicMock, merged_person: MergedPerson
) -> None:
    mocked_return = merged_person.model_dump()
    mocked_ldap_backend.return_value.json.return_value = mocked_return

    connector = LDAPBackendApiConnector.get()
    response = connector.merged_person_from_login("mex_user", "password")

    assert response == merged_person

    assert mocked_ldap_backend.call_args == call(
        "POST",
        "http://localhost:8080/v0/merged-person-from-login",
        None,
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
        auth=("mex_user", "password"),
    )


def test_delete_rule_set_mocked(mocked_backend: MagicMock) -> None:
    connector = BackendApiConnector.get()
    connector.delete_rule_set("NGwfzG8ROsrvIiQIVDVy")

    assert mocked_backend.call_args == call(
        "DELETE",
        "http://localhost:8080/v0/rule-set/NGwfzG8ROsrvIiQIVDVy",
        None,
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
    )


def test_delete_merged_item_mocked(mocked_backend: MagicMock) -> None:
    connector = BackendApiConnector.get()
    connector.delete_merged_item("NGwfzG8ROsrvIiQIVDVy", include_rule_set=True)

    assert mocked_backend.call_args == call(
        "DELETE",
        "http://localhost:8080/v0/merged-item/NGwfzG8ROsrvIiQIVDVy",
        {"includeRuleSet": "true"},
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
    )


def test_merge_items_mocked(mocked_backend: MagicMock) -> None:
    goner_id = MergedPersonIdentifier("e3VhxMhEKyjqN5flzLpiEB")
    keeper_id = MergedPersonIdentifier("NGwfzG8ROsrvIiQIVDVy")

    connector = BackendApiConnector.get()
    connector.merge_items(goner_id, keeper_id)

    assert mocked_backend.call_args == call(
        "POST",
        "http://localhost:8080/v0/merge",
        None,
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
        data=Joker(),
    )
    assert json.loads(mocked_backend.call_args.kwargs["data"]) == {
        "gonerIdentifier": "e3VhxMhEKyjqN5flzLpiEB",
        "keeperIdentifier": "NGwfzG8ROsrvIiQIVDVy",
    }


def test_get_persons_mocked(
    mocked_backend: MagicMock, extracted_person: ExtractedPerson
) -> None:
    mocked_return = {"items": [extracted_person.model_dump()], "total": 1}
    mocked_backend.return_value.json.return_value = mocked_return

    connector = BackendApiConnector.get()
    response = connector.get_persons(
        display_name="Meinrad Tintzmann",
        employee_id="42",
        given_name="Meinrad",
        mail="TintzmannM@rki.de",
        object_guid="guid-42",
        sam_account_name="TintzmannM",
        surname="Tintzmann",
        offset=3,
        limit=2,
    )

    assert response.items == [extracted_person]
    assert response.total == 1

    assert mocked_backend.call_args == call(
        "POST",
        "http://localhost:8080/v0/ldap/_search",
        None,
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
        data=json.dumps(
            {
                "entityType": ["ExtractedPerson"],
                "displayName": "Meinrad Tintzmann",
                "employeeId": "42",
                "givenName": "Meinrad",
                "mail": "TintzmannM@rki.de",
                "objectGuid": "guid-42",
                "samAccountName": "TintzmannM",
                "surname": "Tintzmann",
                "skip": 3,
                "limit": 2,
            }
        ),
    )


def test_get_persons_mocked_defaults(
    mocked_backend: MagicMock, extracted_person: ExtractedPerson
) -> None:
    mocked_return = {"items": [extracted_person.model_dump()], "total": 1}
    mocked_backend.return_value.json.return_value = mocked_return

    connector = BackendApiConnector.get()
    connector.get_persons()

    assert mocked_backend.call_args == call(
        "POST",
        "http://localhost:8080/v0/ldap/_search",
        None,
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
        data=json.dumps(
            {
                "entityType": ["ExtractedPerson"],
                "displayName": "*",
                "employeeId": "*",
                "givenName": "*",
                "mail": "*",
                "objectGuid": "*",
                "samAccountName": "*",
                "surname": "*",
                "skip": 0,
                "limit": 10,
            }
        ),
    )


def test_get_person_mocked(
    mocked_backend: MagicMock, extracted_person: ExtractedPerson
) -> None:
    mocked_return = {"items": [extracted_person.model_dump()], "total": 1}
    mocked_backend.return_value.json.return_value = mocked_return

    connector = BackendApiConnector.get()
    response = connector.get_person(surname="Tintzmann")

    assert response == extracted_person

    assert mocked_backend.call_args == call(
        "POST",
        "http://localhost:8080/v0/ldap/_search",
        None,
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
        data=json.dumps(
            {
                "entityType": ["ExtractedPerson"],
                "displayName": "*",
                "employeeId": "*",
                "givenName": "*",
                "mail": "*",
                "objectGuid": "*",
                "samAccountName": "*",
                "surname": "Tintzmann",
                "skip": 0,
                "limit": 2,
            }
        ),
    )


def test_get_person_mocked_empty_result(mocked_backend: MagicMock) -> None:
    mocked_backend.return_value.json.return_value = {"items": [], "total": 0}

    connector = BackendApiConnector.get()

    with pytest.raises(EmptySearchResultError, match="Cannot find AD person"):
        connector.get_person(surname="does-not-exist")


def test_get_person_mocked_multiple_results(
    mocked_backend: MagicMock, extracted_person: ExtractedPerson
) -> None:
    mocked_backend.return_value.json.return_value = {
        "items": [extracted_person.model_dump(), extracted_person.model_dump()],
        "total": 2,
    }

    connector = BackendApiConnector.get()

    with pytest.raises(FoundMoreThanOneError, match="Found multiple AD persons"):
        connector.get_person()


def test_get_functional_accounts_mocked(
    mocked_backend: MagicMock,
    contact_point: ExtractedContactPoint,
) -> None:
    mocked_return = {"items": [contact_point.model_dump()], "total": 1}
    mocked_backend.return_value.json.return_value = mocked_return

    connector = BackendApiConnector.get()
    response = connector.get_functional_accounts(
        mail="dummy@example.com", offset=3, limit=2
    )

    assert response.items == [contact_point]
    assert response.total == 1

    assert mocked_backend.call_args == call(
        "POST",
        "http://localhost:8080/v0/ldap/_search",
        None,
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
        data=json.dumps(
            {
                "entityType": ["ExtractedContactPoint"],
                "mail": "dummy@example.com",
                "skip": 3,
                "limit": 2,
            }
        ),
    )


def test_get_functional_accounts_mocked_defaults(
    mocked_backend: MagicMock,
    contact_point: ExtractedContactPoint,
) -> None:
    mocked_return = {"items": [contact_point.model_dump()], "total": 1}
    mocked_backend.return_value.json.return_value = mocked_return

    connector = BackendApiConnector.get()
    connector.get_functional_accounts()

    assert mocked_backend.call_args == call(
        "POST",
        "http://localhost:8080/v0/ldap/_search",
        None,
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
        data=json.dumps(
            {
                "entityType": ["ExtractedContactPoint"],
                "mail": "*",
                "skip": 0,
                "limit": 10,
            }
        ),
    )


def test_get_functional_account_mocked(
    mocked_backend: MagicMock,
    contact_point: ExtractedContactPoint,
) -> None:
    mocked_return = {"items": [contact_point.model_dump()], "total": 1}
    mocked_backend.return_value.json.return_value = mocked_return

    connector = BackendApiConnector.get()
    response = connector.get_functional_account(mail="dummy@example.com")

    assert response == contact_point

    assert mocked_backend.call_args == call(
        "POST",
        "http://localhost:8080/v0/ldap/_search",
        None,
        headers={
            "Accept": "application/json",
            "User-Agent": "rki/mex",
        },
        timeout=10,
        data=json.dumps(
            {
                "entityType": ["ExtractedContactPoint"],
                "mail": "dummy@example.com",
                "skip": 0,
                "limit": 2,
            }
        ),
    )


def test_get_functional_account_mocked_empty_result(mocked_backend: MagicMock) -> None:
    mocked_backend.return_value.json.return_value = {"items": [], "total": 0}

    connector = BackendApiConnector.get()

    with pytest.raises(
        EmptySearchResultError, match="Cannot find AD functional account"
    ):
        connector.get_functional_account(mail="does-not-exist@rki.de")


def test_get_functional_account_mocked_multiple_results(
    mocked_backend: MagicMock,
    contact_point: ExtractedContactPoint,
) -> None:
    mocked_backend.return_value.json.return_value = {
        "items": [contact_point.model_dump(), contact_point.model_dump()],
        "total": 2,
    }

    connector = BackendApiConnector.get()

    with pytest.raises(
        FoundMoreThanOneError, match="Found multiple AD functional accounts"
    ):
        connector.get_functional_account(mail="dummy@example.com")
