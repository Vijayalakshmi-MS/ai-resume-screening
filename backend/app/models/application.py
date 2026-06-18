from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import ForeignKey
from sqlalchemy import DateTime
from sqlalchemy.sql import func

from app.core.database import Base


class Application(Base):

    __tablename__ = "applications"

    application_id = Column(Integer, primary_key=True)

    candidate_id = Column(Integer, ForeignKey("candidates.candidate_id"))

    job_id = Column(Integer, ForeignKey("jobs.job_id"))

    applied_at = Column(DateTime, default=func.now())
