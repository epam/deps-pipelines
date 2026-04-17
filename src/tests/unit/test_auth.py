import pytest

from deps_core.auth.api_key import APIKeyAuthService
from deps_core.auth.utils import generate_key
from deps_core.auth.exceptions import InvalidAPIKey


key = generate_key()
key_auth_service = APIKeyAuthService(key)


def test_api_key__valid_key__return_none():
    assert key_auth_service.authorize(key) is None


def test_api_key__not_valid_key__raise_exception():
    with pytest.raises(InvalidAPIKey):
        key_auth_service.authorize("not_valid_key")
