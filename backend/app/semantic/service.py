from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app.connectors.postgres import PostgreSQLConnector
from app.connectors.schemas import ConnectionConfig
from app.semantic.models import (
    TechnicalColumn,
    TechnicalRelationship,
    TechnicalTable,
)
from app.semantic.schemas import TechnicalTableCreate


class TechnicalDictionaryService:
    """Service de génération du dictionnaire technique à partir d'une base externe."""

    def __init__(self, db_session: Session):
        self.db = db_session

    def generate_from_connection(
        self, config: ConnectionConfig, source_id: str
    ) -> Dict[str, Any]:
        """Génère le dictionnaire technique complet depuis une base PostgreSQL externe.

        Étapes :
        1. Connexion à la base externe
        2. Inspection du schéma
        3. Suppression de l'ancien dictionnaire pour ce source_id
        4. Insertion des tables, colonnes et relations
        5. Retour du dictionnaire généré
        """
        connector = PostgreSQLConnector()
        try:
            success = connector.connect(config.model_dump())
            if not success:
                raise ValueError("Impossible de se connecter à la base externe")

            schema_info = connector.inspect_schema()
        finally:
            connector.disconnect()

        schema_name = schema_info.get("schema", "public")
        tables_data = schema_info.get("tables", [])
        relations_data = schema_info.get("relations", [])

        # Supprimer l'ancien dictionnaire pour ce source_id
        self._clear_source_dictionary(source_id)

        tables_created = 0
        columns_created = 0
        relationships_created = 0

        table_objects: Dict[str, TechnicalTable] = {}

        for table_data in tables_data:
            table_create = TechnicalTableCreate(
                source_id=source_id,
                name=table_data["name"],
                schema_name=schema_name,
                description=None,
                is_validated=False,
                columns=[
                    {
                        "name": col["name"],
                        "data_type": col["type"],
                        "is_nullable": col.get("nullable", True),
                        "column_default": col.get("default"),
                        "is_primary_key": col["name"]
                        in table_data.get("primary_keys", []),
                        "is_foreign_key": any(
                            col["name"] in fk.get("constrained_columns", [])
                            for fk in table_data.get("foreign_keys", [])
                        ),
                        "description": None,
                        "is_validated": False,
                    }
                    for col in table_data.get("columns", [])
                ],
                relationships=[],
            )

            db_table = TechnicalTable(
                source_id=source_id,
                name=table_create.name,
                schema_name=table_create.schema_name,
                description=table_create.description,
                is_validated=table_create.is_validated,
            )
            self.db.add(db_table)
            self.db.flush()
            table_objects[table_data["name"]] = db_table
            tables_created += 1

            for col_data in table_create.columns:
                db_column = TechnicalColumn(
                    table_id=db_table.id,
                    name=col_data["name"],
                    data_type=col_data["data_type"],
                    is_nullable=col_data["is_nullable"],
                    column_default=col_data["column_default"],
                    is_primary_key=col_data["is_primary_key"],
                    is_foreign_key=col_data["is_foreign_key"],
                    description=col_data["description"],
                    is_validated=col_data["is_validated"],
                )
                self.db.add(db_column)
                columns_created += 1

        for relation in relations_data:
            source_table = table_objects.get(relation["source_table"])
            if not source_table:
                continue

            db_relationship = TechnicalRelationship(
                source_table_id=source_table.id,
                source_column=relation.get("source_column"),
                target_table=relation.get("target_table"),
                target_column=relation.get("target_column"),
            )
            self.db.add(db_relationship)
            relationships_created += 1

        self.db.commit()

        return {
            "source_id": source_id,
            "schema_name": schema_name,
            "tables_count": tables_created,
            "columns_count": columns_created,
            "relationships_count": relationships_created,
            "tables": [
                self._table_to_response(table_objects[t["name"]])
                for t in tables_data
                if t["name"] in table_objects
            ],
        }

    def _clear_source_dictionary(self, source_id: str) -> None:
        """Supprime tout le dictionnaire technique existant pour une source donnée."""
        self.db.query(TechnicalRelationship).join(
            TechnicalTable, TechnicalRelationship.source_table_id == TechnicalTable.id
        ).filter(TechnicalTable.source_id == source_id).delete(
            synchronize_session=False
        )
        self.db.query(TechnicalColumn).join(
            TechnicalTable, TechnicalColumn.table_id == TechnicalTable.id
        ).filter(TechnicalTable.source_id == source_id).delete(
            synchronize_session=False
        )
        self.db.query(TechnicalTable).filter(
            TechnicalTable.source_id == source_id
        ).delete(synchronize_session=False)
        self.db.flush()

    def get_dictionary(self, source_id: str) -> List[Dict[str, Any]]:
        """Récupère le dictionnaire technique complet pour une source."""
        tables = (
            self.db.query(TechnicalTable)
            .filter(TechnicalTable.source_id == source_id)
            .all()
        )
        return [self._table_to_response(t) for t in tables]

    def _table_to_response(self, table: TechnicalTable) -> Dict[str, Any]:
        return {
            "id": table.id,
            "source_id": table.source_id,
            "name": table.name,
            "schema_name": table.schema_name,
            "description": table.description,
            "is_validated": table.is_validated,
            "created_at": table.created_at,
            "updated_at": table.updated_at,
            "columns": [
                {
                    "id": c.id,
                    "table_id": c.table_id,
                    "name": c.name,
                    "data_type": c.data_type,
                    "is_nullable": c.is_nullable,
                    "column_default": c.column_default,
                    "is_primary_key": c.is_primary_key,
                    "is_foreign_key": c.is_foreign_key,
                    "description": c.description,
                    "is_validated": c.is_validated,
                    "created_at": c.created_at,
                }
                for c in table.columns
            ],
            "relationships": [
                {
                    "id": r.id,
                    "source_column": r.source_column,
                    "target_table": r.target_table,
                    "target_column": r.target_column,
                }
                for r in table.relationships
            ],
        }

    def detect_structure_changes(
        self, config: ConnectionConfig, source_id: str
    ) -> Dict[str, Any]:
        """Détecte les différences entre le schéma actuel et le dictionnaire stocké.

        Retourne les nouvelles tables, colonnes et relations à ajouter.
        """
        connector = PostgreSQLConnector()
        try:
            success = connector.connect(config.model_dump())
            if not success:
                raise ValueError("Impossible de se connecter à la base externe")
            schema_info = connector.inspect_schema()
        finally:
            connector.disconnect()

        current_tables = {t["name"]: t for t in schema_info.get("tables", [])}
        stored_dictionary = self.get_dictionary(source_id)
        stored_table_names = {t["name"] for t in stored_dictionary}

        new_tables = [
            name for name in current_tables if name not in stored_table_names
        ]

        new_columns: List[Dict[str, Any]] = []
        for table_name in current_tables:
            if table_name not in stored_table_names:
                continue
            stored_table = next(
                (t for t in stored_dictionary if t["name"] == table_name), None
            )
            if not stored_table:
                continue
            stored_column_names = {c["name"] for c in stored_table.get("columns", [])}
            for col in current_tables[table_name].get("columns", []):
                if col["name"] not in stored_column_names:
                    new_columns.append(
                        {
                            "table": table_name,
                            "column": col["name"],
                            "data_type": col["type"],
                        }
                    )

        return {
            "source_id": source_id,
            "new_tables": new_tables,
            "new_columns": new_columns,
            "has_changes": len(new_tables) > 0 or len(new_columns) > 0,
        }