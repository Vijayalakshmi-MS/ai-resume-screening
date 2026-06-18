import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# Ensure admin exists
print('Create admin...')
print(client.post('/users/create-admin').status_code, client.post('/users/create-admin').text)

# Create HR user via admin
print('Create admin login...')
login = client.post('/auth/login', data={'username':'admin1@jman.com','password':'Adm@123'})
print(login.status_code, login.text)
if login.status_code!=200:
    raise SystemExit('admin login failed')

token = login.json()['access_token']
headers = {'Authorization': f'Bearer {token}'}

print('Create HR user (admin-protected)')
resp = client.post('/users/create-user', headers=headers, json={'name':'HR Person','email':'hr1@company.com','password':'Hr@123','role':'HR'})
print(resp.status_code, resp.text)

# Wait: register-candidate creates CANDIDATE role; to create HR we will create via create_user service directly using admin-only endpoint create-admin2 as template
print('Creating HR directly via admin service...')
# Call create_admin2 replaced to create HR? For now call create_admin2 (it creates admin2). We'll directly insert HR via users.create-admin2-like approach

# Create job as HR: first create HR user (we need user with role HR). We'll create HR using a temporary endpoint by reusing create_user via service
from app.core.dependencies import get_db
from app.services.auth_service import create_user
from app.core.database import SessionLocal

db = SessionLocal()
try:
    hr = create_user(db, 'HR Person', 'hr1@company.com', 'Hr@123', role='HR')
    print('HR user created:', hr.email)
finally:
    db.close()

# Login as HR
print('HR login...')
resp = client.post('/auth/login', data={'username':'hr1@company.com','password':'Hr@123'})
print(resp.status_code, resp.text)
if resp.status_code!=200:
    raise SystemExit('HR login failed')
hr_token = resp.json()['access_token']
hr_headers = {'Authorization': f'Bearer {hr_token}'}

# HR creates a job
print('HR creates job...')
job_payload = {'title':'Backend Engineer','coe':'ENG','description_text':'Develop APIs','status':'OPEN','min_exp_years':2}
resp = client.post('/jobs/', headers=hr_headers, json=job_payload)
print(resp.status_code, resp.text)
job_id = resp.json()['job_id']

# Create candidate user and candidate profile
from app.services.auth_service import create_user
from app.core.database import SessionLocal

db = SessionLocal()
try:
    cand = create_user(db, 'Candidate One', 'cand1@example.com', 'Cand@123', role='CANDIDATE')
    from app.models.candidate import Candidate
    c = Candidate(name='Candidate One', email='cand1@example.com', phone='123456', linkedin_url='')
    db.add(c)
    db.commit()
    db.refresh(c)
    print('Candidate record created:', c.candidate_id)
finally:
    db.close()

# Candidate login
resp = client.post('/auth/login', data={'username':'cand1@example.com','password':'Cand@123'})
print('Candidate login', resp.status_code, resp.text)
cand_token = resp.json()['access_token']
cand_headers = {'Authorization': f'Bearer {cand_token}'}

# Candidate list jobs
resp = client.get('/jobs/')
print('Jobs list', resp.status_code, resp.text)

# Candidate apply to job
resp = client.post(f'/jobs/{job_id}/apply', headers=cand_headers)
print('Apply', resp.status_code, resp.text)

# HR runs match
resp = client.post(f'/screening/jobs/{job_id}/match', headers=hr_headers)
print('Match', resp.status_code, resp.text)

# CTO creation and login
from app.core.database import SessionLocal

db = SessionLocal()
try:
    cto = create_user(db, 'CTO Person', 'cto@company.com', 'Cto@123', role='CTO')
    print('CTO created')
finally:
    db.close()

resp = client.post('/auth/login', data={'username':'cto@company.com','password':'Cto@123'})
print('CTO login', resp.status_code, resp.text)
cto_token = resp.json().get('access_token')
cto_headers = {'Authorization': f'Bearer {cto_token}'}

# CTO views results (get first result id via DB)
from app.core.database import SessionLocal
from app.models.screening_result import ScreeningResult

db = SessionLocal()
try:
    res = db.query(ScreeningResult).first()
    print('Screening result in DB', res.result_id)
    rid = res.result_id
finally:
    db.close()

resp = client.get(f'/screening/results/{rid}', headers=cto_headers)
print('CTO view result', resp.status_code, resp.text)
