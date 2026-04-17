import pytest
from pytest import raises

from deps_core.domain.exceptions import (
    FileStorageRequestError,
)


@pytest.fixture(scope="function", autouse=True)
def metadata():
    m = dict(
        width=100,
        height=100,
    )

    return m


@pytest.fixture(scope="function", autouse=False)
def image_metadata(table, textline):
    m = dict(
        width=100,
        height=100,
        textlines=[textline.model_dump_json()],
        detected_tables=[table.model_dump_json()],
    )

    return m


def test_file_storage_metadata__upload__success(mocked_storage_service, metadata):
    path = "some_path.png"
    mocked_storage_service.upload_metadata(path, metadata)


def test_file_storage_metadata__load_valid_path__success(mocked_storage_service, metadata):
    path = "some_path.png"
    mocked_storage_service.upload_metadata(path, metadata)

    uploaded_metadata = mocked_storage_service.load_metadata(path)

    assert metadata == uploaded_metadata


def test_file_storage_metadata__upload_load_image_metadata__success(
    mocked_storage_service, image_metadata
):
    path = "some_path.png"
    mocked_storage_service.upload_metadata(path, image_metadata)

    uploaded_metadata = mocked_storage_service.load_metadata(path)

    assert image_metadata == uploaded_metadata


def test_file_storage_metadata__upload_patch_metadata__success(mocked_storage_service):
    path = "some_path.png"
    metadata = {
        "width": 100,
        "height": 200,
    }

    mocked_storage_service.upload_metadata(path, metadata)
    upload_metadata = mocked_storage_service.load_metadata(path)
    assert upload_metadata["width"] == 100
    assert upload_metadata["height"] == 200

    metadata_patch = {
        "detected_tables": "tables",
    }
    mocked_storage_service.upload_metadata(path, metadata_patch)

    upload_metadata = mocked_storage_service.load_metadata(path)
    assert upload_metadata["width"] == 100
    assert upload_metadata["height"] == 200
    assert upload_metadata["detected_tables"] == "tables"


def test_file_storage_metadata__load_invalid_path__return_empty(mocked_storage_service, metadata):
    invalid_path = "invalid_image.png"

    uploaded_metadata = mocked_storage_service.load_metadata(invalid_path)

    assert uploaded_metadata == {}


def test_file_storage_metadata__delete_valid_path__success(mocked_storage_service, metadata):
    path = "some_path.png"

    mocked_storage_service.upload_metadata(path, metadata)
    upload_metadata = mocked_storage_service.load_metadata(path)
    assert upload_metadata != {}

    mocked_storage_service.delete_metadata(path)
    upload_metadata = mocked_storage_service.load_metadata(path)
    assert upload_metadata == {}


def test_file_storage_metadata__delete_invalid_path__fail(mocked_storage_service, metadata):
    invalid_path = "invalid_image.png"

    mocked_storage_service.delete_metadata(invalid_path)
