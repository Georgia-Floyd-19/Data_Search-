from abc import ABC, abstractmethod
from typing import Dict, Any, Optional


class BaseConnector(ABC):
    """Interface abstraite pour tous les connecteurs de bases de données."""

    @abstractmethod
    def connect(self, config: Dict[str, Any]) -> bool:
        """Établit la connexion à la base de données."""
        pass

    @abstractmethod
    def test_connection(self) -> Dict[str, Any]:
        """Vérifie que la connexion est valide et retourne des infos."""
        pass

    @abstractmethod
    def inspect_schema(self) -> Dict[str, Any]:
        """Récupère la structure de la base (tables, colonnes, relations)."""
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """Ferme la connexion proprement."""
        pass