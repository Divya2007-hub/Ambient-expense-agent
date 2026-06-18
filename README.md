# 💸 Ambient Expense Approval Agent

An event-driven expense management agent built with **Google ADK 2.0**, **Agents CLI**, and **Gemini**.

The agent automatically processes incoming expense reports, approves low-value expenses instantly, and routes high-value expenses for review through a human-in-the-loop workflow.

---

## 🚀 Features

* Event-driven expense processing
* ADK 2.0 Graph Workflow architecture
* Automatic approval for expenses below $100
* Human-in-the-loop approval flow for high-value expenses
* Security screening before processing
* Configurable approval threshold
* Local testing with Agents CLI and ADK

---

## 🏗️ Workflow

```text
Expense Event
      ↓
Security Screen
      ↓
Expense Categorization
      ↓
Amount Check
      ↓
 < $100                ≥ $100
      ↓                    ↓
Auto Approve      Human Approval
      ↓                    ↓
Record Outcome   Approve / Reject
```

---

## 📁 Project Structure

```text
ambient-expense-agent/
├── app/
│   ├── agent.py
│   ├── agent_runtime_app.py
│   └── app_utils/
├── expense_agent/
│   └── config.py
├── tests/
├── test_agent.py
├── README.md
└── pyproject.toml
```

---

## ⚙️ Configuration

```python
THRESHOLD_AMOUNT = 100.0
MODEL_NAME = "gemini-3.1-flash-lite"
```

---

## 🧪 Local Testing

Install dependencies:

```bash
agents-cli install
```

Run the agent:

```bash
agents-cli playground
```

Run tests:

```bash
uv run pytest
```

---

## 📌 Example Output

```text
APPROVED ✅

Description: Team lunch at pizza place
Amount: $50.0
Category: Meals
```

---

## 🛠️ Built With

* Google ADK 2.0
* Agents CLI
* Gemini Models
* Python 3.11
* uv Package Manager

---

## 📚 Learning Outcomes

This project was developed while exploring:

* Graph-based AI workflows
* Human-in-the-loop agent design
* Secure AI application development
* Event-driven agent architectures
* Agent testing and evaluation
* Google ADK 2.0 Workflow API

```
```
