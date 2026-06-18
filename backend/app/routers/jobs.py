from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.dependencies import get_db, require_hr, require_candidate, get_current_user, require_cto
from app.models.job import Job
from app.models.application import Application
from app.models.candidate import Candidate
from app.schemas.job_schema import JobCreate, JobOut

router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"]
)


@router.post("/", response_model=JobOut)
def create_job(request: JobCreate, db: Session = Depends(get_db), _hr=Depends(require_hr)):
    job = Job(
        title=request.title,
        coe=request.coe,
        description_text=request.description_text,
        status=request.status,
        min_exp_years=request.min_exp_years,
    )

    db.add(job)
    db.commit()
    db.refresh(job)

    return job


@router.get("/", response_model=List[JobOut])
def list_jobs(db: Session = Depends(get_db)):
    jobs = db.query(Job).all()
    return jobs


@router.get("/{job_id}", response_model=JobOut)
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.job_id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.post("/{job_id}/apply")
def apply_job(job_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    # require that current_user is candidate
    if getattr(current_user, "role", None) != "CANDIDATE":
        raise HTTPException(status_code=403, detail="Only candidates can apply")

    candidate = db.query(Candidate).filter(Candidate.email == current_user.email).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate profile not found")

    application = Application(candidate_id=candidate.candidate_id, job_id=job_id)
    db.add(application)
    db.commit()
    db.refresh(application)

    return {"message": "Applied", "application_id": application.application_id}


@router.get("/{job_id}/applications")
def list_applications(job_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    # HR or CTO can view applications for a job
    if getattr(current_user, "role", None) not in ("HR", "CTO"):
        raise HTTPException(status_code=403, detail="HR or CTO privileges required")

    apps = db.query(Application).filter(Application.job_id == job_id).all()
    results = []
    for a in apps:
        cand = db.query(Candidate).filter(Candidate.candidate_id == a.candidate_id).first()
        results.append({"application_id": a.application_id, "candidate": {"name": cand.name, "email": cand.email}, "applied_at": str(a.applied_at)})

    return results