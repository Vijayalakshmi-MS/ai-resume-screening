import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

resp = client.post('/users/create-admin')
print(resp.status_code, resp.text)

resp = client.post('/auth/login', json={'email':'admin1@jman.com','password':'Adm@123'})
print(resp.status_code, resp.text)
if resp.status_code != 200:
    raise SystemExit('Login failed')

token = resp.json().get('access_token')
headers = {'Authorization': f'Bearer {token}'}

resp = client.post('/users/create-admin2', headers=headers)
print(resp.status_code, resp.text)

resp = client.get('/users/', headers=headers)
print(resp.status_code, resp.text)

resp = client.get('/users/health/db')
print(resp.status_code, resp.text)
