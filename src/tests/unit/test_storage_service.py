import pytest

from deps_core.domain.services.storage import StorageControllerService
from deps_core.auth.deps_auth import AUTH_HEADER, JWT_PREFIX, KEY_PREFIX


def test_set_auth_token__auth_enabled__get_from_user_context__auth_header_set(user_context_var, user_with_auth_token, requests_mock, settings):
    file_name = "some_file.png"
    download_url = f"{settings.file_storage_url}/{file_name}"
    storage_service = StorageControllerService(file_storage_url=settings.file_storage_url)
    requests_mock.get(download_url, status_code=200)
    storage_service.set_user_context(user_context_var)
    user_context_var.set(user_with_auth_token)
    storage_service.download_content(file_name)

    request_headers = requests_mock.request_history[0].headers
    assert request_headers[AUTH_HEADER] == f"{JWT_PREFIX}{user_with_auth_token['token']}"


def test_set_auth_token__auth_disabled__auth_header_not_set(requests_mock, settings):
    storage_service = StorageControllerService(file_storage_url=settings.file_storage_url)
    file_name = "some_file.png"
    download_url = f"{settings.file_storage_url}/{file_name}"
    requests_mock.get(download_url, status_code=200)
    storage_service.download_content(file_name)

    request_headers = requests_mock.request_history[0].headers
    assert AUTH_HEADER not in request_headers
