from fastapi import APIRouter, Body, Depends, HTTPException

from app.api.dependencies import get_db
from app.security.schemas import ExecutionRequest, ExecutionResponse, ValidationRequest, ValidationResponse
from app.security.service import execute_sql, validate_sql

router = APIRouter(prefix="/security", tags=["validation et sécurité"])


@router.post(
    "/validate",
    response_model=ValidationResponse,
    summary="Valider une requête SQL avant exécution",
)
async def validate_endpoint(
    request: ValidationRequest = Body(...),
) -> ValidationResponse:
    """Vérifie la syntaxe, le caractère lecture seule, les limites et les tables/colonnes autorisées."""
    return validate_sql(request)


@router.post(
    "/execute",
    response_model=ExecutionResponse,
    summary="Exécuter une requête SQL validée",
)
async def execute_endpoint(
    request: ExecutionRequest = Body(...),
    db=Depends(get_db),
) -> ExecutionResponse:
    """Exécute une requête SQL après validation complète (lecture seule, limites, journalisation)."""
    return execute_sql(request, db)