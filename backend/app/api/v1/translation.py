from typing import Any, Dict

from fastapi import APIRouter, Body, Depends, HTTPException

from app.api.dependencies import get_db
from app.query_engine.generator import SQLGenerator
from app.query_engine.schemas import (
    AmbiguityRequest,
    AmbiguityResponse,
    ExplanationRequest,
    ExplanationResponse,
    TranslationRequest,
    TranslationResponse,
)
from app.query_engine.explainer import QueryAmbiguityDetector, QueryExplainer
from app.semantic.business_service import SemanticDictionaryService
from app.semantic.models import TechnicalTable

router = APIRouter(prefix="/translation", tags=["traduction SQL"])


@router.post(
    "/translate",
    response_model=TranslationResponse,
    summary="Traduire une question en langage naturel en SQL",
)
async def translate_question(
    request: TranslationRequest = Body(...),
    db=Depends(get_db),
) -> TranslationResponse:
    """Traduit une question métier en SQL en utilisant le dictionnaire sémantique.

    Le dictionnaire_context doit contenir les tables, concepts et indicateurs pertinents.
    """
    generator = SQLGenerator()
    explainer = QueryExplainer()

    # 1. Détection d'ambiguïté
    detector = QueryAmbiguityDetector()
    ambiguity_result = detector.detect(request.question, request.dictionary_context)

    if ambiguity_result.get("ambiguë"):
        return TranslationResponse(
            sql="",
            explication="",
            ambiguite=ambiguity_result,
            tables_utilisees=[],
            colonnes_utilisees=[],
            filtres_appliques=[],
            periods_interpretes=[],
        )

    # 2. Génération SQL
    result = generator.generate(request.question, request.dictionary_context)

    # 3. Validation lecture seule
    sql = result.get("sql", "")
    if sql and not generator.validate_readonly(sql):
        raise HTTPException(
            status_code=400,
            detail="La requête générée contient des opérations non autorisées (lecture seule requise)",
        )

    # 4. Explication de la compréhension
    explanation = explainer.explain(request.question, sql, request.dictionary_context)

    return TranslationResponse(
        sql=sql,
        explication=result.get("explication", ""),
        ambiguite=None,
        tables_utilisees=result.get("tables_utilisees", []),
        colonnes_utilisees=result.get("colonnes_utilisees", []),
        filtres_appliques=result.get("filtres_appliques", []),
        periods_interpretes=result.get("periods_interpretes", []),
        erreur_parsing=result.get("erreur_parsing", False),
    )


@router.post(
    "/explain",
    response_model=ExplanationResponse,
    summary="Expliquer la compréhension d'une question et de son SQL",
)
async def explain_query(
    request: ExplanationRequest = Body(...),
) -> ExplanationResponse:
    """Retourne une explication structurée de la façon dont une question a été interprétée."""
    explainer = QueryExplainer()
    result = explainer.explain(request.question, request.sql, request.dictionary_context)

    return ExplanationResponse(
        concepts_identifies=result.get("concepts_identifies", []),
        tables_selectionnees=result.get("tables_selectionnees", []),
        relations_utilisees=result.get("relations_utilisees", []),
        filtres_appliques=result.get("filtres_appliques", []),
        periodes_interpretees=result.get("periodes_interpretees", []),
        regles_calcul=result.get("regles_calcul", []),
        hypotheses=result.get("hypotheses", []),
        resume=result.get("resume", ""),
        erreur_parsing=result.get("erreur_parsing", False),
    )


@router.post(
    "/detect-ambiguity",
    response_model=AmbiguityResponse,
    summary="Détecter si une question est ambigüe",
)
async def detect_ambiguity(
    request: AmbiguityRequest = Body(...),
) -> AmbiguityResponse:
    """Détermine si une question métier contient une ambiguïté nécessitant une clarification."""
    detector = QueryAmbiguityDetector()
    result = detector.detect(request.question, request.dictionary_context)

    return AmbiguityResponse(
        ambiguë=result.get("ambiguë", False),
        message=result.get("message"),
        options=result.get("options", []),
        erreur_parsing=result.get("erreur_parsing", False),
    )