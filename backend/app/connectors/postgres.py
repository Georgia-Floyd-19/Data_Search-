from typing import Dict, Any, List, Optional

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import Engine

from app.connectors.base import BaseConnector


class PostgreSQLConnector(BaseConnector):
    """Connecteur PostgreSQL pour le MVP de DataSearch.

    Gère la connexion, le test des identifiants et l'inspection du schéma.
    """

    def __init__(self):
        self.engine: Optional[Engine] = None
        self.config: Optional[Dict[str, Any]] = None

    def connect(self, config: Dict[str, Any]) -> bool:
        """Établit une connexion vers la base PostgreSQL externe.

        Args:
            config: Dictionnaire contenant host, port, database, user, password, schema (optionnel).

        Returns:
            True si la connexion est établie, False sinon.
        """
        try:
            self.config = config
            connection_string = (
                f"postgresql+psycopg2://{config['user']}:{config['password']}"
                f"@{config['host']}:{config.get('port', 5432)}/{config['database']}"
            )
            self.engine = create_engine(connection_string, pool_pre_ping=True)

            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))

            return True
        except Exception:
            self.engine = None
            self.config = None
            return False

    def test_connection(self) -> Dict[str, Any]:
        """Vérifie la validité de la connexion active.

        Returns:
            Dictionnaire avec valid (bool), message/erreur et version de la base.
        """
        if not self.engine:
            return {
                "valid": False,
                "error": "Aucune connexion active",
                "message": "Échec : pas de connexion établie",
            }

        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("SELECT version()"))
                version = result.scalar()

            return {
                "valid": True,
                "message": "Connexion valide",
                "version": version,
                "permissions": {"read": True},
            }
        except Exception as e:
            return {
                "valid": False,
                "error": str(e),
                "message": "Échec du test de connexion",
            }

    def inspect_schema(self) -> Dict[str, Any]:
        """Inspecte automatiquement le schéma de la base connectée.

        Récupère : tables, colonnes, types, clés primaires, clés étrangères, relations.

        Returns:
            Dictionnaire contenant schema, tables et relations.
        """
        if not self.engine:
            return {"error": "Aucune connexion active", "schema": None, "tables": [], "relations": []}

        schema_name = self.config.get("schema", "public") if self.config else "public"
        inspector = inspect(self.engine)

        tables: List[Dict[str, Any]] = []
        for table_name in inspector.get_table_names(schema=schema_name):
            columns: List[Dict[str, Any]] = []
            for col in inspector.get_columns(table_name, schema=schema_name):
                columns.append(
                    {
                        "name": col["name"],
                        "type": str(col["type"]),
                        "nullable": col.get("nullable", True),
                        "default": str(col["default"]) if col.get("default") else None,
                    }
                )

            pk_constraint = inspector.get_pk_constraint(table_name, schema=schema_name)
            primary_keys: List[str] = pk_constraint.get("constrained_columns", [])

            foreign_keys: List[Dict[str, Any]] = []
            for fk in inspector.get_foreign_keys(table_name, schema=schema_name):
                foreign_keys.append(
                    {
                        "constrained_columns": fk.get("constrained_columns", []),
                        "referred_table": fk.get("referred_table"),
                        "referred_columns": fk.get("referred_columns", []),
                    }
                )

            tables.append(
                {
                    "name": table_name,
                    "schema": schema_name,
                    "columns": columns,
                    "primary_keys": primary_keys,
                    "foreign_keys": foreign_keys,
                }
            )

        # Construction de la liste des relations (jointures potentielles)
        relations: List[Dict[str, Any]] = []
        for table in tables:
            for fk in table["foreign_keys"]:
                source_cols = fk.get("constrained_columns", [])
                target_cols = fk.get("referred_columns", [])
                relations.append(
                    {
                        "source_table": table["name"],
                        "source_column": source_cols[0] if source_cols else None,
                        "target_table": fk.get("referred_table"),
                        "target_column": target_cols[0] if target_cols else None,
                    }
                )

        return {
            "schema": schema_name,
            "tables": tables,
            "relations": relations,
        }

    def disconnect(self) -> None:
        """Ferme le moteur SQLAlchemy et libère les ressources."""
        if self.engine:
            self.engine.dispose()
            self.engine = None
            self.config = None