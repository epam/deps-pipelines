from typing import List

from pydantic import BaseModel, ConfigDict, Field


class SourceTableCoordinatesModel(BaseModel):
    page: int
    cell_range: List[List[int]]


class CellCoordinatesSchema(BaseModel):
    column: int = Field(..., ge=0)
    row: int = Field(..., ge=0)
    column_span: int = Field(..., ge=1, alias="colspan")
    row_span: int = Field(..., ge=1, alias="rowspan")
    page: int = Field(1, ge=1)
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class CellSchema(BaseModel):
    value: str | None = None
    coordinates: CellCoordinatesSchema
    confidence: float = Field(1.0, ge=0.0, le=1.0)


class RowSchema(BaseModel):
    y: float = Field(..., ge=0.0, le=1.0)


class ColumnSchema(BaseModel):
    x: float = Field(..., ge=0.0, le=1.0)


class RelativeAreaSchema(BaseModel):
    top: float = Field(..., ge=0.0, le=1.0, alias="y")
    left: float = Field(..., ge=0.0, le=1.0, alias="x")
    width: float = Field(..., ge=0.0, le=1.0, alias="w")
    height: float = Field(..., ge=0.0, le=1.0, alias="h")
    page: int = Field(1, ge=1)
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class TableSchema(BaseModel):
    cells: List[CellSchema]
    rows: List[RowSchema]
    columns: List[ColumnSchema]
    coordinates: RelativeAreaSchema | None
