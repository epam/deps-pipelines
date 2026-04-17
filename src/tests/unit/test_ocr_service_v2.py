import io

from deps_core.auth.deps_auth import AUTH_HEADER, JWT_PREFIX


test_json = [
        {
            "id": 1,
            "word_boxes": [
                {
                    "content": "-~",
                     "bbox": {
                        "x": 0.5,
                        "y": 0.5,
                        "w": 0.1,
                        "h": 0.1,
                    },
                    "confidence": 0.5703614807128906,
                },
                {
                    "content": "=",
                    "bbox": {
                        "x": 0,
                        "y": 0,
                        "w": 0.1,
                        "h": 0.1,
                    },
                    "confidence": 0.43144832611083983,
                },
            ],
        }
    ]


def test_set_auth_token__auth_enabled__get_from_user_context__auth_header_set(ocr_service_v2, user_context_var, user_with_auth_token, requests_mock, settings):
    requests_mock.post(settings.ocr_api_url, status_code=200, json=test_json)
    ocr_service_v2.set_user_context(user_context_var)
    user_context_var.set(user_with_auth_token)
    ocr_service_v2._auth_enabled = True
    ocr_service_v2.extract_text(io.BytesIO(), "TESSERACT")

    request_headers = requests_mock.request_history[0].headers
    assert request_headers[AUTH_HEADER] == f"{JWT_PREFIX}{user_with_auth_token['token']}"


def test_set_auth_token__auth_disabled__auth_header_not_set(ocr_service_v2, requests_mock, settings):
    requests_mock.post(settings.ocr_api_url, status_code=200, json=test_json)
    ocr_service_v2._auth_enabled = False
    ocr_service_v2.extract_text(io.BytesIO(), "TESSERACT")

    request_headers = requests_mock.request_history[0].headers
    assert AUTH_HEADER not in request_headers
