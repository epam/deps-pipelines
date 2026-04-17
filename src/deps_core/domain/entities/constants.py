from enum import Enum


class CharTypeEnum(str, Enum):
    NUMERIC = "numeric"
    ALPHABETIC = "alphabetic"
    ALPHANUMERIC = "alphanumeric"
    BOOLEAN = "boolean"

    def __str__(self):
        return str(self.value)


class FieldTypeEnum(str, Enum):
    STRING = "string"
    NUMBER = "number"
    DATETIME = "datetime"
    DATE = "date"
    TIME = "time"
    ENUM = "enum"
    COORDINATES = "coordinates"
    CHECKBOX = "checkbox"
    LIST = "list"
    DICT = "dict"
    TABLE = "table"

    def __str__(self):
        return str(self.value)


TABLE_SECTION_NAME = "TableData"
