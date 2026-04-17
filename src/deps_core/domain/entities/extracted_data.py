"""
The script defines a new field entities for extracted data.
"""

from typing import Any, Generic, List

from pydantic import BaseModel

from deps_core.domain.entities.constants import TABLE_SECTION_NAME, FieldTypeEnum
from deps_core.domain.entities.field import DataT, FieldCode, T
from deps_core.domain.exceptions import FieldNotFoundError

__author__ = "Marimuthu Eswaran"
__credits__ = "Pavel Kiadrynski"


class BboxEntity(BaseModel):
    top: float
    left: float
    width: float
    height: float


class FieldDataEntity(BaseModel):
    value: Any
    page: int | None = None
    coordinates: List[BboxEntity] | None = None
    confidence: float | None = None


class DictFieldDataEntity(BaseModel):
    key: FieldDataEntity | None
    value: FieldDataEntity | None


class ExtractedDataFieldEntity(BaseModel, Generic[DataT, T]):
    code: FieldCode
    name: str
    field_type: str
    data: T
    is_modified: bool = False
    modified_by: str | None = None
    score: float | None = None
    required: bool = False
    order: int = -1
    field_meta: DataT | None = None
    is_in_golden_data: bool = False
    errors: List[str] | None = None
    warnings: List[str] | None = None
    confidence: float | None = None

    @property
    def value(self):
        if isinstance(self.data, FieldDataEntity):
            return self.data.value
        if isinstance(self.data, list):
            if self.data and isinstance(self.data[0], DictFieldDataEntity):
                return {data_.key.value: data_.value.value for data_ in self.data}
            if self.data and isinstance(self.data[0], FieldDataEntity):
                return [data_.value for data_ in self.data]
        return None

    @property
    def coordinates(self):
        if isinstance(self.data, FieldDataEntity):
            return self.data.coordinates
        if isinstance(self.data, list):
            if self.data and isinstance(self.data[0], DictFieldDataEntity):
                return [
                    (data_.key.coordinates, data_.value.coordinates)
                    for data_ in self.data
                ]
        # elif: List[FieldDataEntity]
        return [data_.coordinates for data_ in self.data]


class TableCell(BaseModel):
    column: int
    row: int
    value: str | None
    column_span: int
    row_span: int
    confidence: float | None = None


class TableRow(BaseModel):
    y: float


class TableColumn(BaseModel):
    x: float


class ExtractedDataTableFieldEntity(BaseModel):
    coordinates: BboxEntity
    columns: List[TableColumn]
    rows: List[TableRow]
    cells: List[TableCell]
    page: int
    code: str
    field_type: FieldTypeEnum = FieldTypeEnum.TABLE


class ExtractedDataSectionEntity(BaseModel):
    name: str
    title: str
    fields: List[ExtractedDataFieldEntity | ExtractedDataTableFieldEntity]


class ExtractedDataEntity(BaseModel):
    sections: List[ExtractedDataSectionEntity]

    @property
    def extracted_fields(self) -> List[ExtractedDataFieldEntity]:
        temp_fields: List[ExtractedDataFieldEntity] = []
        for section in self.sections:
            for field_ in section.fields:
                if isinstance(field_, ExtractedDataFieldEntity):
                    temp_fields.append(field_)
        return temp_fields

    @property
    def table_sections(self):
        sections = []
        for section in self.sections:
            if section.name.startswith(TABLE_SECTION_NAME):
                sections.append(section)
        return sections

    @property
    def table_fields(self) -> List[ExtractedDataTableFieldEntity]:
        fields_: List[ExtractedDataTableFieldEntity] = []
        for section in self.sections:
            for field_ in section.fields:
                if isinstance(field_, ExtractedDataTableFieldEntity):
                    fields_.append(field_)
        return fields_

    def update_field_data_by_code(
        self, field_code: FieldCode, field_data_entity: FieldDataEntity
    ):
        field_entity = self.get_field_by_code(field_code=field_code)
        if isinstance(field_entity.data, FieldDataEntity):
            field_entity.data.value = field_data_entity.value
            if field_data_entity.coordinates:
                field_entity.data.coordinates = field_data_entity.coordinates
            if field_data_entity.page:
                field_entity.data.page = field_data_entity.page

    def get_field_by_code(self, field_code: FieldCode) -> ExtractedDataFieldEntity:
        for field_entity in self.extracted_fields:
            if field_entity.code == field_code:
                return field_entity
        raise FieldNotFoundError(f"Field {field_code} not found")


DEFAULT_FIELD_TYPE_VALUE = {
    FieldTypeEnum.CHECKBOX: FieldDataEntity(value=False),
    FieldTypeEnum.LIST: [],  # type: ignore
    FieldTypeEnum.DICT: [],  # type: ignore
    FieldTypeEnum.TABLE: [],  # type: ignore
}
