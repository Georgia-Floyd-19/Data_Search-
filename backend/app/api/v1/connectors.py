from typing import Any, Dict

from fastapi import APIRouter, Body, HTTPException

from app.connectors.manager import connector_manager
from app.connectors.postgres import PostgreSQLConnector
from app.connectors.schemas import (
    ConnectionConfig,
    ConnectionTestResponse,
    SchemaInspectionResponse,
)

router = APIRouter(prefix="/connectors", tags=["connecteurs"])


@router.post("/test", response_model=ConnectionTestResponse, summary="Tester une connexion PostgreSQL")
async def test_connection(config: ConnectionConfig = Body(...)) -> ConnectionTestResponse:
    """Vérifie que les identifiants permettent de se connecter à la base PostgreSQL."""
    connector = PostgreSQLConnector()
    try:
        success = connector.connect(config.model_dump())
        if not success:
            return ConnectionTestResponse(
                valid=False,
                message="Échec de la connexion",
                error="Impossible d'établir la connexion",
            )
        result = connector.test_connection()
        return ConnectionTestResponse(**result)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=str(exc))
    finally:
        connector.disconnect()


@router.post(
    "/inspect",
    response_model=SchemaInspectionResponse,
    summary="Inspecter le schéma d'une base PostgreSQL",
)
async def inspect_schema(config: ConnectionConfig = Body(...)) -> SchemaInspectionResponse:
    """Récupère automatiquement la structure de la base (tables, colonnes, relations)."""
    connector = PostgreSQLConnector()
    try:
        success = connector.connect(config.model_dump())
        if not success:
            raise HTTPException(status_code=400, detail="Impossible de se connecter à la base")
        schema_info = connector.inspect_schema()
        return SchemaInspectionResponse(**schema_info)
    except HTTPException:
        raise
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=str(exc))
    finally:
        connector.disconnect()


@router.post("/connect", summary="Enregistrer une connexion active")
async def register_connection(
    connection_id: str = Body(..., embed=True),
    config: ConnectionConfig = Body(...),
) -> Dict[str, Any]:
    """Stocke un connecteur actif en mémoire pour une réutilisation ultérieure."""
    connector = PostgreSQLConnector()
    success = connector.connect(config.model_dump())
    if not success:
        raise HTTPException(status_code=400, detail="Impossible de se connecter à la base")

    connector_manager.add_connector(connection_id, connector)
    return {
        "connection_id": connection_id,
        "status": "connecté",
        "host": config.host,
        "database": config.database,
    }


@router.delete("/connect/{connection_id}", summary="Fermer une connexion active")
async def close_connection(connection_id: str) -> Dict[str, str]:
    """Ferme et supprime un connecteur actif."""
    connector = connector_manager.get_connector(connection_id)
    if not connector:
        raise HTTPException(status_code=404, detail="Connexion introuvable")
    connector_manager.remove_connector(connection_id)
    return {"status": "déconnecté", "connection_id": connection_id}