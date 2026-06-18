from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user
from app.models.resume import Resume
from app.models.candidate import Candidate
from app.models.application import Application
from app.models.screening_result import ScreeningResult

router = APIRouter(
    prefix="/resumes",
    tags=["Resumes"]
)


@router.post("/upload")
def upload_resume(job_id: int, parsed_text: str, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    # Only candidates can upload
    if getattr(current_user, "role", None) != "CANDIDATE":
        raise HTTPException(status_code=403, detail="Only candidates can upload resumes")

    cand = db.query(Candidate).filter(Candidate.email == current_user.email).first()
    if not cand:
        raise HTTPException(status_code=404, detail="Candidate profile not found")

    resume = Resume(candidate_id=cand.candidate_id, job_id=job_id, parsed_text=parsed_text)
    db.add(resume)
    db.commit()
    db.refresh(resume)

    # auto create application if not exist
    existing_app = db.query(Application).filter(Application.candidate_id == cand.candidate_id, Application.job_id == job_id).first()
    if not existing_app:
        app_rec = Application(candidate_id=cand.candidate_id, job_id=job_id)
        db.add(app_rec)
        db.commit()

    return {"message": "Resume uploaded", "resume_id": resume.resume_id}


@router.get("/application/status")
def application_status(job_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    if getattr(current_user, "role", None) != "CANDIDATE":
        raise HTTPException(status_code=403, detail="Only candidates can view application status")

    cand = db.query(Candidate).filter(Candidate.email == current_user.email).first()
    if not cand:
        raise HTTPException(status_code=404, detail="Candidate profile not found")

    app = db.query(Application).filter(Application.candidate_id == cand.candidate_id, Application.job_id == job_id).first()
    if not app:
        return {"status": "not_applied"}

    # check screening result — simple: latest screening result
    res = db.query(ScreeningResult).filter(ScreeningResult.candidate_id == cand.candidate_id, ScreeningResult.job_id == job_id).first()
    if res:
        return {"status": "screened", "recommendation": res.recommendation, "score": res.overall_score}
    return {"status": "applied"}


@router.get("/shortlist/emails")
def shortlisted_emails(job_id: int, db: Session = Depends(get_db)):
    # Return emails of candidates recommended as selected for a job
    # This joins screening_results and applications via simplistic approach
    from sqlalchemy import text

    q = text("SELECT c.email FROM candidates c JOIN applications a ON c.candidate_id = a.candidate_id JOIN screening_results s ON s.candidate_id = c.candidate_id AND s.job_id = a.job_id WHERE a.job_id = :job_id AND s.recommendation = 'selected'")
    rows = db.execute(q, {"job_id": job_id}).fetchall()
    emails = [r[0] for r in rows]
    return {"emails": emails}