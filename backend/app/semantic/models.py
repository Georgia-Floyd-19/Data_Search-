from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.core.database import Base


class TechnicalTable(Base):
    """Dictionnaire technique : description d'une table découverte."""

    __tablename__ = "technical_tables"

    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(String, nullable=False, index=True)
    name = Column(String, nullable=False)
    schema_name = Column(String, nullable=False, default="public")
    description = Column(Text, nullable=True)
    is_validated = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    columns = relationship(
        "TechnicalColumn", back_populates="table", cascade="all, delete-orphan"
    )
    relationships = relationship(
        "TechnicalRelationship", back_populates="source_table", cascade="all, delete-orphan"
    )


class TechnicalColumn(Base):
    """Dictionnaire technique : description d'une colonne."""

    __tablename__ = "technical_columns"

    id = Column(Integer, primary_key=True, index=True)
    table_id = Column(Integer, ForeignKey("technical_tables.id"), nullable=False)
    name = Column(String, nullable=False)
    data_type = Column(String, nullable=False)
    is_nullable = Column(Boolean, default=True)
    column_default = Column(Text, nullable=True)
    is_primary_key = Column(Boolean, default=False)
    is_foreign_key = Column(Boolean, default=False)
    description = Column(Text, nullable=True)
    is_validated = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    table = relationship("TechnicalTable", back_populates="columns")


class TechnicalRelationship(Base):
    """Dictionnaire technique : relation entre deux tables (clé étrangère)."""

    __tablename__ = "technical_relationships"

    id = Column(Integer, primary_key=True, index=True)
    source_table_id = Column(
        Integer, ForeignKey("technical_tables.id"), nullable=False
    )
    source_column = Column(String, nullable=False)
    target_table = Column(String, nullable=False)
    target_column = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    source_table = relationship(
        "TechnicalTable", back_populates="relationships", foreign_keys=[source_table_id]
    )


class DictionaryVersion(Base):
    """Historique des versions du dictionnaire sémantique."""

    __tablename__ = "dictionary_versions"

    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(String, nullable=False, index=True)
    version_number = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(String, nullable=True)
    change_summary = Column(Text, nullable=True)