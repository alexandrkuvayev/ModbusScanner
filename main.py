"""Точка входа приложения Modbus Polling."""

from __future__ import annotations

import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from app import APP_NAME, APP_VERSION
from app.help import app_icon
from app.main_window import MainWindow


def _set_app_user_model_id(app_id: str) -> None:
    """Регистрирует уникальный AppUserModelID, чтобы Windows показывала
    иконку приложения в панели задач вместо иконки python.exe."""
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(app_id)
    except (AttributeError, OSError):
        pass  # не Windows или вызов недоступен


def main() -> int:
    _set_app_user_model_id("ModbusPolling.App")
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName(APP_NAME)
    app.setStyle("Fusion")
    app.setWindowIcon(app_icon())

    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
