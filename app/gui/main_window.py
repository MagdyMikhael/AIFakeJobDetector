from app.services.file_service import save_uploaded_image
from app.services.duplicate_service import DuplicateService
from app.ai.fake_detector import FakeJobDetector

from app.database.db import SessionLocal
from app.database.models import JobPost
from PySide6.QtWidgets import QTextEdit
from app.services.ocr_service import OCRService


from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QPushButton,
    QLabel,
    QFileDialog,
    QVBoxLayout,
    QHBoxLayout
)

from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.ocr_service = OCRService()
        self.duplicate_service = DuplicateService()
        self.fake_detector = FakeJobDetector()

        self.setWindowTitle("JobShield AI")
        self.resize(1200, 700)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        self.main_layout = QHBoxLayout()
        self.central_widget.setLayout(self.main_layout)

        # LEFT PANEL
        self.left_layout = QVBoxLayout()

        self.upload_button = QPushButton("Upload Screenshot")
        self.upload_button.clicked.connect(self.load_image)

        self.left_layout.addWidget(self.upload_button)

        # RIGHT PANEL
        self.right_layout = QVBoxLayout()

        self.image_label = QLabel("No Image Loaded")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setMinimumSize(600, 600)

        self.right_layout.addWidget(self.image_label)

        self.main_layout.addLayout(self.left_layout, 1)
        self.main_layout.addLayout(self.right_layout, 3)

        # Text Output
        self.text_output = QTextEdit()
        self.text_output.setReadOnly(True)

        self.right_layout.addWidget(self.text_output)

        # Analysis Output
        self.analysis_output = QTextEdit()
        self.analysis_output.setReadOnly(True)

        self.right_layout.addWidget(
            self.analysis_output
)

    def load_image(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Screenshot",
            "",
            "Images (*.png *.jpg *.jpeg)"
        )

        if file_path:

            # Save image locally
            saved_image_path = save_uploaded_image(file_path)

            # Display image
            pixmap = QPixmap(saved_image_path)

            self.image_label.setPixmap(
                pixmap.scaled(
                    self.image_label.size(),
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
            )

            # OCR extraction
            extracted_text = self.ocr_service.extract_text(
                saved_image_path
            )

            # Display extracted text
            self.text_output.setPlainText(extracted_text)

            # AI fake detection
            ai_result = self.fake_detector.analyze(
                extracted_text
            )

            # Generate image hash
            image_hash = self.duplicate_service.generate_image_hash(
                saved_image_path
            )

            # Check duplicates
            duplicate_result = self.duplicate_service.check_duplicates(
                image_hash,
                extracted_text
            )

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

            for reason in ai_result["reasons"]:

                analysis_text += f"- {reason}\n"

            analysis_text += "\n"

            if duplicate_result["is_duplicate"]:

                matched_post = duplicate_result["matched_post"]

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

            # Show analysis
            self.analysis_output.setPlainText(
                analysis_text
            )

            # Save to database
            db = SessionLocal()

            new_post = JobPost(
                image_path=saved_image_path,
                extracted_text=extracted_text,
                result=ai_result["result"],
                confidence=ai_result["confidence"],
                image_hash=image_hash
            )

            db.add(new_post)
            db.commit()

            db.close()

            print("Saved to database")