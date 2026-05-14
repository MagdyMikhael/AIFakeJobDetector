from PySide6.QtCore import (
    QObject,
    Signal,
    Slot
)

from app.services.file_service import save_uploaded_image
from app.services.ocr_service import OCRService
from app.services.duplicate_service import DuplicateService
from app.ai.fake_detector import FakeJobDetector

from app.database.db import SessionLocal
from app.database.models import JobPost


class AnalysisWorker(QObject):

    finished = Signal(dict)

    error = Signal(str)

    def __init__(self, file_path):

        super().__init__()

        self.file_path = file_path

        self.ocr_service = OCRService()

        self.duplicate_service = DuplicateService()

        self.fake_detector = FakeJobDetector()

    @Slot()
    def run(self):

        try:

            # SAVE IMAGE
            saved_image_path = save_uploaded_image(
                self.file_path
            )

            # OCR
            extracted_text = self.ocr_service.extract_text(
                saved_image_path
            )

            # AI ANALYSIS
            ai_result = self.fake_detector.analyze(
                extracted_text
            )

            # IMAGE HASH
            image_hash = self.duplicate_service.generate_image_hash(
                saved_image_path
            )

            # DUPLICATE CHECK
            duplicate_result = self.duplicate_service.check_duplicates(
                image_hash,
                extracted_text
            )

            # SAVE DATABASE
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

            result = {
                "saved_image_path": saved_image_path,
                "extracted_text": extracted_text,
                "ai_result": ai_result,
                "duplicate_result": duplicate_result
            }

            self.finished.emit(result)

        except Exception as e:

            self.error.emit(str(e))