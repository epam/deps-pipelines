from unittest.mock import MagicMock
from typing import List

from deps_core.domain.entities.table import TableSchema
from deps_core.auth.deps_auth import AUTH_HEADER, JWT_PREFIX

test_response = '''[
  {
    "cells": [
      {
        "coordinates": {
          "column": 0,
          "row": 0,
          "colspan": 1,
          "rowspan": 1
        },
        "value": "string",
        "confidence": 1
      }
    ],
    "rows": [
      {
        "y": 0
      }
    ],
    "columns": [
      {
        "x": 0
      }
    ],
    "coordinates": {
      "y": 0,
      "x": 0,
      "w": 0,
      "h": 0,
      "page": 1
    }
  }
]'''


def mock_http_response(service, mock, text):
    mocked_response = mock(text=text)
    service._send_request = MagicMock(return_value=mocked_response)
    return service


def test_detect_extract_tables_from_file__success(tables_service, tables_service_request_data, response_mock):
    data = tables_service_request_data
    tables_service = mock_http_response(tables_service, response_mock, test_response)

    tables = tables_service.detect_extract_tables_from_file(
        file=data.image_file,
        ocr_engine=data.ocr_engine,
        table_detection_engine=data.table_detection_engine,
        language=data.language,
    )

    assert isinstance(tables, List)
    for table in tables:
        assert isinstance(table, TableSchema)


def test_detect_extract_tables_from_file_storage__success(tables_service, tables_service_request_data, response_mock):
    data = tables_service_request_data
    tables_service = mock_http_response(tables_service, response_mock, test_response)

    tables = tables_service.detect_extract_tables_from_file_storage(
        file_info=data.file_info,
        ocr_engine=data.ocr_engine,
        table_detection_engine=data.table_detection_engine,
        language=data.language,
        area=data.area,
        transformations=data.transformations,
    )

    assert isinstance(tables, List)
    for table in tables:
        assert isinstance(table, TableSchema)


def test_extract_tables_from_file_storage__success(tables_service, tables_service_request_data, response_mock):
    data = tables_service_request_data
    tables_service = mock_http_response(tables_service, response_mock, test_response)

    tables = tables_service.extract_tables_from_file_storage(
        file_info=data.file_info,
        ocr_engine=data.ocr_engine,
        language=data.language,
        table=data.table,
        area=data.area,
        transformations=data.transformations,
    )

    assert isinstance(tables, List)
    for table in tables:
        assert isinstance(table, TableSchema)


def test_set_auth_token__auth_enabled__get_from_user_context__auth_header_set(tables_service, user_context_var, user_with_auth_token, requests_mock, settings):
    url = f"{settings.tables_api_url}/healthcheck"
    requests_mock.get(url, status_code=200)
    tables_service.set_user_context(user_context_var)
    user_context_var.set(user_with_auth_token)
    tables_service._auth_enabled = True
    tables_service.healthcheck()

    request_headers = requests_mock.request_history[0].headers
    assert request_headers[AUTH_HEADER] == f"{JWT_PREFIX}{user_with_auth_token['token']}"


def test_set_auth_token__auth_disabled__auth_header_not_set(tables_service, requests_mock, settings):
    url = f"{settings.tables_api_url}/healthcheck"
    requests_mock.get(url, status_code=200)
    tables_service._auth_enabled = False
    tables_service.healthcheck()

    request_headers = requests_mock.request_history[0].headers
    assert AUTH_HEADER not in request_headers

