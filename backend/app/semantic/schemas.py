from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict

from app.connectors.schemas import ConnectionConfig


class TechnicalColumnBase(BaseModel):
    name: str
    data_type: str
    is_nullable: bool = True
    column_default: Optional[str] = None
    is_primary_key: bool = False
    is_foreign_key: bool = False
    description: Optional[str] = None
    is_validated: bool = False


class TechnicalColumnCreate(TechnicalColumnBase):
    pass


class TechnicalColumnResponse(TechnicalColumnBase):
    id: int
    table_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TechnicalTableBase(BaseModel):
    name: str
    schema_name: str = "public"
    description: Optional[str] = None
    is_validated: bool = False


class TechnicalTableCreate(TechnicalTableBase):
    source_id: str
    columns: List[TechnicalColumnCreate] = []
    relationships: List[Dict[str, Any]] = []


class TechnicalTableResponse(TechnicalTableBase):
    id: int
    source_id: str
    columns: List[TechnicalColumnResponse] = []
    relationships: List[Dict[str, Any]] = []
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DictionaryGenerationRequest(BaseModel):
    source_id: str
    schema_name: str = "public"
    connection: ConnectionConfig


class DictionaryGenerationResponse(BaseModel):
    source_id: str
    schema_name: str
    tables_count: int
    columns_count: int
    relationships_count: int
    tables: List[TechnicalTableResponse]