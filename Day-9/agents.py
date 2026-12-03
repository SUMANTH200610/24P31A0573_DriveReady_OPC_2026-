"""Day 9 - agents.py - The SmartLib worker agents (Day 8 team +
an email notification to the librarian after a save).
catalog_agent  : search + availability (with FAQ help)
info_agent     : policy / general library information
librarian_approval: pauses for a human yes/no (interrupt)
operations     : saves an approved borrow request
decline        : polite refusal after a no"""
from typing import TypedDict, Literal
from pydantic import BaseModel, Field
from langgraph.types import interrupt
from langchain.messages import HumanMessage
import os
from tools import (llm, BOOKS, find_book, save_borrow_request, send_email,
                   search_books, check_availability, search_library_faq)
from langchain.agents import create_agent


class AgentState(TypedDict):
    message: str
    intent: str
    reply: str
    request: dict | None
    pending_request: dict | None
    done: list


class Intent(BaseModel):
    intent: Literal["search", "availability", "borrow", "policy", "other"]


class BorrowCheck(BaseModel):
    member_name: str = Field(default="Student", description="Member name")
    book_title: str = Field(description="Book title requested")
    copies: int = Field(default=1, description="Copies requested")
    borrow_date: str = Field(default="today", description="Borrow date")


catalog_tools = create_agent(llm, [search_books, check_availability, search_library_faq],
                             system_prompt="You are the SmartLib catalog agent. "
                                           "Answer only using the tools. Never guess.")


def catalog_agent(state):
    title = find_book(state["message"])
    if title and BOOKS[title]["copies"] == 0 and "borrow" in state["message"].lower():
        return {"reply": f"Sorry, {title} is not available right now. You can reserve it.",
                "pending_request": None, "done": state.get("done", []) + ["catalog"]}
    result = catalog_tools.invoke({"messages": [HumanMessage(content=state["message"])]})
    reply = result["messages"][-1].content
    pending = None
    if "borrow" in state["message"].lower() and title:
        try:
            out = llm.with_structured_output(BorrowCheck).invoke(
                "Extract borrow details as JSON from: " + state["message"])
            pending = out.model_dump()
            pending["book_title"] = title
            reply = "Your borrow request is waiting for librarian approval."
        except Exception:
            pending = None
    return {"reply": reply, "pending_request": pending,
            "done": state.get("done", []) + ["catalog"]}


def info_agent(state):
    ans = llm.invoke("You are the SmartLib information agent. Answer policy and general "
                     "library questions briefly. Rules: borrow 14 days, fine Rs 10 per day, "
                     "max 3 books, open 9 AM to 8 PM Mon-Sat, closed Sunday. Question: "
                     + state["message"])
    return {"reply": ans.content, "done": state.get("done", []) + ["info"]}


def librarian_approval(state):
    answer = interrupt("Approve this borrow request? (yes/no)")
    ok = str(answer).lower().startswith("y")
    return {"request": state.get("pending_request") if ok else None,
            "reply": "approved" if ok else "declined"}


def operations(state):
    save_borrow_request(state["request"])
    admin = os.environ.get("LIBRARIAN_EMAIL")
    if admin:
        r = state["request"]
        send_email(admin, "New SmartLib borrow request",
                   f"Member: {r['member_name']}\nBook: {r['book_title']}\n"
                   f"Copies: {r['copies']}\nDate: {r['borrow_date']}")
    return {"reply": f"Borrow request saved for {state['request']['book_title']}. "
                     "Please collect it from the circulation desk."}


def decline(state):
    return {"reply": "Sorry, the librarian declined this borrow request."}
