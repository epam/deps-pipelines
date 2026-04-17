import logging
from typing import Any, Dict, List

import requests
from pydantic import ValidationError
from requests.exceptions import ConnectionError, HTTPError, Timeout, TooManyRedirects

from deps_core.domain.entities.table import TableSchema
from deps_core.domain.exceptions import (
    TablesHTTPError,
    TablesRequestFailsError,
    TablesValidationError,
)
from deps_core.drivers.api import AuthDriverMixin

_logger = logging.getLogger(__name__)
_logger.setLevel(logging.INFO)


class TableService(AuthDriverMixin):
    """Sends requests to Table Service API.

    Raises:
        TablesRequestFailsError: if something went wrong during http-request.
        TablesHTTPError: if server responded with 4** or 5** status codes.
        TablesValidationError: if any table in response is not a valid TableSchema object.

    If you want to catch all errors raised by service at once, use TableServiceError.
    """

    def __init__(
        self,
        tables_api_url: str,
        verify_ssl: bool | None = True,
        access_token: str | None = None,
    ):
        """
        Args:
            tables_api_url (str): Table Service API url.
            verify_ssl (bool, optional): Enable SSL certificates checking during requests (default is True).
            access_token (str, optional): Authorization token. Will be used in AuthDriverMixin (default is None).
        """
        self._api_url = tables_api_url
        self._verify_ssl = verify_ssl
        super().__init__(access_token=access_token)

    def detect_extract_tables_from_file(
        self,
        file: bytes,
        ocr_engine: str,
        table_detection_engine: str,
        language: str,
    ) -> List[TableSchema]:
        """Detect and extract tables from file.

        Args:
            file (bytes): file content with tables to be extracted.
            ocr_engine (str): OCR engine used in extraction.
            table_detection_engine (str): engine used in table detection.
            language (str): language of tables data.

        Returns:
            List of extracted tables.
        """

        files = {"file": file}
        request_data = {
            "ocrEngine": ocr_engine,
            "tableDetectionEngine": table_detection_engine,
            "language": language,
        }

        endpoint = "/v1/file/detect"
        return self._get_tables_from_request(
            endpoint=endpoint, data=request_data, files=files
        )

    def detect_extract_tables_from_file_storage(
        self,
        file_info: str,
        ocr_engine: str,
        table_detection_engine: str,
        language: str,
        area: Dict[str, int] | None = None,
        transformations: Dict[str, int] | None = None,
    ) -> List[TableSchema]:
        """Detect and extract tables from file storage.

        Args:
            file_info (str): path to blob file in file storage.
            ocr_engine (str): OCR engine used in extraction.
            table_detection_engine (str): engine used in table detection.
            language (str): language of tables data.
            area (dict of str: int, optional): area of document (x, y, w, h, page) containing tables (default is None).
            transformations (dict of str: int, optional): rotation of document in degrees (default is None).

        Returns:
            List of extracted tables.
        """

        request_data = {
            "blobFile": file_info,
            "ocrEngine": ocr_engine,
            "tableDetectionEngine": table_detection_engine,
            "language": language,
            "area": area,
            "transformations": transformations,
        }

        endpoint = "/v1/storage/detect"
        return self._get_tables_from_request(endpoint=endpoint, data=request_data)

    def extract_tables_from_file_storage(
        self,
        file_info: str,
        ocr_engine: str,
        language: str,
        table: TableSchema,
        area: Dict[str, int] | None,
        transformations: Dict[str, int] | None,
    ) -> List[TableSchema]:
        """Extract tables from file storage.

        Args:
            file_info (str): path to blob file in file storage.
            ocr_engine (str): OCR engine used in extraction.
            table (TableSchema): table schema to be extracted.
            language (str): language of tables data.
            area (dict of str: int, optional): area of document (x, y, w, h, page) containing tables (default is None).
            transformations (dict of str: int, optional): rotation of document in degrees (default is None).

        Returns:
            List of extracted tables.
        """

        request_data = {
            "blobFile": file_info,
            "ocrEngine": ocr_engine,
            "language": language,
            "table": table,
            "area": area,
            "transformations": transformations,
        }

        endpoint = "/v1/storage/extract"
        return self._get_tables_from_request(endpoint=endpoint, data=request_data)

    def healthcheck(self) -> int:
        """Checks if Table Service is running.

        Returns:
            Code of HTTP-response. Code 200 means that service is running."""

        endpoint = "/healthcheck"
        return self._send_request(request_type="get", endpoint=endpoint).status_code

    def _get_tables_from_request(
        self,
        endpoint: str,
        data: Dict[str, Any],
        files: Dict[str, bytes] | None = None,
    ) -> List[TableSchema]:
        """Sends request and parse tables data from response."""

        response = self._send_request(
            request_type="post", endpoint=endpoint, data=data, files=files
        )

        _logger.info("Extracting data from response..")
        tables = []
        for table in response.json():
            try:
                table_schema_object = TableSchema(**table)
            except ValidationError:
                raise TablesValidationError(
                    f"Table in response is not a valid TableSchema object: {table}"
                )
            tables.append(table_schema_object)
        return tables

    def _send_request(
        self,
        request_type: str,
        endpoint: str,
        data: Dict[str, Any] | None = None,
        files: Dict[str, bytes] | None = None,
    ) -> requests.Response:
        """Sends http-request to Table Service API."""

        url = f"{self._api_url}{endpoint}"

        _logger.info("Sending request to table service. It takes some time..")
        try:
            if request_type == "get":
                response = self._session.get(url, verify=self._verify_ssl)
            elif request_type == "post":
                response = self._session.post(
                    url, json=data, files=files, verify=self._verify_ssl
                )
            else:
                raise ValueError(f"Unknown type of request: {request_type}")

        except (ConnectionError, Timeout, TooManyRedirects) as e:
            raise TablesRequestFailsError(f"Request failed: {e}")

        self._handle_http_errors(response)
        _logger.info("Response from table service received successfully")
        return response

    @staticmethod
    def _handle_http_errors(response: requests.Response) -> None:
        """Handles http-errors."""
        try:
            response.raise_for_status()
        except HTTPError as e:
            raise TablesHTTPError(
                f"Table service returned {e.response.status_code} code: {e.response.reason}"
            )
