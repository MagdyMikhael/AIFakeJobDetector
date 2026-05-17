import easyocr
import cv2
import numpy as np
import torch

class OCRService:

    def __init__(self):

        self.reader = easyocr.Reader(
            ['en', 'ar'],
            gpu=torch.cuda.is_available()
        )

    def extract_text(self, image_path):

        results = self.reader.readtext(image_path)

        extracted_text = []

        for result in results:

            text = result[1]
            extracted_text.append(text)

        return "\n".join(extracted_text)