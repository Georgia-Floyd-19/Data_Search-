import os
from typing import Any, Dict, Optional

import google.generativeai as genai

from app.core.config import settings


class GeminiClient:
    """Client pour interagir avec l'API Google Gemini."""

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key or settings.GEMINI_API_KEY
        self.model_name = model or settings.GEMINI_MODEL
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY n'est pas configurée")
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(self.model_name)

    def generate(
        self,
        prompt: str,
        temperature: float = 0.1,
        max_output_tokens: int = 2048,
    ) -> str:
        """Génère du texte à partir d'un prompt.

        Args:
            prompt: Texte du prompt à envoyer au modèle.
            temperature: Créativité du modèle (0 = déterministe).
            max_output_tokens: Nombre maximal de tokens générés.

        Returns:
            Texte généré par le modèle.
        """
        response = self.model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=temperature,
                max_output_tokens=max_output_tokens,
            ),
        )
        return response.text or ""

    def generate_structured(
        self,
        prompt: str,
        schema: Dict[str, Any],
        temperature: float = 0.1,
    ) -> Dict[str, Any]:
        """Génère une réponse structurée (JSON) selon un schéma donné."""
        response = self.model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=temperature,
                response_mime_type="application/json",
                response_schema=schema,
                max_output_tokens=4096,
            ),
        )
        import json

        return json.loads(response.text or "{}")