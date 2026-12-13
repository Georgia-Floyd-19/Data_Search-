from typing import Any, Dict, Optional

from app.core.config import settings
from app.llm.client import GeminiClient
from app.llm.prompts import build_explanation_prompt


class QueryExplainer:
    """Génère une explication de la compréhension d'une question et de son SQL."""

    def __init__(self, llm_client: Optional[GeminiClient] = None):
        self.llm = llm_client or GeminiClient()

    def explain(
        self,
        question: str,
        sql: str,
        dictionary_context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Explique comment la question a été interprétée pour produire le SQL.

        Returns:
            Dictionnaire avec concepts, tables, relations, filtres, périodes, règles, hypothèses, résumé.
        """
        prompt = build_explanation_prompt(question, sql, dictionary_context)
        raw_response = self.llm.generate(prompt, temperature=0.1)

        import json

        json_text = self._extract_json(raw_response)
        try:
            parsed = json.loads(json_text)
        except json.JSONDecodeError:
            parsed = {
                "concepts_identifies": [],
                "tables_selectionnees": [],
                "relations_utilisees": [],
                "filtres_appliques": [],
                "periodes_interpretees": [],
                "regles_calcul": [],
                "hypotheses": [],
                "resume": "Explication non disponible (erreur de parsage).",
                "erreur_parsing": True,
            }

        return parsed

    def _extract_json(self, text: str) -> str:
        text = text.strip()
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return text[start : end + 1]
        return text


class QueryAmbiguityDetector:
    """Détecte si une question contient une ambiguïté métier."""

    def __init__(self, llm_client: Optional[GeminiClient] = None):
        self.llm = llm_client or GeminiClient()

    def detect(
        self,
        question: str,
        dictionary_context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Détermine si la question est ambigüe.

        Returns:
            Dictionnaire avec ambiguë (bool), message, options.
        """
        from app.llm.prompts import build_ambiguity_detection_prompt

        prompt = build_ambiguity_detection_prompt(question, dictionary_context)
        raw_response = self.llm.generate(prompt, temperature=0.1)

        import json

        json_text = self._extract_json(raw_response)
        try:
            parsed = json.loads(json_text)
        except json.JSONDecodeError:
            # En cas d'échec, on considère qu'il n'y a pas d'ambiguïté détectée
            parsed = {
                "ambiguë": False,
                "message": None,
                "options": [],
                "erreur_parsing": True,
            }

        return parsed

    def _extract_json(self, text: str) -> str:
        text = text.strip()
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return text[start : end + 1]
        return text