from PIL import Image
import imagehash

from sentence_transformers import SentenceTransformer
from sentence_transformers.util import cos_sim

from app.database.db import SessionLocal
from app.database.models import JobPost


class DuplicateService:

    def __init__(self):

        self.model = SentenceTransformer(
            'all-MiniLM-L6-v2'
        )

    def generate_image_hash(self, image_path):

        image = Image.open(image_path)

        return str(
            imagehash.phash(image)
        )

    def check_duplicates(
        self,
        image_hash,
        extracted_text
    ):

        db = SessionLocal()

        all_posts = db.query(JobPost).all()

        best_match = None
        best_score = 0

        current_embedding = self.model.encode(
            extracted_text,
            convert_to_tensor=True
        )

        for post in all_posts:

            if not post.extracted_text:
                continue

            stored_embedding = self.model.encode(
                post.extracted_text,
                convert_to_tensor=True
            )

            similarity = cos_sim(
                current_embedding,
                stored_embedding
            ).item()

            if similarity > best_score:
                best_score = similarity
                best_match = post

        db.close()

        return {
            "is_duplicate": best_score > 0.85,
            "similarity": round(best_score * 100, 2),
            "matched_post": best_match
        }