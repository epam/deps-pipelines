from io import BytesIO

from requests import Response
from requests.exceptions import ConnectionError, HTTPError, Timeout

from deps_core.domain.entities import OMRBoxModel, OMRDataModel
from deps_core.domain.exceptions import (
    OMRDataValidationError,
    OMRHTTPError,
    OMRRequestError,
)
from deps_core.drivers.api import AuthDriverMixin


class OMRService(AuthDriverMixin):
    """
    Sends requests to OMR Service API.

    Raises:
        OMRRequestError: if something went wrong during http-request.
        OMRHTTPError: if server responded with 4** or 5** status codes.
        OMRDataValidationError: if data in response is not a valid OMRDataModel.

    If you want to catch all errors raised by service, use OMRServiceError.
    """

    def __init__(
        self,
        omr_service_url: str,
        verify_ssl: bool = True,
        access_token: str | None = None,
    ):
        """
        Args:
            omr_service_url (str): OMR Service API url.
            verify_ssl (bool, optional): Enable SSL certificates checking during requests (default is True).
            access_token (str, optional): Authorization token. Will be used in AuthDriverMixin (default is None).
        """
        self._omr_service_url = omr_service_url
        self._verify_ssl = verify_ssl
        super().__init__(access_token=access_token)

    def classify_from_file(self, image: BytesIO) -> OMRDataModel:  # type: ignore[return]
        """
        Classify image by predicting type of checkbox.

        Args:
            image (BytesIO): Image to classify.

        Returns:
            OMRDataModel.
        """
        classify_endpoint = self._omr_service_url + "/api/omr/v1/classify"
        try:
            response = self._send_image_to_omr(image, classify_endpoint)
            return self._handle_omr_response(response)
        except Exception as e:
            self._handle_errors(e)

    def _send_image_to_omr(self, image: BytesIO, endpoint: str) -> Response:
        """Sends request to OMRService endpoint."""
        files = {"file": image}
        response = self._session.post(
            endpoint,
            files=files,
            verify=self._verify_ssl,
        )
        response.raise_for_status()
        return response

    @staticmethod
    def _handle_omr_response(response: Response) -> OMRDataModel:
        """Converts response data to OMRDataModel."""
        box = response.json()
        try:
            return OMRDataModel(
                label=box["label"],
                value=box["value"],
                confidence=box["probability"],
                coordinates=OMRBoxModel(x=box["x"], y=box["y"], w=box["w"], h=box["h"]),
            )
        except KeyError as e:
            raise OMRDataValidationError(f"Key {e} is missing in response model: {box}")

    @staticmethod
    def _handle_errors(exc: Exception) -> None:
        """Handles errors occurred during request."""
        if isinstance(exc, (ConnectionError, Timeout)):
            raise OMRRequestError(f"Request failed: {exc}")
        elif isinstance(exc, HTTPError):
            raise OMRHTTPError(
                f"OMR service returned {exc.response.status_code} code: {exc.response.reason}"
            )
        else:
            raise
