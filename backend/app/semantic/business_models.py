from datetime import datetime
from typing import Any, List, Optional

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


class BusinessTableDescription(Base):
    """Description métier d'une table (niveau sémantique)."""

    __tablename__ = "business_table_descriptions"

    id = Column(Integer, primary_key=True, index=True)
    technical_table_id = Column(
        Integer, ForeignKey("technical_tables.id"), nullable=False, unique=True
    )
    name_metier = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    synonymes = Column(Text, nullable=True)  # JSON sérialisé en texte
    role_dans_systeme = Column(String, nullable=True)
    statut_validation = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    technical_table = relationship("TechnicalTable", foreign_keys=[technical_table_id])


class BusinessColumnDescription(Base):
    """Description métier d'une colonne (niveau sémantique)."""

    __tablename__ = "business_column_descriptions"

    id = Column(Integer, primary_key=True, index=True)
    technical_column_id = Column(
        Integer, ForeignKey("technical_columns.id"), nullable=False, unique=True
    )
    description_metier = Column(Text, nullable=True)
    synonymes = Column(Text, nullable=True)  # JSON sérialisé en texte
    type_semantique = Column(String, nullable=True)
    valeurs_possibles = Column(Text, nullable=True)  # JSON sérialisé en texte
    sensibilite = Column(Boolean, default=False)
    autorise_dans_requetes = Column(Boolean, default=True)
    statut_validation = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    technical_column = relationship(
        "TechnicalColumn", foreign_keys=[technical_column_id]
    )


class BusinessConcept(Base):
    """Concept métier associé à une ou plusieurs tables/colonnes."""

    __tablename__ = "business_concepts"

    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(String, nullable=False, index=True)
    nom = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    regle_calcul = Column(Text, nullable=True)
    tables_associees = Column(Text, nullable=True)  # JSON sérialisé
    colonnes_associees = Column(Text, nullable=True)  # JSON sérialisé
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class BusinessIndicator(Base):
    """Indicateur métier réutilisable avec formule de calcul."""

    __tablename__ = "business_indicators"

    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(String, nullable=False, index=True)
    nom = Column(String, nullable=False)
    definition = Column(Text, nullable=True)
    formule = Column(Text, nullable=True)
    tables_necessaires = Column(Text, nullable=True)  # JSON sérialisé
    filtres_applicables = Column(Text, nullable=True)  # JSON sérialisé
    regles_agregation = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class DictionaryVersion(Base):
    """Historique des versions du dictionnaire sémantique (étendu)."""

    __tablename__ = "dictionary_versions"

    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(String, nullable=False, index=True)
    version_number = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(String, nullable=True)
    change_summary = Column(Text, nullable=True)
    elements_modifies = Column(Text, nullable=True)  # JSON sérialisé