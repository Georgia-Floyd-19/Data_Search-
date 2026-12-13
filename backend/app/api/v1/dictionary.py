from typing import Any, Dict, List

from fastapi import APIRouter, Body, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.connectors.schemas import ConnectionConfig
from app.semantic.schemas import (
    DictionaryGenerationRequest,
    DictionaryGenerationResponse,
    TechnicalTableResponse,
)
from app.semantic.service import TechnicalDictionaryService

router = APIRouter(prefix="/dictionary", tags=["dictionnaire technique"])


@router.post(
    "/generate",
    response_model=DictionaryGenerationResponse,
    summary="Générer le dictionnaire technique depuis une base externe",
)
async def generate_technical_dictionary(
    request: DictionaryGenerationRequest = Body(...),
    db: Session = Depends(get_db),
) -> DictionaryGenerationResponse:
    """Génère le dictionnaire technique à partir du schéma d'une base PostgreSQL externe.

    Le corps de la requête doit contenir :
    - source_id : identifiant de la source de données
    - schema_name : schéma à inspecter (défaut: public)
    - connection : configuration de connexion (host, port, database, user, password)
    """
    service = TechnicalDictionaryService(db)

    # Construire la config de connexion depuis le corps de la requête
    connection_config = ConnectionConfig(
        host=request.connection.host,
        port=request.connection.port,
        database=request.connection.database,
        user=request.connection.user,
        password=request.connection.password,
        schema=request.schema_name,
    )

    result = service.generate_from_connection(connection_config, request.source_id)
    return DictionaryGenerationResponse(**result)


@router.get(
    "/{source_id}",
    response_model=List[TechnicalTableResponse],
    summary="Récupérer le dictionnaire technique d'une source",
)
async def get_technical_dictionary(
    source_id: str,
    db: Session = Depends(get_db),
) -> List[TechnicalTableResponse]:
    """Récupère le dictionnaire technique stocké pour une source donnée."""
    service = TechnicalDictionaryService(db)
    return service.get_dictionary(source_id)


@router.post(
    "/detect-changes",
    response_model=Dict[str, Any],
    summary="Détecter les changements de structure",
)
async def detect_structure_changes(
    source_id: str = Body(..., embed=True),
    connection: ConnectionConfig = Body(...),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Détecte les nouvelles tables et colonnes depuis la dernière génération."""
    service = TechnicalDictionaryService(db)
    return service.detect_structure_changes(connection, source_id)