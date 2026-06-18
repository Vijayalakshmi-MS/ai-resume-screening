from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String

from app.core.database import Base

class Candidate(Base):

    __tablename__ = "candidates"

    candidate_id = Column(
        Integer,
        primary_key=True
    )

    name = Column(String)

    email = Column(String)

    phone = Column(String)

    linkedin_url = Column(String)