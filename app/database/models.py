from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Float
from sqlalchemy import DateTime

from datetime import datetime

from app.database.db import Base


class JobPost(Base):

    __tablename__ = "job_posts"

    id = Column(Integer, primary_key=True, index=True)

    image_path = Column(String)
    extracted_text = Column(String)

    result = Column(String)
    confidence = Column(Float)

    image_hash = Column(String)

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )