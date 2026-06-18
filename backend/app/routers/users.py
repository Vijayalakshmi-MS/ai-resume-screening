from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.dependencies import get_db, require_admin
from app.models.user import User
from app.schemas.user_schema import UserCreate
from app.services.auth_service import create_user, get_user_by_email
from sqlalchemy import text

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

# @router.post("/create-HR")
# def create_hr(db: Session = Depends(get_db)):
#     try:
#         existing = (
#             db.query(User)
#             .filter(User.email == "hr1@jman.com")
#             .first()
#         )

#         if existing:
#             return {"message": "HR person already exists"}

#         # Use create_user service to ensure password hashing and refresh
#         from app.services.auth_service import create_user

#         create_user(db, "HR Person", "hr1@jman.com", "Hr1@123", role="HR")
#         create_user(db, "HR Person 2", "hr2@jman.com", "Hr2@123", role="HR")

#         return {"message": "HR person created"}
#     except Exception as exc:
#         raise HTTPException(status_code=500, detail=f"Failed to create HR person: {exc}")


@router.post("/create-user")
def create_staff_user(
    request: UserCreate,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin)
):
    """
    Admin-only endpoint to create Staff members (HR, CTO) or Candidates with specific roles.
    """
    existing = get_user_by_email(db, request.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = create_user(db, request.name, request.email, request.password, role=request.role)

    return {"message": f"{request.role} user created successfully", "user_id": user.user_id}


@router.get("/")
def list_users(db: Session = Depends(get_db), _admin=Depends(require_admin)):
    users = db.query(User).all()
    return [{"user_id": u.user_id, "name": u.name, "email": u.email, "role": u.role} for u in users]


@router.get("/debug/password-hash")
def debug_password_hash(email: str, db: Session = Depends(get_db), _admin=Depends(require_admin)):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {"email": user.email, "password_hash": user.password_hash}


@router.get("/health/db")
def db_health(db: Session = Depends(get_db)):
    try:
        # simple query
        db.execute(text("SELECT 1"))
        return {"status": "ok"}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"DB health check failed: {exc}")