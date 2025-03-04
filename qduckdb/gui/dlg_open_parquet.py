# standard
import shlex
from pathlib import Path

# PyQGIS
from qgis.core import (
    QgsApplication,
    QgsCoordinateReferenceSystem,
    QgsProject,
    QgsProviderRegistry,
    QgsTask,
    QgsVectorLayer,
)
from qgis.PyQt import uic
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QApplication, QDialog

# plugin
from qduckdb.__about__ import DIR_PLUGIN_ROOT
from qduckdb.provider.protocols import PROTOCOLS
from qduckdb.toolbelt.log_handler import PlgLogger
from qduckdb.toolbelt.utils import check_file_exists, is_valid_url


class OpenParquetDialog(QDialog):
    def __init__(self, parent=None):
        """Dialog to choose one or several parquet file and load it as a vector layer with the duckdb provider"""

        # init module and ui
        super().__init__(parent)
        uic.loadUi(Path(__file__).parent / f"{Path(__file__).stem}.ui", self)

        # icon
        self.setWindowIcon(
            QIcon(str(DIR_PLUGIN_ROOT.joinpath("resources/images/parquet.png")))
        )
        self.pb_open.setIcon(
            QIcon(str(DIR_PLUGIN_ROOT.joinpath("resources/images/parquet.png")))
        )

        self.qfw_local_file.setFilter("Parquet (*.parquet)")
        self.pb_open.clicked.connect(self.load_parquet)

        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)

        # task
        self.task = None
        self.tb_cancel_task.setEnabled(False)
        self.tb_cancel_task.setIcon(
            QIcon(QgsApplication.getThemeIcon("mTaskCancel.svg"))
        )
        self.tb_cancel_task.clicked.connect(self._cancel_process)

    @property
    def get_file_path(self) -> list[str]:
        """Returns the local file path as a list of parsed arguments.

        :return: A list of parsed file path components.
        :rtype: list[str]
        """
        return shlex.split(self.qfw_local_file.filePath())

    def _start_process(self):
        """Method executed at the start of the launch, it initiates the progress bar animation and activates the cancel button."""
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(0)
        self.progress_bar.setValue(0)
        self.tb_cancel_task.setEnabled(True)
        QApplication.processEvents()

    def _end_process(self, exception, value=None):
        if not exception:
            self.progress_bar.setMinimum(0)
            self.progress_bar.setMaximum(100)
            self.progress_bar.setValue(100)
            self.tb_cancel_task.setEnabled(False)
            QApplication.processEvents()

            PlgLogger.log(
                message=self.tr("Parquet file successfully loaded."),
                log_level=3,
                push=True,
                duration=15,
            )

        else:
            PlgLogger.log(
                message="Error during parquet loading. Trace : {}".format(
                    str(exception)
                ),
                log_level=3,
                push=True,
                duration=15,
            )

    def _cancel_process(self):
        """Method executed when the cancel button is pressed."""
        self.task.cancel()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.tb_cancel_task.setEnabled(False)
        QApplication.processEvents()

    def _load_parquet_task(self, task):
        """Function executed in QgsTask to load Parquet files asynchronously."""
        provider_metadata = QgsProviderRegistry.instance().providerMetadata("duckdb")

        for parquet in self.get_file_path:
            if task.isCanceled():
                return False

            if any(parquet.startswith(proto) for proto in PROTOCOLS):
                if not is_valid_url(parquet):
                    continue
                layer_name = "Remote parquet file"
            else:
                if not check_file_exists(parquet):
                    continue
                layer_name = Path(parquet).name

            uri_parts = self._get_uri_parts(parquet)
            self._add_layer_to_project(provider_metadata, uri_parts, layer_name)

        return True

    def load_parquet(self):
        """Starts the Parquet file loading process in a separate thread."""
        self._start_process()

        self.task = QgsTask.fromFunction(
            "Loading Parquet files",
            self._load_parquet_task,
            on_finished=self._end_process,
        )

        QgsApplication.taskManager().addTask(self.task)

    def _get_uri_parts(self, path: str) -> dict:
        """
        Returns URI parts for the Parquet file.

        :param path: File path or URL of the Parquet file.
        :return: URI parts including SQL and EPSG.
        :rtype: dict
        """
        return {
            "path": "",
            "sql": f"SELECT * FROM read_parquet('{path}')",
            "epsg": self.crs.authid().replace("EPSG:", ""),
        }

    def _add_layer_to_project(
        self, provider_metadata, uri_parts, layer_name: str
    ) -> None:
        """
        Adds a vector layer to the map project.

        :param provider_metadata: Provider metadata for encoding the URI.
        :param uri_parts: URI parts for the Parquet file.
        :param layer_name: Name of the layer.
        """

        uri = provider_metadata.encodeUri(uri_parts)
        layer = QgsVectorLayer(uri, layer_name, "duckdb")
        QgsProject.instance().addMapLayer(layer)

        self.close()

    @property
    def crs(self) -> QgsCoordinateReferenceSystem:
        """Returns the projection selected by the user

        :return: The currently selected coordinate reference system.
        :rtype: QgsCoordinateReferenceSystem
        """
        return self.qw_crs.crs()
