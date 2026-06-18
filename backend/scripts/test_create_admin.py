import sys
from pathlib import Path

# Ensure backend package is importable when running this script
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

resp = client.post("/users/create-admin")
print("status_code:", resp.status_code)
print("response:", resp.text)

# print JSON if possible
try:
    print("json:", resp.json())
except Exception:
    pass
