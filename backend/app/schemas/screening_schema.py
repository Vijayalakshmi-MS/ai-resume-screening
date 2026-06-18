from pydantic import BaseModel
from typing import Optional


class ScreeningResultOut(BaseModel):
	result_id: int
	semantic_score: Optional[float]
	experience_score: Optional[float]
	overall_score: Optional[float]
	rank: Optional[int]
	ai_summary: Optional[str]
	recommendation: Optional[str]

	class Config:
		from_attributes = True

