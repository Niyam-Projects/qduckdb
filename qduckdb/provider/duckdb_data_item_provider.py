from qgis.core import (
    QgsDataCollectionItem,
    QgsDataItem,
    QgsDataItemProvider,
    QgsDataProvider,
    QgsProject,
    QgsProviderRegistry,
    QgsVectorLayer,
)
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAction

from qduckdb.__about__ import DIR_PLUGIN_ROOT
from qduckdb.gui.dlg_add_connection_to_qgs_browser import DuckDBConnectionDialog
from qduckdb.provider.duckdb_wrapper import DuckDbTools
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

    def actions(self, parent) -> list:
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

    def hasChildren(self) -> bool:
        """Indicates whether this class will have children.

        :return: If class has children object
        :rtype: bool
        """
        return True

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

    def createChildren(self) -> list:
        """Create the database's child entities, i.e. the relationss (table and views)

        :return: List of children
        :rtype: list
        """
        children = []
        for relation in self.get_database_relation():
            children.append(DuckdbRelationItem(self, relation, ""))
        return children

    def get_database_relation(self) -> list[str]:
        """List available relations (tables and views) on database.

        :return: List of relations
        :rtype: list[str]
        """
        ddb_wrapper = DuckDbTools(self.db_path)
        list_relations = ddb_wrapper.list_tables_in_db()
        ddb_wrapper.close()
        return list_relations


class DuckdbRelationItem(QgsDataItem):
    def __init__(self, parent, name: str, editable=False):
        """Init QgsDataItem object for list available relations (table and views) on
        database.

        :param parent: Parent object
        :type parent: QObject
        :param name: name of the relation
        :type name: str
        :param editable: is editable, defaults to False
        :type editable: bool, optional
        """
        QgsDataItem.__init__(
            self, QgsDataItem.Type.Custom, parent, name, parent.path() + "/" + name
        )
        self.setIcon(QIcon(":images/themes/default/mActionOpenTable.svg"))
        self.name = name
        self.parent = parent

    def actions(self, parent) -> list:
        """Standard method : actions on write click on items."""
        actions = []
        add_relations = QAction(QIcon(), self.tr("Add Layer to Project"), parent)
        add_relations.triggered.connect(self.add_relations)
        actions.append(add_relations)
        return actions

    def add_relations(self) -> None:
        """Add relations as a new layer to current project"""
        uri_parts = {
            "path": self.parent.db_path,
            "table": self.name,
            "epsg": "",
        }
        duckdbProviderMetadata = QgsProviderRegistry.instance().providerMetadata(
            "duckdb"
        )
        uri = duckdbProviderMetadata.encodeUri(uri_parts)
        layer = QgsVectorLayer(uri, self.name, "duckdb")
        QgsProject.instance().addMapLayer(layer)

    def handleDoubleClick(self) -> bool:
        """Action to perform on double-click: Add table to canvas."""
        self.add_relations()
        return True
