import asyncio

from app.agent import app
from google.adk.runners import InMemoryRunner
from google.genai import types


async def main():
    runner = InMemoryRunner(app=app)

    # Create session
    session = await runner.session_service.create_session(
        app_name="ambient-expense-agent",
        user_id="test_user"
    )

    print("Session Created:", session.id)

    print("\n--- FIRST RUN (Submitting Expense) ---")

    async for event in runner.run_async(
        user_id="test_user",
        session_id=session.id,
        new_message=types.Content(
            role="user",
            parts=[
                types.Part.from_text(
                    text='{"description": "Team lunch at pizza place", "amount": 50.0}'
                )
            ]
        )
    ):
        print("EVENT:", event)

        if getattr(event, "request_input", None):
            print("\n=== HUMAN APPROVAL REQUIRED ===")
            print("Message:", event.request_input.message)
            print("Interrupt ID:", event.request_input.interrupt_id)

        elif getattr(event, "output", None) is not None:
            print("OUTPUT:", event.output)

    print("\n--- SESSION STATE ---")

    sess = await runner.session_service.get_session(
        app_name="ambient-expense-agent",
        user_id="test_user",
        session_id=session.id,
    )

    print("\n--- SECOND RUN (Approving Expense) ---")

    async for event in runner.run_async(
        user_id="test_user",
        session_id=session.id,
        new_message=types.Content(
            role="user",
            parts=[
                types.Part.from_text(text="yes")
            ]
        )
    ):
        print("EVENT:", event)

        if getattr(event, "output", None) is not None:
            print("OUTPUT:", event.output)


if __name__ == "__main__":
    asyncio.run(main())