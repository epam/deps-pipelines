"""
The script defines a new field entities using pydantic for data parsing and data validation.
"""

from typing import Any, Dict, List, NewType, TypeVar

from pydantic import BaseModel, ConfigDict, Field, ValidationInfo, field_validator

from deps_core.domain.entities.constants import CharTypeEnum, FieldTypeEnum

__author__ = "Marimuthu Eswaran"
__credits__ = "Pavel Kiadrynski"

FieldCode = NewType("FieldCode", str)
DocumentTypeCode = NewType("DocumentTypeCode", str)

DataT = TypeVar("DataT")
T = TypeVar("T")


class StringFieldMetaEntity(BaseModel):
    char_type: CharTypeEnum = Field(alias="charType")
    char_whitelist: str | None = Field(None, alias="charWhitelist")
    char_blacklist: str | None = Field(None, alias="charBlacklist")
    model_config = ConfigDict(populate_by_name=True)


class EnumFieldMetaEntity(BaseModel):
    options: List[str]


def create_meta_object(
    meta_type: FieldTypeEnum, meta_dict: Dict[str, Any] | None = None
) -> Any | None:
    if meta_dict is None:
        return None
    elif meta_type is FieldTypeEnum.STRING:
        return StringFieldMetaEntity(**meta_dict)
    elif meta_type is FieldTypeEnum.ENUM:
        return EnumFieldMetaEntity(**meta_dict)
    elif meta_type is FieldTypeEnum.LIST:
        return ListFieldMetaEntity(**meta_dict)
    elif meta_type is FieldTypeEnum.DICT:
        return DictFieldMetaEntity(**meta_dict)
    elif meta_type is FieldTypeEnum.TABLE:
        return TableFieldMetaEntity(**meta_dict)
    else:
        return None


class ListFieldMetaEntity(BaseModel):
    base_type: FieldTypeEnum = Field(alias="baseType")
    base_type_meta: Any | None = Field(alias="baseTypeMeta", validate_default=True)
    model_config = ConfigDict(populate_by_name=True)

    @field_validator("base_type_meta", mode="before")
    @classmethod
    def set_base_type_meta(
        cls, base_type_meta: Any | None, info: ValidationInfo
    ) -> Any | None:
        base_type = info.data.get("baseType", info.data.get("base_type", None))
        if not base_type:
            raise ValueError("ListField metadata not found")
        return create_meta_object(FieldTypeEnum(base_type), base_type_meta)


class DictFieldMetaEntity(BaseModel):
    key_type: FieldTypeEnum = Field(alias="keyType")
    value_type: FieldTypeEnum = Field(alias="valueType")
    key_meta: Any | None = Field(alias="keyMeta", validate_default=True)
    value_meta: Any | None = Field(alias="valueMeta", validate_default=True)
    model_config = ConfigDict(populate_by_name=True)

    @field_validator("key_meta", mode="before")
    @classmethod
    def set_key_meta(cls, key_meta: Any | None, info: ValidationInfo) -> Any | None:
        key_type = info.data.get("keyType", info.data.get("key_type", None))
        if not key_type:
            raise ValueError("Dict key metadata not found")
        return create_meta_object(FieldTypeEnum(key_type), key_meta)

    @field_validator("value_meta", mode="before")
    @classmethod
    def set_value_meta(cls, value_meta: Any | None, info: ValidationInfo) -> Any | None:
        value_type = info.data.get("valueType", info.data.get("value_type", None))
        if not value_type:
            raise ValueError("Dict value metadata not found")
        return create_meta_object(FieldTypeEnum(value_type), value_meta)


class TableColumnEntity(BaseModel):
    title: str
    column_type: FieldTypeEnum = Field(alias="columnType")
    column_meta: Any | None = Field(alias="columnMeta", validate_default=True)
    model_config = ConfigDict(populate_by_name=True)

    @field_validator("column_meta", mode="before")
    @classmethod
    def set_column_meta(
        cls, column_meta: Any | None, info: ValidationInfo
    ) -> Any | None:
        column_type = info.data.get("columnType", info.data.get("column_type", None))
        if not column_type:
            raise ValueError("Table column metadata not found")
        return create_meta_object(FieldTypeEnum(column_type), column_meta)


class TableFieldMetaEntity(BaseModel):
    columns: List[TableColumnEntity]


FieldMeta = (
    DictFieldMetaEntity
    | EnumFieldMetaEntity
    | ListFieldMetaEntity
    | StringFieldMetaEntity
    | TableFieldMetaEntity
)


class FieldEntity(BaseModel):
    code: FieldCode
    document_type_code: DocumentTypeCode = Field(alias="documentTypeCode")
    name: str
    field_type: FieldTypeEnum = Field(alias="fieldType")
    required: bool = False
    field_meta: FieldMeta | None = Field(None, alias="fieldMeta")
    order: int | None = 0
    model_config = ConfigDict(populate_by_name=True)


class FieldEntityList(BaseModel):
    field_entities: List[FieldEntity]
