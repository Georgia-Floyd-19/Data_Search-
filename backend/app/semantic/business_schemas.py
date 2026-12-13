from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict


class BusinessTableDescriptionBase(BaseModel):
    name_metier: str
    description: Optional[str] = None
    synonymes: List[str] = []
    role_dans_systeme: Optional[str] = None
    statut_validation: bool = False


class BusinessTableDescriptionCreate(BusinessTableDescriptionBase):
    technical_table_id: int


class BusinessTableDescriptionResponse(BusinessTableDescriptionBase):
    id: int
    technical_table_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BusinessColumnDescriptionBase(BaseModel):
    description_metier: Optional[str] = None
    synonymes: List[str] = []
    type_semantique: Optional[str] = None
    valeurs_possibles: List[str] = []
    sensibilite: bool = False
    autorise_dans_requetes: bool = True
    statut_validation: bool = False


class BusinessColumnDescriptionCreate(BusinessColumnDescriptionBase):
    technical_column_id: int


class BusinessColumnDescriptionResponse(BusinessColumnDescriptionBase):
    id: int
    technical_column_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BusinessConceptBase(BaseModel):
    nom: str
    description: Optional[str] = None
    regle_calcul: Optional[str] = None
    tables_associees: List[str] = []
    colonnes_associees: List[str] = []


class BusinessConceptCreate(BusinessConceptBase):
    source_id: str


class BusinessConceptResponse(BusinessConceptBase):
    id: int
    source_id: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BusinessIndicatorBase(BaseModel):
    nom: str
    definition: Optional[str] = None
    formule: Optional[str] = None
    tables_necessaires: List[str] = []
    filtres_applicables: List[str] = []
    regles_agregation: Optional[str] = None


class BusinessIndicatorCreate(BusinessIndicatorBase):
    source_id: str


class BusinessIndicatorResponse(BusinessIndicatorBase):
    id: int
    source_id: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DictionaryVersionResponse(BaseModel):
    id: int
    source_id: str
    version_number: int
    created_at: datetime
    created_by: Optional[str] = None
    change_summary: Optional[str] = None
    elements_modifies: Optional[List[str]] = None

    model_config = ConfigDict(from_attributes=True)


class SemanticDictionaryExport(BaseModel):
    source_id: str
    tables: List[Dict[str, Any]]
    concepts: List[Dict[str, Any]]
    indicateurs: List[Dict[str, Any]]
    version: int