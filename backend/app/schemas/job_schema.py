from pydantic import BaseModel
from typing import Optional


class JobCreate(BaseModel):
	title: str
	coe: Optional[str] = None
	description_text: Optional[str] = None
	status: Optional[str] = "OPEN"
	min_exp_years: Optional[int] = 0


class JobOut(BaseModel):
	job_id: int
	title: str
	coe: Optional[str]
	description_text: Optional[str]
	status: Optional[str]
	min_exp_years: Optional[int]

	class Config:
		from_attributes = True
