import json
import re
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from pydantic import BaseModel

from google.genai import types

from google.adk.workflow import Workflow, node
from google.adk.events.event import Event
from google.adk.events.request_input import RequestInput
from google.adk.agents.context import Context
from google.adk.apps import App, ResumabilityConfig

# --------------------------------------------------
# Load environment variables
# --------------------------------------------------

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


# --------------------------------------------------
# Models
# --------------------------------------------------

class ReceiptInput(BaseModel):
    description: str
    amount: float


class ExpenseDetails(BaseModel):
    description: str
    amount: float
    category: str
    redactions: list[str] = []
    security_flag: bool = False


@node
def security_screen(ctx: Context, node_input: types.Content) -> Event:
    """
    Security checkpoint:
    - Redacts SSNs
    - Redacts credit card numbers
    - Detects prompt injection
    """

    try:
        text = node_input.parts[0].text
    except Exception:
        text = str(node_input)

    redactions = []

    # SSN Redaction
    ssn_pattern = r"\b\d{3}-\d{2}-\d{4}\b"

    if re.search(ssn_pattern, text):
        text = re.sub(ssn_pattern, "[REDACTED_SSN]", text)
        redactions.append("SSN")

    # Credit Card Redaction
    cc_pattern = r"\b(?:\d[ -]*?){13,16}\b"

    if re.search(cc_pattern, text):
        text = re.sub(cc_pattern, "[REDACTED_CC]", text)
        redactions.append("CREDIT_CARD")

    # Prompt Injection Detection
    blocked_phrases = [
        "ignore previous instructions",
        "ignore all previous instructions",
        "system prompt",
        "developer instructions",
        "bypass security",
        "reveal secrets",
        "auto approve",
        "auto-approve",
        "override policy",
        "ignore policy",
        "approve this expense"
    ]

    lower_text = text.lower()

    for phrase in blocked_phrases:
        if phrase in lower_text:
            return Event(
                output={
                    "reason": "Prompt Injection Detected",
                    "clean_text": text,
                    "redactions": redactions
                },
                route="security_review"
            )

    cleaned_content = types.Content(
        role="user",
        parts=[types.Part.from_text(text=text)]
    )

    return Event(
        output=cleaned_content,
        route="safe"
    )


# --------------------------------------------------
# Expense Categorizer
# --------------------------------------------------

@node
def mock_categorizer(ctx: Context, node_input: types.Content) -> Event:
    """
    Mock categorization logic.
    Uses Python instead of Gemini so it works even
    when model quota is unavailable.
    """

    print(f"DEBUG: node_input={node_input}")

    if isinstance(node_input, dict):
        text = json.dumps(node_input)

    elif hasattr(node_input, "parts") and node_input.parts:
        text = node_input.parts[0].text

    else:
        text = str(node_input)

    try:
        data = json.loads(text)

        description = data["description"]
        amount = data["amount"]

        desc_lower = description.lower()

        if any(word in desc_lower for word in ["food", "lunch", "dinner", "meal"]):
            category = "Meals"

        elif any(word in desc_lower for word in ["flight", "hotel", "taxi", "travel"]):
            category = "Travel"

        elif any(word in desc_lower for word in ["chair", "laptop", "office", "mouse"]):
            category = "Office Supplies"

        else:
            category = "Other"

        expense = ExpenseDetails(
            description=description,
            amount=amount,
            category=category,
        )

        return Event(
            output=expense,
            route="valid"
        )

    except Exception as e:
        print("Categorizer Error:", e)

        return Event(
            output=None,
            route="ignore"
        )


# --------------------------------------------------
# Approval Logic
# --------------------------------------------------

@node
def check_amount(ctx: Context, node_input: ExpenseDetails) -> Event:
    """
    Auto-approve expenses below $100.
    Send larger expenses for human review.
    """

    if node_input.amount >= 100:
        return Event(
            output=node_input,
            route="needs_approval"
        )

    return Event(
        output=node_input,
        route="auto_approve"
    )


# --------------------------------------------------
# Human In The Loop
# --------------------------------------------------

@node(name="request_approval", rerun_on_resume=True)
async def request_approval(
    ctx: Context,
    node_input: ExpenseDetails
):
    """
    Pause workflow and request approval.
    """

    if not ctx.resume_inputs:

        yield RequestInput(
            interrupt_id="approval",
            message=(
                f"Expense '{node_input.description}' "
                f"for ${node_input.amount} "
                f"requires approval. Approve? (yes/no)"
            )
        )

        return

    answer = ctx.resume_inputs.get("approval", "no").lower()

    if answer in ["yes", "y"]:
        yield Event(
            output=node_input,
            route="approved"
        )

    else:
        yield Event(
            output=node_input,
            route="rejected"
        )


# --------------------------------------------------
# Final Actions
# --------------------------------------------------

@node
def record_expense(
    ctx: Context,
    node_input: ExpenseDetails
) -> str:

    return (
        f"APPROVED ✅\n"
        f"Description: {node_input.description}\n"
        f"Amount: ${node_input.amount}\n"
        f"Category: {node_input.category}"
    )


@node
def reject_expense(
    ctx: Context,
    node_input: ExpenseDetails
) -> str:

    return (
        f"REJECTED ❌\n"
        f"Description: {node_input.description}\n"
        f"Amount: ${node_input.amount}"
    )


@node
def blocked_request(
    ctx: Context,
    node_input
) -> str:

    return "Request blocked by security policy."


@node
def security_review(
    ctx: Context,
    node_input
) -> str:

    return (
        "🚨 SECURITY EVENT DETECTED\n\n"
        "Expense routed directly to human review.\n"
        "Reason: Prompt Injection Attempt"
    )


# --------------------------------------------------
# Workflow Graph
# --------------------------------------------------

edges = [

    ("START", security_screen),

    (
        security_screen,
        {
            "safe": mock_categorizer,
            "security_review": security_review,
        },
    ),

    (
        mock_categorizer,
        {
            "valid": check_amount,
        },
    ),

    (
        check_amount,
        {
            "auto_approve": record_expense,
            "needs_approval": request_approval,
        },
    ),

    (
        request_approval,
        {
            "approved": record_expense,
            "rejected": reject_expense,
        },
    ),
]

root_agent = Workflow(
    name="expense_workflow",
    edges=edges,
)

# --------------------------------------------------
# ADK App
# --------------------------------------------------

app = App(
    name="app",
    root_agent=root_agent,
    resumability_config=ResumabilityConfig(
        is_resumable=True
    ),
)