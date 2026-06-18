from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException

from sqlalchemy.orm import Session

from app.schemas.auth_schema import (
    LoginRequest
)

from app.core.dependencies import (
    get_db
)

from app.core.security import (
    verify_password,
    create_access_token
)

from app.services.auth_service import (
    get_user_by_email
)
from app.services.auth_service import create_user
from app.models.candidate import Candidate
from app.core.database import SessionLocal

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


from pydantic import BaseModel

class CandidateRegister(BaseModel):
    name: str
    email: str
    password: str

@router.post("/register")
def register_candidate(request: CandidateRegister):
    # public registration for candidates
    db = SessionLocal()
    try:
        existing = get_user_by_email(db, request.email)
        if existing:
            raise HTTPException(status_code=400, detail="Email already registered")

        user = create_user(db, request.name, request.email, request.password, role="CANDIDATE")
        cand = Candidate(name=request.name, email=request.email, phone="", linkedin_url="")
        db.add(cand)
        db.commit()

        return {"message": "Candidate registered", "user_id": user.user_id}
    finally:
        db.close()

from fastapi.security import OAuth2PasswordRequestForm

@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):

    user = get_user_by_email(
        db,
        form_data.username
    )

    if not user:

        raise HTTPException(
            status_code=401,
            detail="Invalid email"
        )

    if not verify_password(
        form_data.password,
        user.password_hash
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid password"
        )

    # Deny login for certain company staff roles
    denied_roles = {"SOFTWARE_ENGINEER", "SENIOR_SOFTWARE_ENGINEER", "SOLUTION_ENABLER"}
    if getattr(user, "role", None) in denied_roles:
        raise HTTPException(status_code=403, detail="Role not permitted to login")

    token = create_access_token(
        {
            "sub": user.email,
            "role": user.role
        }
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }