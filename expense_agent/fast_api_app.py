from fastapi import FastAPI
from app.agent import app as expense_app

# FastAPI server
fastapi_app = FastAPI(title="Ambient Expense Agent")

# Mount ADK app
fastapi_app.mount("/", expense_app)