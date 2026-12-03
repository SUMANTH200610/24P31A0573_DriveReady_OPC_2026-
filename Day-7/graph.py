"""Day 7 - graph.py - LangGraph workflow with librarian approval.
Flow: classify -> search / availability / policy / borrow
Borrow goes to a human approval step (interrupt) before saving."""
from typing import TypedDict, Literal
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.types import Command, interrupt
from langgraph.checkpoint.memory import MemorySaver
from tools import llm, BOOKS, RULES, find_book, save_borrow_request


class AgentState(TypedDict):
    message: str
    intent: str
    reply: str
    request: dict | None
    pending_request: dict | None


class Intent(BaseModel):
    intent: Literal["search", "availability", "borrow", "policy", "other"]


class BorrowDetails(BaseModel):
    member_name: str = Field(description="Member name in the message, or 'Student'")
    book_title: str = Field(description="Exact book title from the catalogue")
    copies: int = Field(default=1, description="Copies requested")
    borrow_date: str = Field(default="today", description="Borrow date in the message")


def classify(state):
    out = llm.with_structured_output(Intent).invoke(
        "Classify this library message into search, availability, borrow, policy or other: "
        + state["message"])
    return {"intent": out.intent}


def search(state):
    msg = state["message"].lower()
    hits = [t for t in BOOKS if any(w in t.lower() for w in msg.split() if len(w) > 3)]
    return {"reply": "Books found: " + (", ".join(hits) if hits else "none in the catalogue.")}


def availability(state):
    title = find_book(state["message"])
    if not title:
        return {"reply": "Please tell me the exact book title."}
    info = BOOKS[title]
    return {"reply": f"{title}: {info['copies']} copy/copies available, price Rs {info['price']}."}


def policy(state):
    ans = llm.invoke(f"You are a SmartLib policy assistant. Rules: borrow {RULES['borrow_days']} days, "
                     f"fine Rs {RULES['fine_per_day']} per day, max {RULES['max_books']} books. "
                     "Answer briefly: " + state["message"])
    return {"reply": ans.content}


def borrow(state):
    title = find_book(state["message"])
    if not title:
        return {"reply": "Please tell me which book you want to borrow."}
    if BOOKS[title]["copies"] == 0:
        return {"reply": f"Sorry, {title} is not available right now. You can reserve it."}
    out = llm.with_structured_output(BorrowDetails).invoke(
        "Extract the borrow details from this message: " + state["message"])
    req = out.model_dump()
    req["book_title"] = title
    return {"pending_request": req,
            "reply": "Your borrow request is waiting for librarian approval."}


def approve(state):
    answer = interrupt("Approve this borrow request? (yes/no)")
    return {"request": state.get("pending_request") if str(answer).lower().startswith("y") else None}


def save(state):
    save_borrow_request(state["request"])
    return {"reply": f"Borrow request approved and saved for {state['request']['book_title']}."}


def decline(state):
    return {"reply": "Sorry, the librarian declined this borrow request."}


def other(state):
    return {"reply": "I can help you search books, check availability, borrow books and answer policy questions."}


def route(state):
    return state["intent"] if state["intent"] in ("search", "availability", "borrow", "policy", "other") else "other"


def route_after_approve(state):
    return "save" if state.get("request") else "decline"


builder = StateGraph(AgentState)
for name, fn in [("classify", classify), ("search", search), ("availability", availability),
                 ("borrow", borrow), ("policy", policy), ("approve", approve),
                 ("save", save), ("decline", decline), ("other", other)]:
    builder.add_node(name, fn)
builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", route,
                              {"search": "search", "availability": "availability",
                               "borrow": "borrow", "policy": "policy", "other": "other"})
# borrow node fills pending_request, then approval runs
builder.add_edge("borrow", "approve")
builder.add_conditional_edges("approve", route_after_approve, {"save": "save", "decline": "decline"})
for node in ("search", "availability", "policy", "save", "decline", "other"):
    builder.add_edge(node, END)
app = builder.compile(checkpointer=MemorySaver())
