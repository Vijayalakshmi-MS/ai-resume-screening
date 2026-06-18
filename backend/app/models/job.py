from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Text

from app.core.database import Base

class Job(Base):

    __tablename__ = "jobs"

    job_id = Column(
        Integer,
        primary_key=True
    )

    title = Column(String)

    coe = Column(String)

    description_text = Column(Text)

    status = Column(String)

    min_exp_years = Column(Integer)