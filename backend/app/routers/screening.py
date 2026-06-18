from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.dependencies import get_db, require_hr, require_cto
from app.models.application import Application
from app.models.screening_result import ScreeningResult
from app.models.candidate import Candidate

router = APIRouter(
    prefix="/screening",
    tags=["Screening"]
)


def _simple_score(candidate: Candidate) -> float:
    # placeholder scoring: length of name (dummy)
    return float(len(candidate.name or ""))


@router.post("/jobs/{job_id}/match")
def match_job(job_id: int, db: Session = Depends(get_db), _hr=Depends(require_hr)):
    # find all applications for job
    apps = db.query(Application).filter(Application.job_id == job_id).all()
    if not apps:
        return {"message": "No applications"}

    results = []
    for a in apps:
        cand = db.query(Candidate).filter(Candidate.candidate_id == a.candidate_id).first()
        score = _simple_score(cand)
        res = ScreeningResult(
            candidate_id=cand.candidate_id,
            job_id=job_id,
            semantic_score=score,
            experience_score=0.0,
            overall_score=score,
            rank=0,
            ai_summary="auto",
            recommendation=("selected" if score > 2 else "not_selected")
        )
        db.add(res)
        db.commit()
        db.refresh(res)
        results.append({"application_id": a.application_id, "result_id": res.result_id, "recommendation": res.recommendation})

    return results


@router.get("/results/{result_id}")
def get_result(result_id: int, db: Session = Depends(get_db), _cto=Depends(require_cto)):
    res = db.query(ScreeningResult).filter(ScreeningResult.result_id == result_id).first()
    if not res:
        raise HTTPException(status_code=404, detail="Result not found")
    return res