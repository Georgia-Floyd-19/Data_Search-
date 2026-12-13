from typing import Dict, Optional

from app.connectors.postgres import PostgreSQLConnector


class ConnectorManager:
    """Gestionnaire des connecteurs actifs en mémoire (MVP).

    Stocke une instance de connecteur par identifiant de connexion.
    """

    def __init__(self):
        self._connectors: Dict[str, PostgreSQLConnector] = {}

    def get_connector(self, connection_id: str) -> Optional[PostgreSQLConnector]:
        return self._connectors.get(connection_id)

    def add_connector(self, connection_id: str, connector: PostgreSQLConnector) -> None:
        self._connectors[connection_id] = connector

    def remove_connector(self, connection_id: str) -> None:
        connector = self._connectors.pop(connection_id, None)
        if connector:
            connector.disconnect()

    def list_connections(self) -> list:
        return list(self._connectors.keys())


# Instance globale du gestionnaire
connector_manager = ConnectorManager()