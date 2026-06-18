from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import Text
from sqlalchemy import ForeignKey

from app.core.database import Base

class Resume(Base):

    __tablename__ = "resumes"

    resume_id = Column(
        Integer,
        primary_key=True
    )

    candidate_id = Column(
        Integer,
        ForeignKey(
            "candidates.candidate_id"
        )
    )

    job_id = Column(
        Integer,
        ForeignKey(
            "jobs.job_id"
        )
    )

    parsed_text = Column(Text)