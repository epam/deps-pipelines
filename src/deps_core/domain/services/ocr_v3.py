import io
from typing import Any, Dict

from deps_core.domain.entities import TextLineModel
from deps_core.domain.entities.ocr_types_v3 import OCRV3ResultModel
from deps_core.domain.exceptions import OCREngineNotFoundError, OCRError
from deps_core.drivers.api import AuthDriverMixin


class OCRServiceV3(AuthDriverMixin):
    """
    Sends requests to OCR Service API.
    Use it only with v2 API version!

    Raises:
        OCREngineNotFoundError: if response status codes are 404, 422.
        OCRError: for the rest status codes except 200.
    """

    def __init__(
        self,
        ocr_service_url: str,
        verify_ssl: bool = True,
        access_token: str | None = None,
    ):
        """
        Args:
            ocr_service_url (str): OCR Service API url.
            verify_ssl (bool, optional): Enable SSL certificates checking during requests (default is True).
            auth_enabled (bool, optional): Enable authorization (default is False).
        """
        self._ocr_api_url = ocr_service_url
        self._verify_ssl = verify_ssl
        super().__init__(access_token=access_token)

    def extract_text(
        self,
        image: io.BytesIO,
        ocr_engine: str = "TESSERACT",
        language: str | None = "eng",
        engine_settings: Dict[str, Any] | None = None,
    ) -> OCRV3ResultModel:
        """
        Extracts text from image.

        Args:
            image (io.Bytes): Image content with text for extraction.
            ocr_engine (str, optional): OCR engine name that will be used for extraction
                (default is 'TESSERACT').
            language (str, optional): Language of the text.
            engine_settings (dict of str: any, optional): Additional engine settings (default is None).

        Returns:
            list of TextLineModel: List of TextLine objects with extracted data.
        """

        image.seek(0)
        files = {"file": image}
        data = {
            "engine": ocr_engine,
            "language": language,
            "engine_settings": engine_settings or {},
        }
        response = self._session.post(
            f"{self._ocr_api_url}/api/ocr/v2/extract-text",
            data=data,
            files=files,
            verify=self._verify_ssl,
        )

        if response.status_code != 200:
            self._raise_exception(response)

        return OCRV3ResultModel(
            textlines=[TextLineModel(**text_line) for text_line in response.json()]
        )

    @staticmethod
    def _raise_exception(response) -> None:
        if response.status_code in (404, 422):
            raise OCREngineNotFoundError(response.json())
        else:
            raise OCRError(response.json())
