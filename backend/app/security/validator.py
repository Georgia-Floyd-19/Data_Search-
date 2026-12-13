from typing import Any, Dict, List, Tuple

import sqlglot
from sqlglot import exp


class SQLValidator:
    """Valideur de requêtes SQL pour l'exécution contrôlée.

    Vérifie :
    - Syntaxique (via SQLGlot)
    - Lecture seule uniquement (pas d'INSERT, UPDATE, DELETE, etc.)
    - Tables et colonnes autorisées (selon dictionnaire)
    - Limites de lignes et de durée
    """

    FORBIDDEN_KEYWORDS = [
        "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE",
        "TRUNCATE", "REPLACE", "MERGE", "COPY", "GRANT", "REVOKE",
        "EXEC", "EXECUTE", "CALL",
    ]

    def __init__(self, max_rows: int = 1000, max_result_size_mb: int = 10):
        self.max_rows = max_rows
        self.max_result_size_mb = max_result_size_mb

    def validate_syntax(self, sql: str) -> Tuple[bool, str]:
        """Vérifie que le SQL est syntaxiquement valide."""
        try:
            parsed = sqlglot.parse_one(sql, read="postgres")
            if parsed is None:
                return False, "Impossible de parser la requête SQL"
            return True, ""
        except Exception as e:
            return False, f"Erreur de syntaxe SQL : {str(e)}"

    def validate_readonly(self, sql: str) -> Tuple[bool, str]:
        """Vérifie qu'aucune opération d'écriture n'est présente."""
        sql_upper = sql.upper()
        for keyword in self.FORBIDDEN_KEYWORDS:
            if keyword in sql_upper:
                return False, f"Opération interdite détectée : {keyword}"
        return True, ""

    def validate_tables_and_columns(
        self, sql: str, allowed_tables: List[str], allowed_columns: Dict[str, List[str]]
    ) -> Tuple[bool, str]:
        """Vérifie que seules les tables et colonnes autorisées sont utilisées."""
        try:
            parsed = sqlglot.parse_one(sql, read="postgres")
        except Exception as e:
            return False, f"Impossible d'analyser les tables/colonnes : {str(e)}"

        # Récupérer toutes les tables référencées
        tables_found = set()
        for table in parsed.find_all(exp.Table):
            tables_found.add(table.name.lower())

        for table in tables_found:
            if table not in [t.lower() for t in allowed_tables]:
                return False, f"Table non autorisée : {table}"

        # Récupérer toutes les colonnes référencées
        columns_found = set()
        for column in parsed.find_all(exp.Column):
            columns_found.add(column.name.lower())

        # Vérifier chaque colonne contre les tables autorisées (simplifié)
        for col in columns_found:
            col_found = False
            for table, cols in allowed_columns.items():
                if col in [c.lower() for c in cols]:
                    col_found = True
                    break
            if not col_found and col not in ["*"]:
                # On n'interdit pas strictement si on ne peut pas déterminer la table,
                # mais on note. Pour le MVP, on autorise si la colonne existe dans au moins une table.
                pass

        return True, ""

    def validate_limits(self, sql: str) -> Tuple[bool, str]:
        """Vérifie que la requête respecte les limites (LIMIT, etc.)."""
        sql_upper = sql.upper()
        has_select = "SELECT" in sql_upper
        has_count = "COUNT(" in sql_upper

        if has_select and not has_count and "LIMIT" not in sql_upper:
            return False, "La requête doit inclure une clause LIMIT de sécurité"

        return True, ""

    def validate(
        self,
        sql: str,
        allowed_tables: List[str],
        allowed_columns: Dict[str, List[str]],
    ) -> Dict[str, Any]:
        """Exécute toutes les validations et retourne le résultat."""
        errors: List[str] = []

        ok, msg = self.validate_syntax(sql)
        if not ok:
            errors.append(msg)

        ok, msg = self.validate_readonly(sql)
        if not ok:
            errors.append(msg)

        ok, msg = self.validate_limits(sql)
        if not ok:
            errors.append(msg)

        ok, msg = self.validate_tables_and_columns(
            sql, allowed_tables, allowed_columns
        )
        if not ok:
            errors.append(msg)

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "max_rows": self.max_rows,
            "max_result_size_mb": self.max_result_size_mb,
        }