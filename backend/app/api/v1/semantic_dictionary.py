from typing import Any, Dict, List

from fastapi import APIRouter, Body, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.semantic.business_schemas import (
    BusinessColumnDescriptionCreate,
    BusinessConceptCreate,
    BusinessIndicatorCreate,
    BusinessTableDescriptionCreate,
    DictionaryVersionResponse,
)
from app.semantic.business_service import SemanticDictionaryService

router = APIRouter(prefix="/semantic", tags=["dictionnaire sémantique"])


# ----------------------------------------------------------------------
# Enrichissement des tables
# ----------------------------------------------------------------------
@router.post(
    "/tables/{technical_table_id}/enrich",
    summary="Enrichir une table avec des informations métier",
)
async def enrich_table(
    technical_table_id: int,
    payload: BusinessTableDescriptionCreate = Body(...),
    db: Session = Depends(get_db),
) -> Any:
    service = SemanticDictionaryService(db)
    # On force l'ID technique depuis l'URL
    payload.technical_table_id = technical_table_id
    return service.enrich_table(payload)


@router.get(
    "/tables/{technical_table_id}",
    summary="Récupérer la description métier d'une table",
)
async def get_table_description(
    technical_table_id: int,
    db: Session = Depends(get_db),
) -> Any:
    service = SemanticDictionaryService(db)
    result = service.get_table_description(technical_table_id)
    if not result:
        raise HTTPException(status_code=404, detail="Table non trouvée")
    return result


# ----------------------------------------------------------------------
# Enrichissement des colonnes
# ----------------------------------------------------------------------
@router.post(
    "/columns/{technical_column_id}/enrich",
    summary="Enrichir une colonne avec des informations métier",
)
async def enrich_column(
    technical_column_id: int,
    payload: BusinessColumnDescriptionCreate = Body(...),
    db: Session = Depends(get_db),
) -> Any:
    service = SemanticDictionaryService(db)
    payload.technical_column_id = technical_column_id
    return service.enrich_column(payload)


@router.get(
    "/columns/{technical_column_id}",
    summary="Récupérer la description métier d'une colonne",
)
async def get_column_description(
    technical_column_id: int,
    db: Session = Depends(get_db),
) -> Any:
    service = SemanticDictionaryService(db)
    result = service.get_column_description(technical_column_id)
    if not result:
        raise HTTPException(status_code=404, detail="Colonne non trouvée")
    return result


# ----------------------------------------------------------------------
# Concepts métier
# ----------------------------------------------------------------------
@router.post("/concepts", summary="Créer un concept métier")
async def create_concept(
    concept: BusinessConceptCreate = Body(...),
    db: Session = Depends(get_db),
) -> Any:
    service = SemanticDictionaryService(db)
    return service.create_concept(concept)


@router.get("/concepts/{source_id}", summary="Lister les concepts métier d'une source")
async def list_concepts(
    source_id: str,
    db: Session = Depends(get_db),
) -> List[Any]:
    service = SemanticDictionaryService(db)
    return service.list_concepts(source_id)


@router.get("/concepts/{concept_id}", summary="Récupérer un concept métier")
async def get_concept(
    concept_id: int,
    db: Session = Depends(get_db),
) -> Any:
    service = SemanticDictionaryService(db)
    result = service.get_concept(concept_id)
    if not result:
        raise HTTPException(status_code=404, detail="Concept non trouvé")
    return result


@router.put("/concepts/{concept_id}", summary="Modifier un concept métier")
async def update_concept(
    concept_id: int,
    concept: BusinessConceptCreate = Body(...),
    db: Session = Depends(get_db),
) -> Any:
    service = SemanticDictionaryService(db)
    result = service.update_concept(concept_id, concept)
    if not result:
        raise HTTPException(status_code=404, detail="Concept non trouvé")
    return result


@router.delete("/concepts/{concept_id}", summary="Supprimer un concept métier")
async def delete_concept(
    concept_id: int,
    db: Session = Depends(get_db),
) -> Dict[str, str]:
    service = SemanticDictionaryService(db)
    success = service.delete_concept(concept_id)
    if not success:
        raise HTTPException(status_code=404, detail="Concept non trouvé")
    return {"status": "supprimé"}


# ----------------------------------------------------------------------
# Indicateurs métier
# ----------------------------------------------------------------------
@router.post("/indicators", summary="Créer un indicateur métier")
async def create_indicator(
    indicator: BusinessIndicatorCreate = Body(...),
    db: Session = Depends(get_db),
) -> Any:
    service = SemanticDictionaryService(db)
    return service.create_indicator(indicator)


@router.get(
    "/indicators/{source_id}", summary="Lister les indicateurs d'une source"
)
async def list_indicators(
    source_id: str,
    db: Session = Depends(get_db),
) -> List[Any]:
    service = SemanticDictionaryService(db)
    return service.list_indicators(source_id)


@router.get("/indicators/{indicator_id}", summary="Récupérer un indicateur")
async def get_indicator(
    indicator_id: int,
    db: Session = Depends(get_db),
) -> Any:
    service = SemanticDictionaryService(db)
    result = service.get_indicator(indicator_id)
    if not result:
        raise HTTPException(status_code=404, detail="Indicateur non trouvé")
    return result


@router.put("/indicators/{indicator_id}", summary="Modifier un indicateur")
async def update_indicator(
    indicator_id: int,
    indicator: BusinessIndicatorCreate = Body(...),
    db: Session = Depends(get_db),
) -> Any:
    service = SemanticDictionaryService(db)
    result = service.update_indicator(indicator_id, indicator)
    if not result:
        raise HTTPException(status_code=404, detail="Indicateur non trouvé")
    return result


@router.delete("/indicators/{indicator_id}", summary="Supprimer un indicateur")
async def delete_indicator(
    indicator_id: int,
    db: Session = Depends(get_db),
) -> Dict[str, str]:
    service = SemanticDictionaryService(db)
    success = service.delete_indicator(indicator_id)
    if not success:
        raise HTTPException(status_code=404, detail="Indicateur non trouvé")
    return {"status": "supprimé"}


# ----------------------------------------------------------------------
# Import / Export YAML
# ----------------------------------------------------------------------
@router.post("/export/{source_id}", summary="Exporter le dictionnaire en YAML")
async def export_yaml(
    source_id: str,
    db: Session = Depends(get_db),
) -> Dict[str, str]:
    service = SemanticDictionaryService(db)
    yaml_content = service.export_to_yaml(source_id)
    return {"source_id": source_id, "yaml": yaml_content}


@router.post("/import/{source_id}", summary="Importer un dictionnaire depuis YAML")
async def import_yaml(
    source_id: str,
    payload: Dict[str, Any] = Body(...),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    service = SemanticDictionaryService(db)
    yaml_content = payload.get("yaml", "")
    if not yaml_content:
        raise HTTPException(status_code=400, detail="Contenu YAML manquant")
    return service.import_from_yaml(source_id, yaml_content)


# ----------------------------------------------------------------------
# Versions
# ----------------------------------------------------------------------
@router.get(
    "/versions/{source_id}",
    response_model=List[DictionaryVersionResponse],
    summary="Lister les versions du dictionnaire",
)
async def list_versions(
    source_id: str,
    db: Session = Depends(get_db),
) -> List[DictionaryVersionResponse]:
    service = SemanticDictionaryService(db)
    return service.list_versions(source_id)