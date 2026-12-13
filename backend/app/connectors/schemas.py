from typing import Any, List, Optional

from pydantic import BaseModel


class ConnectionConfig(BaseModel):
    """Configuration de connexion à une base PostgreSQL externe."""

    host: str
    port: int = 5432
    database: str
    user: str
    password: str
    schema: Optional[str] = "public"


class ConnectionTestResponse(BaseModel):
    """Réponse du test de connexion."""

    valid: bool
    message: Optional[str] = None
    error: Optional[str] = None
    version: Optional[str] = None


class ColumnInfo(BaseModel):
    """Information sur une colonne."""

    name: str
    type: str
    nullable: bool = True
    default: Optional[str] = None


class TableInfo(BaseModel):
    """Information sur une table."""

    name: str
    schema: str
    columns: List[ColumnInfo]
    primary_keys: List[str]
    foreign_keys: List[Any]


class RelationInfo(BaseModel):
    """Relation entre deux tables (clé étrangère)."""

    source_table: str
    source_column: Optional[str]
    target_table: str
    target_column: Optional[str]


class SchemaInspectionResponse(BaseModel):
    """Réponse d'inspection de schéma."""

    schema: str
    tables: List[TableInfo]
    relations: List[RelationInfo]