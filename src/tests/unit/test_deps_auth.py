import pytest

from deps_core.auth.deps_auth import (
    DepsAuthService,
    KEY_PREFIX,
    AUTH_HEADER,
    DEPS_TOKEN_HEADER,
    JWT_PREFIX,
)
from deps_core.auth.exceptions import DepsAuthError, EmptyAuthorizationHeader


token_string = 'Bearer token'

expected_token_decode_response = {
    "sub": "user1", "realm_access": {"roles": ["role1"]}, "groups": ["group1"],
    "token": "Bearer token",
}

expected_token_credentials = {
    "subject": "user1", "roles": ["role1"], "groups": ["group1"],
    "token": "Bearer token",
}

deps_token_string = '''
    {"subject": "user1", "roles": ["role1"], "groups": ["group1"], "organisation": "group1",
     "email": "user@email.com", "first_name": "first_name", "last_name": "last_name",
     "deps_token": "token", "token": "token"}
'''

expected_deps_token_credentials = {
    "subject": "user1", "roles": ["role1"], "groups": ["group1"], "organisation": "group1",
    "email": "user@email.com", "first_name": "first_name", "last_name": "last_name",
    "deps_token": "token", "token": "token",
}


def test_deps_auth__no_auth_service__raise_exception():
    with pytest.raises(DepsAuthError):
        DepsAuthService()


def test_deps_auth__jwt_service_passed_authorize_api_key__exception_raised(mocker):
    deps_auth = DepsAuthService(jwt_auth_service=mocker.Mock())
    api_key = f"{KEY_PREFIX} some_key"
    request_header = {AUTH_HEADER: api_key}

    with pytest.raises(DepsAuthError):
        deps_auth.authorize(request_header)


def test_deps_auth__api_key_service_passed_authorize_jwt__exception_raised(mocker):
    deps_auth = DepsAuthService(api_key_auth_service=mocker.Mock())
    api_key = f"{JWT_PREFIX} some_key"
    request_header = {AUTH_HEADER: api_key}

    with pytest.raises(DepsAuthError):
        deps_auth.authorize(request_header)


def test_deps_auth__api_key_service_passed_authorize_key_invalid_header__exception_raised(
    mocker,
):
    deps_auth = DepsAuthService(api_key_auth_service=mocker.Mock())
    api_key = f"{KEY_PREFIX} "
    request_header = {AUTH_HEADER: api_key}

    with pytest.raises(EmptyAuthorizationHeader):
        deps_auth.authorize(request_header)


def test_deps_auth__jwt_service_passed_authorize_token__auth_token_set(mocker):
    deps_auth = DepsAuthService(jwt_auth_service=mocker.Mock())
    deps_auth._jwt_auth_service.decode.return_value = expected_token_decode_response
    request_header = {AUTH_HEADER: token_string}
    credentials_result = deps_auth.authorize(request_header)
    assert all((
        credentials_result["subject"] == expected_token_credentials["subject"],
        credentials_result["roles"] == expected_token_credentials["roles"],
        credentials_result["groups"] == expected_token_credentials["groups"],
        len(credentials_result) == len(expected_token_credentials),
    ))


def test_deps_auth__jwt_service_passed_authorize_deps_token__deps_token_set(mocker):
    deps_auth = DepsAuthService(jwt_auth_service=mocker.Mock())
    request_header = {DEPS_TOKEN_HEADER: deps_token_string}
    credentials_result = deps_auth.authorize(request_header)
    assert all((
        credentials_result["subject"] == expected_deps_token_credentials["subject"],
        credentials_result["roles"] == expected_deps_token_credentials["roles"],
        credentials_result["groups"] == expected_deps_token_credentials["groups"],
        credentials_result["organisation"] == expected_deps_token_credentials["organisation"],
        credentials_result["email"] == expected_deps_token_credentials["email"],
        credentials_result["first_name"] == expected_deps_token_credentials["first_name"],
        credentials_result["last_name"] == expected_deps_token_credentials["last_name"],
        len(credentials_result) == len(expected_deps_token_credentials),
    ))


def test_deps_auth__jwt_service_passed_authorize_deps_token_and_auth_token__deps_token_set(mocker):
    deps_auth = DepsAuthService(jwt_auth_service=mocker.Mock())
    request_headers = {
        DEPS_TOKEN_HEADER: deps_token_string,
        AUTH_HEADER: deps_token_string
    }
    credentials_result = deps_auth.authorize(request_headers)
    assert all((
        credentials_result["subject"] == expected_deps_token_credentials["subject"],
        credentials_result["roles"] == expected_deps_token_credentials["roles"],
        credentials_result["groups"] == expected_deps_token_credentials["groups"],
        credentials_result["organisation"] == expected_deps_token_credentials["organisation"],
        credentials_result["email"] == expected_deps_token_credentials["email"],
        credentials_result["first_name"] == expected_deps_token_credentials["first_name"],
        credentials_result["last_name"] == expected_deps_token_credentials["last_name"],
        len(credentials_result) == len(expected_deps_token_credentials),
    ))
