# standard
from pathlib import Path

# PyQGIS
from qgis.PyQt import uic
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QDialog

# plugin
from qduckdb.__about__ import DIR_PLUGIN_ROOT
from qduckdb.provider.duckdb_wrapper import DuckDbTools
from qduckdb.toolbelt.log_handler import PlgLogger


class DuckDBConnectionDialog(QDialog):
    def __init__(self, parent=None):
        """Dialog to add a DuckDB connection to the provider's browser."""
        # init module and ui
        super().__init__(parent)
        uic.loadUi(Path(__file__).parent / f"{Path(__file__).stem}.ui", self)

        # icon
        self.setWindowIcon(
            QIcon(str(DIR_PLUGIN_ROOT.joinpath("resources/images/logo_duckdb.png")))
        )

        # Ok
        self.buttonBox.button(self.buttonBox.Ok).setEnabled(False)
        self.accepted.connect(self.save_connection)

        # Test connection
        self.pb_test_connection.clicked.connect(self.test_connection)

    def save_connection(self):
        # TODO: Next MR
        pass

    def test_connection(self) -> None:
        """We test the supplied database, and if the connection works, we release the accepted button."""
        con = DuckDbTools(self.get_db_path)

        try:
            con.connect(read_only=True)
        except Exception as e:
            PlgLogger.log(
                self.tr("Error with file supplied: {}".format(e)),
                log_level=2,
                duration=10,
                push=True,
            )
            return

        con.close(False)
        self.buttonBox.button(self.buttonBox.Ok).setEnabled(True)

    @property
    def get_db_path(self) -> Path:
        """Returns the path to the database provided in the GUI

        :return: Database path
        :rtype: Path
        """
        return self.qfw_db_path.filePath()

    @property
    def get_name(self) -> str:
        """Returns the name to be given to the connection, as specified in GUI

        :return: Connection name
        :rtype: str
        """
        return self.le_name.text()
