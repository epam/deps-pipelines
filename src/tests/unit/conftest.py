import json
import os
import pytest
from contextvars import ContextVar

from deps_core.domain.services import OCRService, OCRControllerService, StorageControllerService, TableService, OMRService
from deps_core.settings import Settings
from deps_core.domain.exceptions import FileStorageRequestError

from deps_core.domain.entities.ocr_types import (
    TextLine,
    WordBox,
    Rectangle,
    Point,
)
from deps_core.domain.entities.table import (
    CellSchema,
    RowSchema,
    ColumnSchema,
    RelativeAreaSchema,
    TableSchema,
    CellCoordinatesSchema,
)


@pytest.fixture
def user_with_auth_token():
    return {"token": "auth_token"}


@pytest.fixture
def user_with_deps_token():
    return {"deps_token": "auth_token"}


@pytest.fixture
def user_context_var():
    return ContextVar("user")


@pytest.fixture
def settings():
    return Settings()


@pytest.fixture(scope="function", autouse=True)
def ocr_controller_service(settings) -> OCRControllerService:
    return OCRControllerService(settings.ocr_api_url)


@pytest.fixture(scope="function", autouse=True)
def ocr_service_v2(settings) -> OCRService:
    return OCRService(settings.ocr_api_url)


@pytest.fixture(scope="function", autouse=True)
def storage_service(settings):
    return StorageControllerService(settings.file_storage_url)


@pytest.fixture(scope="function", autouse=False)
def mocked_storage_service():
    return MockedFileStorage()


@pytest.fixture(scope="function", autouse=True)
def tables_service(settings):
    return TableService(settings.tables_api_url)


@pytest.fixture
def omr_service(settings) -> OMRService:
    return OMRService(settings.omr_service_url)


@pytest.fixture
def omr_service_url(settings) -> str:
    return f"{settings.omr_service_url}/api/omr/v1/classify"


@pytest.fixture(scope="function", autouse=True)
def application_service():
    class ApplicationService:
        def __init__(self, storage_service, ocr_service):
            self.storage = storage_service
            self.ocr = ocr_service

    return ApplicationService


@pytest.fixture(scope="function", autouse=False)
def table():
    t = TableSchema(
        cells=[
            CellSchema(
                coordinates=CellCoordinatesSchema(
                    column=1,
                    row=1,
                    colspan=1,
                    rowspan=1,
                ),
                value="Some text",
                confidence=1.0,
            )
        ],
        rows=[RowSchema(y=0.5), RowSchema(y=1.0)],
        columns=[ColumnSchema(x=0.3), ColumnSchema(x=0.7)],
        coordinates=RelativeAreaSchema(
            y=0.0,
            x=0.0,
            w=0.5,
            h=0.5,
            page=1
        )
    )

    return t


@pytest.fixture(scope="function", autouse=False)
def textline():
    t = TextLine(
        id=1,
        word_boxes=[
            WordBox(
                content="content",
                bbox=Rectangle(
                    left_top_point=Point(x=0, y=0),
                    right_bottom_point=Point(x=100, y=100),
                ),
                confidence=1.0,
            )
        ],
    )

    return t


class MockedFileStorage(StorageControllerService):
    def __init__(self):
        self.storage_dict = {}
        self._storage = "FILE_STORAGE"

    def download_content(self, file_path, storage="FILE_STORAGE"):
        if file_path not in self.storage_dict:
            raise FileStorageRequestError(f"File with path {file_path} is not found.")
        return self.storage_dict[file_path]

    def delete_file(self, file_path, storage="FILE_STORAGE"):
        if file_path in self.storage_dict:
            del self.storage_dict[file_path]

    def _upload_file(
        self,
        file_path,
        filename,
        file_object,
        storage="FILE_STORAGE",
        replace_if_exists=False,
    ):
        file_path = os.path.join(file_path, filename)
        if not replace_if_exists and file_path in self.storage_dict:
            raise FileStorageRequestError(f"File with path {file_path} already exists.")
        self.storage_dict[file_path] = file_object.read()


# TableService
class MockedTablesResponse:
    def __init__(self, text):
        self.text = text

    def json(self):
        return json.loads(self.text)


@pytest.fixture(scope="function")
def response_mock():
    return MockedTablesResponse


@pytest.fixture(scope="function")
def table_image_file():
    image_path = "tests/data/image_with_table.jpg"
    image_file = open(image_path, "rb")
    return image_file


class RequestData:
    def __init__(self, table, image_file):
        self.image_file = image_file
        self.file_info = "string"
        self.ocr_engine = "TESSERACT"
        self.table_detection_engine = "DEPS_DETECTOR"
        self.language = "eng"
        self.area = {
            "y": 0,
            "x": 0,
            "w": 0,
            "h": 0
        }
        self.transformations = {"rotation": 90}
        self.table = table


@pytest.fixture(scope="function")
def tables_service_request_data(table, table_image_file):
    return RequestData(table=table, image_file=table_image_file)
