"""Day 8 - app.py - Terminal runner for the SmartLib multi-agent team,
with logging and a recursion limit as guardrails."""
import logging
import uuid
from langgraph.types import Command
from langgraph.errors import GraphRecursionError
from team import team

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
                    handlers=[logging.FileHandler("team.log"), logging.StreamHandler()])
logger = logging.getLogger("smartlib")

print("SmartLib Team - type q to quit")
while True:
    msg = input("You: ").strip()
    if msg.lower() == "q":
        break
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    try:
        result = team.invoke({"message": msg, "intent": "", "reply": "", "request": None,
                              "pending_request": None, "done": [], "next": "", "post": ""},
                             config, {"recursion_limit": 15})
        if result.get("__interrupt__"):
            logger.info("Paused for librarian approval: %s", result.get("pending_request"))
            print("Pending request:", result.get("pending_request"))
            answer = input("Librarian - approve? (yes/no): ").strip()
            result = team.invoke(Command(resume=answer), config, {"recursion_limit": 15})
        print("SmartLib:", result.get("reply", "Thanks! We will get back to you."))
        logger.info("Supervisor finished. Reply: %s", result.get("reply"))
    except GraphRecursionError:
        print("The team went in circles. Please rephrase your request.")
    except Exception as e:
        logger.exception("Team failed")
        print("Something went wrong:", e)
