import io

import pytest

from deps_core.domain.entities import OMRDataModel, OMRBoxModel
from deps_core.domain.exceptions import OMRHTTPError, OMRDataValidationError
from deps_core.auth.deps_auth import AUTH_HEADER, JWT_PREFIX

OMR_TEST_RESPONSE = {
      "label": "square_checked",
      "value": True,
      "probability": 0.9,
      "x": 0.1,
      "y": 0.1,
      "w": 0.5,
      "h": 0.5
}

EXPECTED_TEST_MODEL = OMRDataModel(
        label=OMR_TEST_RESPONSE["label"],
        value=OMR_TEST_RESPONSE["value"],
        confidence=OMR_TEST_RESPONSE["probability"],
        coordinates=OMRBoxModel(
            x=OMR_TEST_RESPONSE["x"],
            y=OMR_TEST_RESPONSE["y"],
            w=OMR_TEST_RESPONSE["w"],
            h=OMR_TEST_RESPONSE["h"]
        )
)


class TestOMRService:
    empty_image = io.BytesIO

    def test_classify_from_file__successful_response__got_valid_model(self, omr_service, requests_mock, omr_service_url):
        requests_mock.post(omr_service_url, status_code=200, json=OMR_TEST_RESPONSE)

        with self.empty_image() as image:
            assert omr_service.classify_from_file(image) == EXPECTED_TEST_MODEL

    def test_classify_from_file__400_response__error_raised(self, omr_service, requests_mock, omr_service_url):
        requests_mock.post(omr_service_url, status_code=400)

        with self.empty_image() as image:
            with pytest.raises(OMRHTTPError):
                omr_service.classify_from_file(image)

    def test_classify_from_file__successful_response__omr_box_not_valid__error_raised(self, omr_service, requests_mock, omr_service_url):
        requests_mock.post(omr_service_url, status_code=200, json={"key": "value"})

        with self.empty_image() as image:
            with pytest.raises(OMRDataValidationError):
                omr_service.classify_from_file(image)

    def test_set_auth_token__user_context_set__get_from_user_context__auth_header_set(
        self, omr_service, user_context_var, user_with_auth_token, requests_mock, omr_service_url
    ):
        requests_mock.post(omr_service_url, status_code=200, json=OMR_TEST_RESPONSE)
        omr_service.set_user_context(user_context_var)
        user_context_var.set(user_with_auth_token)

        with self.empty_image() as image:
            omr_service.classify_from_file(image)

        request_headers = requests_mock.request_history[0].headers
        assert request_headers[AUTH_HEADER] == f"{JWT_PREFIX}{user_with_auth_token['token']}"

    def test_set_auth_token__no_user_context__auth_header_not_set(self, omr_service, requests_mock, omr_service_url):
        requests_mock.post(omr_service_url, status_code=200, json=OMR_TEST_RESPONSE)
        with self.empty_image() as image:
            omr_service.classify_from_file(image)

        request_headers = requests_mock.request_history[0].headers
        assert AUTH_HEADER not in request_headers
