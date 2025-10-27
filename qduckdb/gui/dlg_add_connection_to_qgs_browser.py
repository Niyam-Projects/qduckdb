# standard
from dataclasses import asdict
from pathlib import Path

# PyQGIS
from qgis.PyQt import uic
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QDialog, QMessageBox

# plugin
from qduckdb.__about__ import DIR_PLUGIN_ROOT
from qduckdb.provider.duckdb_wrapper import DuckDbTools
from qduckdb.toolbelt.log_handler import PlgLogger
from qduckdb.toolbelt.preferences import DuckdbConnection, PlgOptionsManager
from qduckdb.toolbelt.slugger import sluggy


class DuckDBConnectionDialog(QDialog):
    def __init__(self, parent=None):
        """Dialog to add a DuckDB connection to the provider's browser."""
        # init module and ui
        super().__init__(parent)
        uic.loadUi(Path(__file__).parent / f"{Path(__file__).stem}.ui", self)
        self.plg_settings = PlgOptionsManager()
        # icon
        self.setWindowIcon(
            QIcon(str(DIR_PLUGIN_ROOT.joinpath("resources/images/logo_duckdb.png")))
        )

        # Ok
        self.buttonBox.button(self.buttonBox.Ok).setEnabled(False)
        self.buttonBox.accepted.connect(self.save_connection)

        # Test connection
        self.pb_test_connection.clicked.connect(self.test_connection)

    def warning_connection_name_already_exists(self, connection_name: str) -> bool:
        """Warning beep if a connection name is given, the user is then asked whether he
        wishes to overwrite or not. If yes, we overwrite; if no, we return to the
        dialog to change the name.
        (copy of the behavior of QGIS's native PostgreSQL provider)

        :param connection_name: Sluggy connection name
        :type connection_name: str
        :return: True if overwrite
        :rtype: bool
        """
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Question)
        msg.setWindowTitle(self.tr("Save connection"))
        msg.setText(
            self.tr(
                "Should the existing connection {} be overwritten ?".format(
                    connection_name
                )
            )
        )
        msg.setStandardButtons(
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        response = msg.exec()
        if response == QMessageBox.StandardButton.Yes:
            return True
        else:
            return False

    def save_connection(self) -> None:
        """Save connexion to settings and duplicate naming management.
        (copy of the behavior of QGIS's native PostgreSQL provider)"""
        new_connection = DuckdbConnection(self.get_name, self.get_db_path)
        settings = self.plg_settings.get_plg_settings()
        key_name = sluggy(self.get_name)

        should_save = True
        if key_name in settings.connections:
            should_save = self.warning_connection_name_already_exists(key_name)
            if should_save:
                del settings.connections[key_name]

        if should_save:
            settings.connections[key_name] = asdict(new_connection)
            self.plg_settings.save_from_object(settings)
            self.accept()

    def test_connection(self) -> None:
        """We test the supplied database, and if the connection works, we release the
        accepted button."""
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
