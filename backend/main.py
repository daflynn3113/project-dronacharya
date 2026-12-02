from fastapi import FastAPI
from backend.ai.socratic_and_courseware import app as ai_app
from backend.rbac_workflows import app as rbac_app

app = FastAPI(title='Dronacharya Unified LMS API', version='0.1.0')

@app.get('/healthz')
def healthz() -> dict:
    return {'status': 'ok', 'service': 'dronacharya-api'}

app.mount('/rbac', rbac_app)
app.mount('/ai', ai_app)
