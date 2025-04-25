from qgis.core import (
    QgsDataCollectionItem,
    QgsDataItem,
    QgsDataItemProvider,
    QgsDataProvider,
)
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAction

from qduckdb.__about__ import DIR_PLUGIN_ROOT
from qduckdb.gui.dlg_add_connection_to_qgs_browser import DuckDBConnectionDialog
from qduckdb.toolbelt.preferences import PlgOptionsManager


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
        root = DuckdbRootCollection()
        return root


class DuckdbRootCollection(QgsDataCollectionItem):
    """Root data collection item for DuckDB."""

    def __init__(self):
        """Initialize the root collection with icon and label."""
        super().__init__(None, "DuckDB", "/DuckDB")
        self.createChildren()
        self.setIcon(QIcon(str(DIR_PLUGIN_ROOT / "resources/images/logo_duckdb.png")))

    def actions(self, parent):
        """Standard method : actions on write click on items."""
        actions = []
        new_connection = QAction(QIcon(), self.tr("New Connection…"), parent)
        new_connection.triggered.connect(self._open_new_connection_dialog)
        actions.append(new_connection)
        return actions

    def _open_new_connection_dialog(self) -> None:
        """Open the dialog window to enter a new connection."""
        dialog = DuckDBConnectionDialog()
        dialog.exec()
        self.refresh()

    def createChildren(self) -> list:
        """Create database entry from settings. This is a standard method.

        :return: list of children
        :rtype: list
        """
        children = []
        self.plg_settings = PlgOptionsManager()
        settings = self.plg_settings.get_plg_settings()
        connections = settings.connections

        for key, conn in connections.items():
            children.append(
                DuckdbDatabaseItem(self, conn["name"], conn["db_path"], key)
            )

        return children


class DuckdbDatabaseItem(QgsDataItem):
    def __init__(self, parent, name, db_path, sluggy_name, editable=False):
        """
        Initializes a new QgsDataItem instance.

        :param parent: The parent item of the data item. (=> QgsDataCollectionItem)
        :param name: The name of the data item.
        :param db_path: The file path to the DuckDB database.
        :param sluggy_name: A slugged version of the name for unique identification.
        :param editable: Boolean indicating if the item is editable (default is False).
        """
        QgsDataItem.__init__(
            self, QgsDataItem.Type.Custom, parent, name, "/DuckDB/" + name
        )
        self.setIcon(QIcon(":images/themes/default/propertyicons/database.svg"))
        self.name = name
        self.db_path = db_path
        self.sluggy_name = sluggy_name

    def actions(self, parent):
        """Standard method : actions on write click on items."""
        actions = []
        del_connection = QAction(QIcon(), self.tr("Remove Connection…"), parent)
        del_connection.triggered.connect(self._del_connection)
        actions.append(del_connection)
        return actions

    def _del_connection(self) -> None:
        """Remove connection"""
        plg_settings = PlgOptionsManager()
        settings = plg_settings.get_plg_settings()
        del settings.connections[self.sluggy_name]
        plg_settings.save_from_object(settings)
        self.parent().refresh()
