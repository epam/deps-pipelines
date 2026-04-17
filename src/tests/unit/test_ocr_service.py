import io
from unittest import mock

from pytest import raises

from deps_core.domain.entities import TextLine
from deps_core.domain.exceptions import OCREngineNotFoundError, OCRError
from deps_core.auth.deps_auth import AUTH_HEADER, JWT_PREFIX

TEST_JSON = [
    {
        "id": 1,
        "word_boxes": [
            {
                "content": "-~",
                "bbox": {
                    "left_top_point": {"x": 0, "y": 0},
                    "right_bottom_point": {"x": 38, "y": 8},
                },
                "confidence": 0.5703614807128906,
            },
            {
                "content": "=",
                "bbox": {
                    "left_top_point": {"x": 98, "y": 0},
                    "right_bottom_point": {"x": 109, "y": 5},
                },
                "confidence": 0.43144832611083983,
            },
        ],
    }
]


def test_process_valid_response(ocr_controller_service, requests_mock, settings):
    requests_mock.post(settings.ocr_api_url, status_code=200, json=TEST_JSON)
    assert ocr_controller_service.extract_text(io.BytesIO(), "TESSERACT") == [
        TextLine(**line) for line in TEST_JSON
    ]


def test_ocr__400_response__raises_exception(ocr_controller_service, requests_mock, settings):
    requests_mock.post(settings.ocr_api_url, status_code=400)
    with raises(OCRError):
        ocr_controller_service.extract_text(io.BytesIO(), "TESSERACT")


def test_engine_not_found_being_raised_on_422(ocr_controller_service, requests_mock, settings):
    requests_mock.post(settings.ocr_api_url, status_code=422)
    with raises(OCREngineNotFoundError):
        ocr_controller_service.extract_text(io.BytesIO(), "TESSERACT")


def test_set_auth_token__auth_enabled__get_from_user_context__auth_header_set(ocr_controller_service, user_context_var, user_with_auth_token, requests_mock, settings):
    requests_mock.post(settings.ocr_api_url, status_code=200, json=TEST_JSON)
    ocr_controller_service.set_user_context(user_context_var)
    user_context_var.set(user_with_auth_token)
    ocr_controller_service._auth_enabled = True
    ocr_controller_service.extract_text(io.BytesIO(), "TESSERACT")

    request_headers = requests_mock.request_history[0].headers
    assert request_headers[AUTH_HEADER] == f"{JWT_PREFIX}{user_with_auth_token['token']}"


def test_set_auth_token__auth_disabled__auth_header_not_set(ocr_controller_service, requests_mock, settings):
    requests_mock.post(settings.ocr_api_url, status_code=200, json=TEST_JSON)
    ocr_controller_service._auth_enabled = False
    ocr_controller_service.extract_text(io.BytesIO(), "TESSERACT")

    request_headers = requests_mock.request_history[0].headers
    assert AUTH_HEADER not in request_headers
