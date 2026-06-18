import logging
from dotenv import load_dotenv

from google.adk.artifacts import InMemoryArtifactService
from fastapi import FastAPI

from app.agent import app as adk_app
from app.app_utils.telemetry import setup_telemetry

load_dotenv()


# -------------------------
# SIMPLE LOCAL RUNTIME
# -------------------------
class AgentRuntime:
    def __init__(self):
        self.artifact_service = InMemoryArtifactService()
        self.logger = logging.getLogger("expense-agent")

    def set_up(self):
        setup_telemetry()
        logging.basicConfig(level=logging.INFO)
        self.logger.info("Running in LOCAL MODE (no Vertex AI)")

    def clone(self):
        return self


agent_runtime = AgentRuntime()
agent_runtime.set_up()


# -------------------------
# FASTAPI WRAPPER (IMPORTANT)
# -------------------------
app = FastAPI()


@app.get("/")
def health():
    return {"status": "running"}


# expose runtime (optional for ADK UI compatibility)
app.state.agent_runtime = agent_runtime
app.state.adk_app = adk_app