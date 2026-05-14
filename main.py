import sys

from PySide6.QtWidgets import QApplication

from app.gui.main_window import MainWindow
from app.database.init_db import init_database


def main():

    init_database()

    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()