import json
from typing import Any, Dict, List, Optional

from app.core.config import settings
from app.llm.client import GeminiClient
from app.llm.prompts import build_translation_prompt


class SQLGenerator:
    """Génère du SQL à partir d'une question en langage naturel via le LLM Gemini.

    Utilise le dictionnaire sémantique comme contexte pour guider la génération.
    """

    def __init__(self, llm_client: Optional[GeminiClient] = None):
        self.llm = llm_client or GeminiClient()

    def generate(
        self,
        question: str,
        dictionary_context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Traduit une question en SQL.

        Args:
            question: Question métier en langage naturel.
            dictionary_context: Contexte du dictionnaire (tables, concepts, indicateurs).

        Returns:
            Dictionnaire contenant sql, explication, ambiguite, tables_utilisees, etc.
        """
        prompt = build_translation_prompt(question, dictionary_context)
        raw_response = self.llm.generate(prompt, temperature=0.1)

        # Nettoyage : extraire le bloc JSON de la réponse (le LLM peut ajouter du texte autour)
        json_text = self._extract_json(raw_response)

        try:
            parsed = json.loads(json_text)
        except json.JSONDecodeError:
            # Fallback si le LLM ne retourne pas du JSON pur
            parsed = {
                "sql": raw_response.strip(),
                "explication": "Le modèle n'a pas retourné de réponse structurée.",
                "ambiguite": None,
                "tables_utilisees": [],
                "colonnes_utilisees": [],
                "filtres_appliques": [],
                "periods_interpretes": [],
                "erreur_parsing": True,
            }

        # Nettoyage du SQL : supprimer les marqueurs de code markdown si présents
        sql = parsed.get("sql", "")
        sql = self._clean_sql(sql)
        parsed["sql"] = sql

        return parsed

    def _extract_json(self, text: str) -> str:
        """Extrait le premier objet JSON valide d'une réponse texte."""
        text = text.strip()
        # Chercher le premier { et le dernier }
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return text[start : end + 1]
        return text

    def _clean_sql(self, sql: str) -> str:
        """Nettoie le SQL généré (supprime les marqueurs markdown)."""
        sql = sql.strip()
        # Supprimer ```sql et ``` si présents
        if sql.startswith("```"):
            lines = sql.split("\n")
            # Retirer la première ligne (```sql)
            lines = lines[1:]
            # Retirer la dernière ligne si c'est ```
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            sql = "\n".join(lines)
        return sql.strip()

    def validate_readonly(self, sql: str) -> bool:
        """Vérifie que le SQL est en lecture seule (pas d'écriture/suppression)."""
        forbidden_keywords = [
            "INSERT",
            "UPDATE",
            "DELETE",
            "DROP",
            "ALTER",
            "CREATE",
            "TRUNCATE",
            "REPLACE",
            "MERGE",
            "COPY",
        ]
        sql_upper = sql.upper()
        for keyword in forbidden_keywords:
            if keyword in sql_upper:
                return False
        return True