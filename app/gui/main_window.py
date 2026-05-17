from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QPushButton,
    QLabel,
    QFileDialog,
    QVBoxLayout,
    QHBoxLayout,
    QTextEdit,
    QFrame,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox
)

import torch

from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt, QThread

from app.services.file_service import save_uploaded_image
from app.services.ocr_service import OCRService
from app.services.duplicate_service import DuplicateService

from app.workers.analysis_worker import AnalysisWorker

from app.database.db import SessionLocal
from app.database.models import JobPost

from app.ai.fake_detector import FakeJobDetector


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        gpu_status = "GPU Enabled" if torch.cuda.is_available() else "CPU Mode"

        self.status_label = QLabel(gpu_status)
        # ==================================================
        # SERVICES
        # ==================================================

        self.ocr_service = OCRService()
        self.duplicate_service = DuplicateService()
        self.fake_detector = FakeJobDetector()

        # ==================================================
        # WINDOW
        # ==================================================

        self.setWindowTitle("JobShield AI")
        self.resize(1400, 900)

        # ENABLE DRAG & DROP
        self.setAcceptDrops(True)

        # ==================================================
        # DARK THEME
        # ==================================================

        self.setStyleSheet("""

        QMainWindow {
            background-color: #1e1e1e;
        }

        QLabel {
            color: white;
            font-size: 14px;
        }

        QPushButton {
            background-color: #3a86ff;
            color: white;
            border-radius: 8px;
            padding: 10px;
            font-size: 14px;
            font-weight: bold;
        }

        QPushButton:hover {
            background-color: #5390ff;
        }

        QTextEdit {
            background-color: #2b2b2b;
            color: white;
            border-radius: 8px;
            padding: 10px;
            font-size: 13px;
        }

        QTableWidget {
            background-color: #2b2b2b;
            color: white;
            gridline-color: #444;
            border-radius: 8px;
        }

        QHeaderView::section {
            background-color: #333;
            color: white;
            padding: 5px;
            border: 1px solid #444;
        }

        QFrame {
            background-color: #2b2b2b;
            border-radius: 10px;
        }

        """)

        # ==================================================
        # CENTRAL WIDGET
        # ==================================================

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        self.main_layout = QHBoxLayout()
        self.central_widget.setLayout(self.main_layout)

        # ==================================================
        # SIDEBAR
        # ==================================================

        self.sidebar = QFrame()

        self.left_layout = QVBoxLayout()
        self.sidebar.setLayout(self.left_layout)

        self.upload_button = QPushButton(
            "Upload Screenshot"
        )

        self.upload_button.clicked.connect(
            self.load_image
        )

        self.left_layout.addWidget(
            self.upload_button
        )

        self.left_layout.addStretch()

        # ==================================================
        # IMAGE CARD
        # ==================================================

        self.image_frame = QFrame()

        self.image_frame_layout = QVBoxLayout()
        self.image_frame.setLayout(
            self.image_frame_layout
        )

        self.image_title = QLabel(
            "Screenshot Preview"
        )

        self.image_label = QLabel(
            "Drag & Drop Screenshot Here"
        )

        self.image_label.setAlignment(
            Qt.AlignCenter
        )

        self.image_label.setMinimumSize(500, 500)

        self.image_frame_layout.addWidget(
            self.image_title
        )

        self.image_frame_layout.addWidget(
            self.image_label
        )

        gpu_status = (
            "GPU Enabled"
            if torch.cuda.is_available()
            else "CPU Mode"
        )

        self.status_label = QLabel(
            gpu_status
        )

        self.left_layout.addWidget(
            self.status_label
        )
        # ==================================================
        # OCR CARD
        # ==================================================

        self.ocr_frame = QFrame()

        self.ocr_layout = QVBoxLayout()
        self.ocr_frame.setLayout(
            self.ocr_layout
        )

        self.ocr_title = QLabel(
            "Extracted OCR Text"
        )

        self.text_output = QTextEdit()
        self.text_output.setReadOnly(True)

        self.ocr_layout.addWidget(
            self.ocr_title
        )

        self.ocr_layout.addWidget(
            self.text_output
        )

        # ==================================================
        # ANALYSIS CARD
        # ==================================================

        self.analysis_frame = QFrame()

        self.analysis_layout = QVBoxLayout()
        self.analysis_frame.setLayout(
            self.analysis_layout
        )

        self.analysis_title = QLabel(
            "AI Analysis"
        )

        self.analysis_output = QTextEdit()
        self.analysis_output.setReadOnly(True)

        self.analysis_layout.addWidget(
            self.analysis_title
        )

        self.analysis_layout.addWidget(
            self.analysis_output
        )

        # ==================================================
        # HISTORY TABLE
        # ==================================================

        self.history_table = QTableWidget()

        self.history_table.setColumnCount(4)

        self.history_table.setHorizontalHeaderLabels([
            "Date",
            "Result",
            "Confidence",
            "Image"
        ])

        self.history_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.history_table.cellClicked.connect(
            self.history_item_clicked
        )

        # ==================================================
        # CENTER LAYOUT
        # ==================================================

        self.center_layout = QVBoxLayout()

        self.center_layout.addWidget(
            self.image_frame
        )

        self.center_layout.addWidget(
            self.ocr_frame
        )

        # ==================================================
        # RIGHT LAYOUT
        # ==================================================

        self.right_panel_layout = QVBoxLayout()

        self.right_panel_layout.addWidget(
            self.analysis_frame
        )

        self.right_panel_layout.addWidget(
            self.history_table
        )

        # ==================================================
        # MAIN LAYOUT
        # ==================================================

        self.main_layout.addWidget(
            self.sidebar,
            1
        )

        self.main_layout.addLayout(
            self.center_layout,
            3
        )

        self.main_layout.addLayout(
            self.right_panel_layout,
            2
        )

        # ==================================================
        # LOAD HISTORY
        # ==================================================

        self.load_history()

    # ======================================================
    # DRAG ENTER EVENT
    # ======================================================

    def dragEnterEvent(self, event):

        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    # ======================================================
    # DROP EVENT
    # ======================================================

    def dropEvent(self, event):

        urls = event.mimeData().urls()

        if urls:

            file_path = urls[0].toLocalFile()

            self.process_image(file_path)

    # ======================================================
    # LOAD IMAGE
    # ======================================================

    def load_image(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Screenshot",
            "",
            "Images (*.png *.jpg *.jpeg)"
        )

        if file_path:

            self.process_image(file_path)

    # ======================================================
    # PROCESS IMAGE
    # ======================================================

    def process_image(self, file_path):

        self.status_label.setText(
            "Processing..."
        )

        self.upload_button.setEnabled(False)

        # SHOW IMAGE IMMEDIATELY
        pixmap = QPixmap(file_path)

        self.image_label.setPixmap(
            pixmap.scaled(
                self.image_label.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
        )

        # THREAD
        self.thread = QThread()

        self.worker = AnalysisWorker(
            file_path
        )

        self.worker.moveToThread(
            self.thread
        )

        # CONNECTIONS
        self.thread.started.connect(
            self.worker.run
        )

        self.worker.finished.connect(
            self.analysis_finished
        )

        self.worker.error.connect(
            self.analysis_error
        )

        self.worker.finished.connect(
            self.thread.quit
        )

        self.worker.finished.connect(
            self.worker.deleteLater
        )

        self.thread.finished.connect(
            self.thread.deleteLater
        )

        # START
        self.thread.start()


    def analysis_finished(self, result):

        extracted_text = result[
            "extracted_text"
        ]

        ai_result = result[
            "ai_result"
        ]

        duplicate_result = result[
            "duplicate_result"
        ]

        # OCR TEXT
        self.text_output.setPlainText(
            extracted_text
        )

        # BUILD ANALYSIS
        analysis_text = ""

        analysis_text += (
            f"AI RESULT: "
            f"{ai_result['result']}\n"
        )

        analysis_text += (
            f"Confidence: "
            f"{ai_result['confidence']}%\n\n"
        )

        analysis_text += "Reasons:\n"

        if ai_result["reasons"]:

            for reason in ai_result["reasons"]:

                analysis_text += (
                    f"- {reason}\n"
                )

        else:

            analysis_text += (
                "- No major suspicious indicators detected\n"
            )

        analysis_text += "\n"

        # DUPLICATES
        if duplicate_result["is_duplicate"]:

            matched_post = duplicate_result[
                "matched_post"
            ]

            analysis_text += (
                "\nDUPLICATE POST DETECTED\n\n"
            )

            analysis_text += (
                f"Similarity: "
                f"{duplicate_result['similarity']}%\n\n"
            )

            if matched_post:

                analysis_text += (
                    f"First Seen: "
                    f"{matched_post.created_at}\n"
                )

        else:

            analysis_text += (
                "\nNo duplicate detected"
            )

        # DISPLAY
        self.analysis_output.setPlainText(
            analysis_text
        )

        # COLORS
        if ai_result["result"] == "HIGH RISK SCAM":

            self.analysis_output.setStyleSheet("""
                background-color: #5c1f1f;
                color: white;
                border-radius: 8px;
                padding: 10px;
            """)

        elif ai_result["result"] == "POSSIBLY FAKE":

            self.analysis_output.setStyleSheet("""
                background-color: #5c4a1f;
                color: white;
                border-radius: 8px;
                padding: 10px;
            """)

        else:

            self.analysis_output.setStyleSheet("""
                background-color: #1f5c2f;
                color: white;
                border-radius: 8px;
                padding: 10px;
            """)

        self.status_label.setText(
            "Ready"
        )

        self.upload_button.setEnabled(True)

        self.load_history()

    def analysis_error(self, error_message):

        QMessageBox.critical(
            self,
            "Error",
            error_message
        )

        self.status_label.setText(
            "Error"
        )

        self.upload_button.setEnabled(True)    
    # ======================================================
    # HISTORY CLICK
    # ======================================================

    def history_item_clicked(self, row, column):

        image_path_item = self.history_table.item(
            row,
            3
        )

        if image_path_item:

            image_path = image_path_item.text()

            pixmap = QPixmap(image_path)

            self.image_label.setPixmap(
                pixmap.scaled(
                    self.image_label.size(),
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
            )

    # ======================================================
    # LOAD HISTORY
    # ======================================================

    def load_history(self):

        db = SessionLocal()

        posts = db.query(JobPost).order_by(
            JobPost.created_at.desc()
        ).all()

        self.history_table.setRowCount(
            len(posts)
        )

        for row, post in enumerate(posts):

            self.history_table.setItem(
                row,
                0,
                QTableWidgetItem(
                    str(post.created_at)
                )
            )

            self.history_table.setItem(
                row,
                1,
                QTableWidgetItem(
                    str(post.result)
                )
            )

            self.history_table.setItem(
                row,
                2,
                QTableWidgetItem(
                    str(post.confidence)
                )
            )

            self.history_table.setItem(
                row,
                3,
                QTableWidgetItem(
                    str(post.image_path)
                )
            )

        db.close()