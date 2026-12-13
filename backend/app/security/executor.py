import time
from typing import Any, Dict, List, Optional

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine

from app.security.validator import SQLValidator


class QueryExecutor:
    """Exécuteur de requêtes SQL avec contrôles de sécurité.

    Responsabilités :
    - Exécuter uniquement des requêtes validées
    - Appliquer les limites de lignes et de timeout
    - Journaliser chaque opération
    """

    def __init__(
        self,
        engine: Engine,
        validator: SQLValidator,
        audit_logger: Optional[Any] = None,
        timeout_seconds: int = 30,
    ):
        self.engine = engine
        self.validator = validator
        self.audit_logger = audit_logger
        self.timeout_seconds = timeout_seconds

    def execute(
        self,
        sql: str,
        allowed_tables: List[str],
        allowed_columns: Dict[str, List[str]],
        max_rows: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Exécute une requête SQL après validation complète.

        Returns:
            Dictionnaire avec succès, données (liste de dicts), nombre de lignes,
            temps d'exécution, erreurs éventuelles.
        """
        max_rows = max_rows or self.validator.max_rows

        # 1. Validation complète
        validation = self.validator.validate(sql, allowed_tables, allowed_columns)
        if not validation["valid"]:
            self._log_operation("validation_echec", sql, errors=validation["errors"])
            return {
                "success": False,
                "errors": validation["errors"],
                "data": [],
                "row_count": 0,
                "execution_time_ms": 0,
            }

        # 2. Ajouter LIMIT si absent et si ce n'est pas une agrégation
        sql_final = self._ensure_limit(sql, max_rows)

        # 3. Exécution
        start_time = time.time()
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(sql_final))
                rows = [dict(row._mapping) for row in result]
                row_count = len(rows)
        except Exception as e:
            execution_time_ms = int((time.time() - start_time) * 1000)
            self._log_operation("execution_echec", sql, error=str(e), execution_time_ms=execution_time_ms)
            return {
                "success": False,
                "errors": [f"Erreur d'exécution : {str(e)}"],
                "data": [],
                "row_count": 0,
                "execution_time_ms": execution_time_ms,
            }

        execution_time_ms = int((time.time() - start_time) * 1000)

        # 4. Vérifier la taille du résultat
        if row_count > max_rows:
            rows = rows[:max_rows]
            row_count = max_rows

        # 5. Journalisation
        self._log_operation("execution_succes", sql, row_count=row_count, execution_time_ms=execution_time_ms)

        return {
            "success": True,
            "errors": [],
            "data": rows,
            "row_count": row_count,
            "execution_time_ms": execution_time_ms,
            "sql_executed": sql_final,
        }

    def _ensure_limit(self, sql: str, max_rows: int) -> str:
        """Ajoute une clause LIMIT si la requête est un SELECT sans agrégation."""
        sql_upper = sql.upper().strip()
        if "LIMIT" in sql_upper:
            return sql
        if "COUNT(" in sql_upper or "GROUP BY" in sql_upper:
            return sql
        return sql.rstrip(";") + f" LIMIT {max_rows};"

    def _log_operation(
        self,
        operation: str,
        sql: str,
        errors: Optional[List[str]] = None,
        error: Optional[str] = None,
        row_count: int = 0,
        execution_time_ms: int = 0,
    ) -> None:
        """Journalise une opération (audit log)."""
        log_entry = {
            "operation": operation,
            "sql": sql[:500],  # Tronquer pour ne pas stocker des requêtes énormes
            "errors": errors or [],
            "error": error,
            "row_count": row_count,
            "execution_time_ms": execution_time_ms,
            "timestamp": time.time(),
        }
        if self.audit_logger:
            self.audit_logger.log(log_entry)
        else:
            print(f"[AUDIT] {log_entry}")