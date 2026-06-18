import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.core.database import SessionLocal
from app.services.auth_service import create_user, get_user_by_email

def ensure_user(name, email, password, role):
	db = SessionLocal()
	try:
		existing = get_user_by_email(db, email)
		if existing:
			print(f"User {email} already exists")
			return existing
		u = create_user(db, name, email, password, role=role)
		print(f"Created {role} {email}")
		return u
	finally:
		db.close()


if __name__ == '__main__':
	# Admins
	ensure_user('Administrator 1', 'admin1@jman.com', 'Adm1@123', 'ADMIN')
	ensure_user('Administrator 2', 'admin2@jman.com', 'Adm2@123', 'ADMIN')

	# HR
	ensure_user('HR Person', 'hr1@jman.com', 'Hr1@123', 'HR')

	# CTO
	ensure_user('CTO Person', 'cto@jman.com', 'Cto@123', 'CTO')

	# Blocked staff roles (emails with @jman.com as requested)
	ensure_user('Software Engineer', 'se1@jman.com', 'Pwd@123', 'SOFTWARE_ENGINEER')
	ensure_user('Senior Software Engineer', 'sse1@jman.com', 'Pwd@123', 'SENIOR_SOFTWARE_ENGINEER')
	ensure_user('Solution Enabler', 'sole2@jman.com', 'Pwd@123', 'SOLUTION_ENABLER')

	# Candidates (keep domain different)
	ensure_user('Candidate One', 'cand1@example.com', 'Cand@123', 'CANDIDATE')
	ensure_user('Candidate Two', 'cand2@example.com', 'Cand@123', 'CANDIDATE')

	

