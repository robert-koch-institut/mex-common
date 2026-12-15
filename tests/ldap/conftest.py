import pytest
from ldap3.core.exceptions import LDAPSocketOpenError

from mex.common.ldap.connector import LDAPConnector
from mex.common.settings import BaseSettings

SAMPLE_PERSON_ATTRS = {
    "company": ["RKI"],
    "department": ["XY"],
    "departmentNumber": ["XY2"],
    "displayName": ["Sample, Sam"],
    "employeeID": ["1024"],
    "givenName": ["Sam"],
    "mail": ["SampleS@mail.tld"],
    "objectGUID": ["{00000000-0000-4000-8000-000000000000}"],
    "ou": ["XY"],
    "sAMAccountName": ["SampleS"],
    "sn": ["Sample"],
}


@pytest.fixture(autouse=True)
def trust_ldap_mock_server(
    is_integration_test: bool,  # noqa: FBT001
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Skip TLS verification for the self-signed certificate of the slapd mock."""
    if is_integration_test:
        monkeypatch.setattr(BaseSettings.get(), "verify_session", False)


@pytest.fixture(autouse=True)
def skip_ldap_integration_tests_on_connection_error(
    is_integration_test: bool,  # noqa: FBT001
    trust_ldap_mock_server: None,  # noqa: ARG001
) -> None:
    if is_integration_test:
        try:
            LDAPConnector.get()
        except LDAPSocketOpenError:
            pytest.skip("LDAP unavailable")
