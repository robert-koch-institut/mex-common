from unittest.mock import MagicMock, Mock

import pytest
from pytest import MonkeyPatch

from mex.common.backend_api.connector import (
    BackendApiConnector,
    LDAPBackendApiConnector,
)
from mex.common.models import ExtractedContactPoint
from mex.common.types import MergedPrimarySourceIdentifier


@pytest.fixture
def mocked_backend(monkeypatch: MonkeyPatch) -> MagicMock:
    """Return the mocked request dispatch method of backend connector."""
    mocked_send_request = MagicMock(
        spec=BackendApiConnector._send_request,
        return_value=Mock(json=MagicMock(return_value={})),
        name="mocked_backend_send_request",
    )
    monkeypatch.setattr(BackendApiConnector, "_send_request", mocked_send_request)
    return mocked_send_request


@pytest.fixture
def mocked_ldap_backend(monkeypatch: MonkeyPatch) -> MagicMock:
    """Return the mocked request dispatch method of LDAP backend connector."""
    mocked_send_request = MagicMock(
        spec=LDAPBackendApiConnector._send_request,
        return_value=Mock(json=MagicMock(return_value={})),
        name="mocked_ldap_backend_send_request",
    )
    monkeypatch.setattr(LDAPBackendApiConnector, "_send_request", mocked_send_request)
    return mocked_send_request


@pytest.fixture
def contact_point(
    extracted_primary_source_ids: dict[str, MergedPrimarySourceIdentifier],
) -> ExtractedContactPoint:
    """Return a dummy extracted contact point as a backend response payload."""
    return ExtractedContactPoint(
        hadPrimarySource=extracted_primary_source_ids["ldap"],
        identifierInPrimarySource="dummy-contact-point",
        email=["dummy@example.com"],
    )
