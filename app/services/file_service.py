import os
import shutil
from datetime import datetime


UPLOAD_DIR = "data/uploads"


def save_uploaded_image(source_path):

    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    filename = os.path.basename(source_path)

    new_filename = f"{timestamp}_{filename}"

    destination = os.path.join(
        UPLOAD_DIR,
        new_filename
    )

    shutil.copy(source_path, destination)

    return destination