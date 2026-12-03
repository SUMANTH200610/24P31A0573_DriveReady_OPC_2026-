"""Day 7 - app.py - Terminal runner for the SmartLib assistant.
Borrow requests pause the graph; the librarian types yes/no to resume."""
import uuid
from langgraph.types import Command
from graph import app

thread_id = str(uuid.uuid4())
config = {"configurable": {"thread_id": thread_id}}

print("SmartLib Assistant - type q to quit")
while True:
    msg = input("You: ").strip()
    if msg.lower() == "q":
        break
    result = app.invoke({"message": msg, "intent": "", "reply": "",
                         "request": None, "pending_request": None}, config)
    if result.get("__interrupt__"):
        print("Pending request:", result.get("pending_request"))
        answer = input("Librarian - approve this request? (yes/no): ").strip()
        result = app.invoke(Command(resume=answer), config)
    print("SmartLib:", result.get("reply", "Sorry, I could not process that request."))
