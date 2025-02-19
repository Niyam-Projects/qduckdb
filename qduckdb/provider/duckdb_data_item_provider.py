from qgis.core import QgsDataCollectionItem, QgsDataItemProvider, QgsDataProvider
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAction

from qduckdb.__about__ import DIR_PLUGIN_ROOT
from qduckdb.gui.dlg_add_connection_to_qgs_browser import DuckDBConnectionDialog


class DuckdbDataItemProvider(QgsDataItemProvider):
    """Data item provider for DuckDB integration in QGIS."""

    def __init__(self):
        """Initialize the DuckDB data item provider."""
        QgsDataItemProvider.__init__(self)

    def name(self):
        """Return the name of the provider."""
        return "DuckDB"

    def capabilities(self):
        """Return the provider's capabilities."""
        return QgsDataProvider.DataItemProviderCapability.Net

    def createDataItem(self, path, parentItem):
        """Create and return the root DuckDB data item."""
        root = DuckDBRootCollection()
        return root


class DuckDBRootCollection(QgsDataCollectionItem):
    """Root data collection item for DuckDB."""

    def __init__(self):
        """Initialize the root collection with icon and label."""
        super().__init__(None, "DuckDB", "/DuckDB")

        self.setIcon(QIcon(str(DIR_PLUGIN_ROOT / "resources/images/logo_duckdb.png")))

    def actions(self, parent):
        actions = []
        new_connexion = QAction(QIcon(), self.tr("New Connection…"), parent)
        new_connexion.triggered.connect(self._open_new_connection_dialog)
        actions.append(new_connexion)
        return actions

    def _open_new_connection_dialog(self):
        dialog = DuckDBConnectionDialog()
        dialog.exec()
