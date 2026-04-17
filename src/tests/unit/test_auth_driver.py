import pytest

from deps_core.drivers.api import AuthDriverMixin
from deps_core.auth.deps_auth import AUTH_HEADER, DEPS_TOKEN_HEADER, JWT_PREFIX
from deps_core.auth.exceptions import DepsAuthError


@pytest.fixture
def token_auth_mixin():
    yield AuthDriverMixin()


class TestTokenAuthMixin:
    def test_set_user_context__context_is_set(self, token_auth_mixin, user_context_var):
        token_auth_mixin.set_user_context(user_context_var)
        assert token_auth_mixin._user_context == user_context_var

    def test_set_auth_token__token_passed_as_argument__header_is_set(self, token_auth_mixin):
        expected_token = "token"
        token_auth_mixin._access_token = expected_token
        assert token_auth_mixin._get_auth_header()[AUTH_HEADER] == f"{JWT_PREFIX}{expected_token}"

    def test_set_auth_token__token_not_passed__got_token_from_current_user__auth_header_is_set(
        self, token_auth_mixin, user_context_var, user_with_auth_token
    ):
        token_auth_mixin.set_user_context(user_context_var)
        user_context_var.set(user_with_auth_token)
        assert token_auth_mixin._get_auth_header()[AUTH_HEADER] == f"{JWT_PREFIX}{user_with_auth_token['token']}"

    def test_set_auth_token__token_not_passed__got_deps_token_from_current_user__deps_header_is_set(
        self, token_auth_mixin, user_context_var, user_with_deps_token
    ):
        token_auth_mixin.set_user_context(user_context_var)
        user_context_var.set(user_with_deps_token)
        assert token_auth_mixin._get_auth_header()[DEPS_TOKEN_HEADER] == user_with_deps_token['deps_token']

    def test_set_auth_token__token_passed__got_token_from_current_user__token_is_set(
        self, token_auth_mixin, user_context_var, user_with_auth_token
    ):
        expected_token = "auth_token"
        token_auth_mixin._access_token = expected_token
        token_auth_mixin.set_user_context(user_context_var)
        user_context_var.set(user_with_auth_token)
        assert token_auth_mixin._get_auth_header()[AUTH_HEADER] == f"{JWT_PREFIX}{expected_token}"

    def test_set_auth_token__token_passed__got_deps_token_from_current_user__deps_header_is_set(
        self, token_auth_mixin, user_context_var, user_with_deps_token
    ):
        expected_token = "auth_token"
        empty_prefix = ""
        token_auth_mixin._access_token = expected_token
        token_auth_mixin.set_user_context(user_context_var)
        user_context_var.set(user_with_deps_token)
        assert token_auth_mixin._get_auth_header()[DEPS_TOKEN_HEADER] == f"{empty_prefix}{expected_token}"

    def test_set_auth_token__token_not_passed__got_empty_token_from_current_user__error_raised(
        self, token_auth_mixin, user_context_var
    ):
        token_auth_mixin.set_user_context(user_context_var)
        user_context_var.set({})
        with pytest.raises(DepsAuthError):
            token_auth_mixin._get_auth_header()

    def test_set_auth_token__token_not_passed__cannot_get_current_user__error_raised(
        self, token_auth_mixin, user_context_var
    ):
        token_auth_mixin.set_user_context(user_context_var)
        with pytest.raises(DepsAuthError):
            token_auth_mixin._get_auth_header()
