from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict


class TranslationRequest(BaseModel):
    question: str
    source_id: str
    dictionary_context: Dict[str, Any] = {}


class TranslationResponse(BaseModel):
    sql: str
    explication: Optional[str] = None
    ambiguite: Optional[Dict[str, Any]] = None
    tables_utilisees: List[str] = []
    colonnes_utilisees: List[str] = []
    filtres_appliques: List[str] = []
    periods_interpretes: List[str] = []
    erreur_parsing: bool = False


class ExplanationRequest(BaseModel):
    question: str
    sql: str
    dictionary_context: Dict[str, Any] = {}


class ExplanationResponse(BaseModel):
    concepts_identifies: List[str] = []
    tables_selectionnees: List[str] = []
    relations_utilisees: List[str] = []
    filtres_appliques: List[str] = []
    periodes_interpretees: List[str] = []
    regles_calcul: List[str] = []
    hypotheses: List[str] = []
    resume: str = ""
    erreur_parsing: bool = False


class AmbiguityRequest(BaseModel):
    question: str
    dictionary_context: Dict[str, Any] = {}


class AmbiguityResponse(BaseModel):
    ambiguë: bool = False
    message: Optional[str] = None
    options: List[str] = []
    erreur_parsing: bool = False