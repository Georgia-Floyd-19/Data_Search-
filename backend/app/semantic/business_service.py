import json
from typing import Any, Dict, List, Optional

import yaml
from sqlalchemy.orm import Session

from app.semantic.business_models import (
    BusinessColumnDescription,
    BusinessConcept,
    BusinessIndicator,
    BusinessTableDescription,
)
from app.semantic.models import DictionaryVersion
from app.semantic.business_schemas import (
    BusinessColumnDescriptionCreate,
    BusinessConceptCreate,
    BusinessIndicatorCreate,
    BusinessTableDescriptionCreate,
    DictionaryVersionResponse,
    SemanticDictionaryExport,
)
from app.semantic.models import TechnicalColumn, TechnicalTable


class SemanticDictionaryService:
    """Service du dictionnaire sémantique métier.

    Gère l'enrichissement métier des tables/colonnes, les concepts,
    les indicateurs, l'import/export YAML et le versioning.
    """

    def __init__(self, db_session: Session):
        self.db = db_session
        self._version_counter: Dict[str, int] = {}

    # ------------------------------------------------------------------
    # Enrichissement métier des tables
    # ------------------------------------------------------------------
    def enrich_table(
        self, table_create: BusinessTableDescriptionCreate
    ) -> BusinessTableDescription:
        existing = (
            self.db.query(BusinessTableDescription)
            .filter(
                BusinessTableDescription.technical_table_id
                == table_create.technical_table_id
            )
            .first()
        )
        if existing:
            for key, value in table_create.model_dump(exclude={"id"}).items():
                setattr(existing, key, value)
            self.db.commit()
            self.db.refresh(existing)
            self._bump_version(existing.technical_table_id, "table_enrichie")
            return existing

        db_obj = BusinessTableDescription(**table_create.model_dump())
        self.db.add(db_obj)
        self.db.commit()
        self.db.refresh(db_obj)
        self._bump_version(db_obj.technical_table_id, "table_creee")
        return db_obj

    def get_table_description(
        self, technical_table_id: int
    ) -> Optional[BusinessTableDescription]:
        return (
            self.db.query(BusinessTableDescription)
            .filter(
                BusinessTableDescription.technical_table_id == technical_table_id
            )
            .first()
        )

    # ------------------------------------------------------------------
    # Enrichissement métier des colonnes
    # ------------------------------------------------------------------
    def enrich_column(
        self, column_create: BusinessColumnDescriptionCreate
    ) -> BusinessColumnDescription:
        existing = (
            self.db.query(BusinessColumnDescription)
            .filter(
                BusinessColumnDescription.technical_column_id
                == column_create.technical_column_id
            )
            .first()
        )
        if existing:
            for key, value in column_create.model_dump(exclude={"id"}).items():
                setattr(existing, key, value)
            self.db.commit()
            self.db.refresh(existing)
            self._bump_version(
                existing.technical_column_id, "colonne_enrichie"
            )
            return existing

        db_obj = BusinessColumnDescription(**column_create.model_dump())
        self.db.add(db_obj)
        self.db.commit()
        self.db.refresh(db_obj)
        self._bump_version(db_obj.technical_column_id, "colonne_creee")
        return db_obj

    def get_column_description(
        self, technical_column_id: int
    ) -> Optional[BusinessColumnDescription]:
        return (
            self.db.query(BusinessColumnDescription)
            .filter(
                BusinessColumnDescription.technical_column_id
                == technical_column_id
            )
            .first()
        )

    # ------------------------------------------------------------------
    # Concepts métier
    # ------------------------------------------------------------------
    def create_concept(self, concept: BusinessConceptCreate) -> BusinessConcept:
        db_obj = BusinessConcept(**concept.model_dump())
        self.db.add(db_obj)
        self.db.commit()
        self.db.refresh(db_obj)
        self._bump_version(concept.source_id, f"concept_cree:{concept.nom}")
        return db_obj

    def list_concepts(self, source_id: str) -> List[BusinessConcept]:
        return (
            self.db.query(BusinessConcept)
            .filter(BusinessConcept.source_id == source_id)
            .all()
        )

    def get_concept(self, concept_id: int) -> Optional[BusinessConcept]:
        return self.db.query(BusinessConcept).filter(BusinessConcept.id == concept_id).first()

    def update_concept(
        self, concept_id: int, concept: BusinessConceptCreate
    ) -> Optional[BusinessConcept]:
        db_obj = self.get_concept(concept_id)
        if not db_obj:
            return None
        for key, value in concept.model_dump(exclude={"id"}).items():
            setattr(db_obj, key, value)
        self.db.commit()
        self.db.refresh(db_obj)
        self._bump_version(db_obj.source_id, f"concept_modifie:{concept.nom}")
        return db_obj

    def delete_concept(self, concept_id: int) -> bool:
        db_obj = self.get_concept(concept_id)
        if not db_obj:
            return False
        source_id = db_obj.source_id
        self.db.delete(db_obj)
        self.db.commit()
        self._bump_version(source_id, f"concept_supprime:{concept_id}")
        return True

    # ------------------------------------------------------------------
    # Indicateurs métier
    # ------------------------------------------------------------------
    def create_indicator(self, indicator: BusinessIndicatorCreate) -> BusinessIndicator:
        db_obj = BusinessIndicator(**indicator.model_dump())
        self.db.add(db_obj)
        self.db.commit()
        self.db.refresh(db_obj)
        self._bump_version(indicator.source_id, f"indicateur_cree:{indicator.nom}")
        return db_obj

    def list_indicators(self, source_id: str) -> List[BusinessIndicator]:
        return (
            self.db.query(BusinessIndicator)
            .filter(BusinessIndicator.source_id == source_id)
            .all()
        )

    def get_indicator(self, indicator_id: int) -> Optional[BusinessIndicator]:
        return (
            self.db.query(BusinessIndicator)
            .filter(BusinessIndicator.id == indicator_id)
            .first()
        )

    def update_indicator(
        self, indicator_id: int, indicator: BusinessIndicatorCreate
    ) -> Optional[BusinessIndicator]:
        db_obj = self.get_indicator(indicator_id)
        if not db_obj:
            return None
        for key, value in indicator.model_dump(exclude={"id"}).items():
            setattr(db_obj, key, value)
        self.db.commit()
        self.db.refresh(db_obj)
        self._bump_version(db_obj.source_id, f"indicateur_modifie:{indicator.nom}")
        return db_obj

    def delete_indicator(self, indicator_id: int) -> bool:
        db_obj = self.get_indicator(indicator_id)
        if not db_obj:
            return False
        source_id = db_obj.source_id
        self.db.delete(db_obj)
        self.db.commit()
        self._bump_version(source_id, f"indicateur_supprime:{indicator_id}")
        return True

    # ------------------------------------------------------------------
    # Export / Import YAML
    # ------------------------------------------------------------------
    def export_to_yaml(self, source_id: str) -> str:
        """Exporte le dictionnaire sémantique complet d'une source au format YAML."""

        tables: List[Dict[str, Any]] = []
        technical_tables = (
            self.db.query(TechnicalTable)
            .filter(TechnicalTable.source_id == source_id)
            .all()
        )

        for tt in technical_tables:
            biz_table = (
                self.db.query(BusinessTableDescription)
                .filter(
                    BusinessTableDescription.technical_table_id == tt.id
                )
                .first()
            )
            columns: List[Dict[str, Any]] = []
            for tc in tt.columns:
                biz_col = (
                    self.db.query(BusinessColumnDescription)
                    .filter(
                        BusinessColumnDescription.technical_column_id == tc.id
                    )
                    .first()
                )
                columns.append(
                    {
                        "nom_technique": tc.name,
                        "type_donnee": tc.data_type,
                        "description_metier": biz_col.description_metier
                        if biz_col
                        else None,
                        "synonymes": biz_col.synonymes.split(",")
                        if biz_col and biz_col.synonymes
                        else [],
                        "type_semantique": biz_col.type_semantique if biz_col else None,
                        "valeurs_possibles": biz_col.valeurs_possibles.split(",")
                        if biz_col and biz_col.valeurs_possibles
                        else [],
                        "sensibilite": biz_col.sensibilite if biz_col else False,
                        "autorise_dans_requetes": (
                            biz_col.autorise_dans_requetes if biz_col else True
                        ),
                        "statut_validation": (
                            biz_col.statut_validation if biz_col else False
                        ),
                    }
                )
            tables.append(
                {
                    "nom_technique": tt.name,
                    "nom_metier": biz_table.name_metier if biz_table else tt.name,
                    "description": biz_table.description if biz_table else None,
                    "synonymes": biz_table.synonymes.split(",")
                    if biz_table and biz_table.synonymes
                    else [],
                    "statut": "validé" if (biz_table and biz_table.statut_validation) else "brouillon",
                    "concepts": [
                        {
                            "nom": c.nom,
                            "regle": c.regle_calcul,
                        }
                        for c in self.list_concepts(source_id)
                        if tt.name in (c.tables_associees or "")
                    ],
                    "indicateurs": [
                        {
                            "nom": i.nom,
                            "formule": i.formule,
                        }
                        for i in self.list_indicators(source_id)
                        if tt.name in (i.tables_necessaires or "")
                    ],
                    "colonnes": columns,
                }
            )

        concepts = [
            {
                "nom": c.nom,
                "description": c.description,
                "regle": c.regle_calcul,
            }
            for c in self.list_concepts(source_id)
        ]
        indicateurs = [
            {
                "nom": i.nom,
                "definition": i.definition,
                "formule": i.formule,
            }
            for i in self.list_indicators(source_id)
        ]

        export = SemanticDictionaryExport(
            source_id=source_id,
            tables=tables,
            concepts=concepts,
            indicateurs=indicateurs,
            version=self._get_current_version(source_id),
        )

        return yaml.dump(export.model_dump(), allow_unicode=True, sort_keys=False)

    def import_from_yaml(self, source_id: str, yaml_content: str) -> Dict[str, Any]:
        """Importe un dictionnaire sémantique depuis un contenu YAML."""
        data = yaml.safe_load(yaml_content)

        imported_tables = 0
        imported_concepts = 0
        imported_indicateurs = 0

        for table_data in data.get("tables", []):
            # Recherche ou création de la table technique
            tt = (
                self.db.query(TechnicalTable)
                .filter(
                    TechnicalTable.source_id == source_id,
                    TechnicalTable.name == table_data["nom_technique"],
                )
                .first()
            )
            if not tt:
                tt = TechnicalTable(
                    source_id=source_id,
                    name=table_data["nom_technique"],
                    schema_name="public",
                    description=table_data.get("description"),
                )
                self.db.add(tt)
                self.db.flush()

            # Enrichissement métier de la table
            biz_table = BusinessTableDescription(
                technical_table_id=tt.id,
                name_metier=table_data.get("nom_metier", table_data["nom_technique"]),
                description=table_data.get("description"),
                synonymes=",".join(table_data.get("synonymes", [])),
                statut_validation=table_data.get("statut") == "validé",
            )
            self.db.add(biz_table)
            self.db.flush()

            for col_data in table_data.get("colonnes", []):
                tc = (
                    self.db.query(TechnicalColumn)
                    .filter(
                        TechnicalColumn.table_id == tt.id,
                        TechnicalColumn.name == col_data["nom_technique"],
                    )
                    .first()
                )
                if not tc:
                    tc = TechnicalColumn(
                        table_id=tt.id,
                        name=col_data["nom_technique"],
                        data_type=col_data.get("type_donnee", "varchar"),
                        is_nullable=True,
                    )
                    self.db.add(tc)
                    self.db.flush()

                biz_col = BusinessColumnDescription(
                    technical_column_id=tc.id,
                    description_metier=col_data.get("description_metier"),
                    synonymes=",".join(col_data.get("synonymes", [])),
                    type_semantique=col_data.get("type_semantique"),
                    valeurs_possibles=",".join(col_data.get("valeurs_possibles", [])),
                    sensibilite=col_data.get("sensibilite", False),
                    autorise_dans_requetes=col_data.get(
                        "autorise_dans_requetes", True
                    ),
                    statut_validation=col_data.get("statut_validation", False),
                )
                self.db.add(biz_col)
                imported_tables += 1

        for concept_data in data.get("concepts", []):
            concept = BusinessConcept(
                source_id=source_id,
                nom=concept_data["nom"],
                description=concept_data.get("description"),
                regle_calcul=concept_data.get("regle"),
            )
            self.db.add(concept)
            imported_concepts += 1

        for indicator_data in data.get("indicateurs", []):
            indicator = BusinessIndicator(
                source_id=source_id,
                nom=indicator_data["nom"],
                definition=indicator_data.get("definition"),
                formule=indicator_data.get("formule"),
            )
            self.db.add(indicator)
            imported_indicateurs += 1

        self.db.commit()
        self._bump_version(source_id, "import_yaml")

        return {
            "source_id": source_id,
            "tables_importees": imported_tables,
            "concepts_importes": imported_concepts,
            "indicateurs_importes": imported_indicateurs,
            "version": self._get_current_version(source_id),
        }

    # ------------------------------------------------------------------
    # Versions
    # ------------------------------------------------------------------
    def list_versions(self, source_id: str) -> List[DictionaryVersionResponse]:
        return (
            self.db.query(DictionaryVersion)
            .filter(DictionaryVersion.source_id == source_id)
            .order_by(DictionaryVersion.version_number.desc())
            .all()
        )

    def _bump_version(self, source_id: str, summary: str) -> None:
        current = self._version_counter.get(source_id, 0) + 1
        self._version_counter[source_id] = current

        version = DictionaryVersion(
            source_id=source_id,
            version_number=current,
            change_summary=summary,
            elements_modifies=[summary],
        )
        self.db.add(version)
        self.db.flush()

    def _get_current_version(self, source_id: str) -> int:
        return self._version_counter.get(source_id, 0)