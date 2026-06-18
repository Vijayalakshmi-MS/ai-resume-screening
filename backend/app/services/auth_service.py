from sqlalchemy.orm import Session

from app.models.user import User
from app.core.security import hash_password

def get_user_by_email(
    db: Session,
    email: str
):

    return (
        db.query(User)
        .filter(
            User.email == email
        )
        .first()
    )


def create_user(db: Session, name: str, email: str, password: str, role: str = "CANDIDATE") -> User:
    user = User(
        name=name,
        email=email,
        password_hash=hash_password(password),
        role=role
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user