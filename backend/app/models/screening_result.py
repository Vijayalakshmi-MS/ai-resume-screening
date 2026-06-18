from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import Float
from sqlalchemy import Text
from sqlalchemy import ForeignKey

from app.core.database import Base

class ScreeningResult(Base):

    __tablename__ = "screening_results"

    result_id = Column(
        Integer,
        primary_key=True
    )

    candidate_id = Column(Integer, ForeignKey("candidates.candidate_id"), nullable=True)

    job_id = Column(Integer, ForeignKey("jobs.job_id"), nullable=True)

    semantic_score = Column(Float)

    experience_score = Column(Float)

    overall_score = Column(Float)

    rank = Column(Integer)

    ai_summary = Column(Text)

    recommendation = Column(Text)