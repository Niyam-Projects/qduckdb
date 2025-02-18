<<<<<<< HEAD
=======
>>>>>>> 42186d1 (feat: add DuckDB entry to QgsBrowser)
from qgis.core import QgsDataCollectionItem, QgsDataItemProvider, QgsDataProvider
from qgis.PyQt.QtGui import QIcon

from qduckdb.__about__ import DIR_PLUGIN_ROOT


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
        return QgsDataProvider.DataCapability.Net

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
