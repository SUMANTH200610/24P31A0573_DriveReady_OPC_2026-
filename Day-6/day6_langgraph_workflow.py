"""
Day 6 - Workflows, Planning & LangGraph Router (SmartLib)
Instead of one agent doing everything, a LangGraph workflow
classifies the student's intent and routes the message to a
specialist node: search, availability, borrow, policy or other.
"""
import os
import getpass
from typing import TypedDict, Literal
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END

load_dotenv()
if not os.environ.get("GROQ_API_KEY"):
    os.environ["GROQ_API_KEY"] = getpass.getpass("Enter your Groq API key: ")

classifier_llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0)
agent_llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2)

BOOKS = {
    "Python Programming": {"price": 499, "copies": 3},
    "Data Structures": {"price": 599, "copies": 2},
    "Artificial Intelligence": {"price": 799, "copies": 0},
    "Machine Learning": {"price": 899, "copies": 1},
    "Operating Systems": {"price": 699, "copies": 2},
}
POLICIES = {
    "days": "You can borrow a book for 14 days.",
    "fine": "The fine is Rs 10 per day after the due date.",
    "maximum": "A member can borrow a maximum of 3 books at a time.",
    "timings": "SmartLib is open 9 AM to 8 PM, Monday to Saturday. Closed on Sunday.",
    "renew": "A book can be renewed once for 7 more days if nobody reserved it.",
}


class LibraryState(TypedDict):
    message: str
    intent: str
    reply: str


class Intent(BaseModel):
    intent: Literal["search", "availability", "borrow", "policy", "other"] = Field(
        description="The student's intent")


def find_book(message):
    for title in BOOKS:
        if title.lower() in message.lower():
            return title
    return None


def classify(state):
    out = classifier_llm.with_structured_output(Intent).invoke(
        "Classify this library message into search, availability, borrow, "
        f"policy or other. Message: {state['message']}")
    return {"intent": out.intent}


def search(state):
    msg = state["message"].lower()
    hits = [t for t in BOOKS if any(w in t.lower() for w in msg.split() if len(w) > 3)]
    reply = "Books found: " + (", ".join(hits) if hits else "none in the catalogue.")
    return {"reply": reply}


def availability(state):
    title = find_book(state["message"])
    if not title:
        return {"reply": "Please tell me the exact book title."}
    info = BOOKS[title]
    return {"reply": f"{title}: {info['copies']} copy/copies available, price Rs {info['price']}."}


def borrow(state):
    title = find_book(state["message"])
    if not title:
        return {"reply": "Please tell me which book you want to borrow."}
    if BOOKS[title]["copies"] == 0:
        return {"reply": f"Sorry, {title} is not available right now. You can reserve it."}
    return {"reply": f"Borrow request noted for {title}. Loan period is 14 days."}


def policy(state):
    msg = state["message"].lower()
    for key, text in POLICIES.items():
        if key in msg or (key == "days" and "how many days" in msg) or \
           (key == "fine" and "late" in msg) or (key == "maximum" and "how many books" in msg):
            return {"reply": text}
    ans = agent_llm.invoke("You are a SmartLib policy assistant. Answer briefly: " + state["message"])
    return {"reply": ans.content}


def other(state):
    return {"reply": "I can help you search books, check availability, borrow books and answer library policy questions."}


def route(state):
    return state["intent"] if state["intent"] in ("search", "availability", "borrow", "policy", "other") else "other"


builder = StateGraph(LibraryState)
builder.add_node("classify", classify)
builder.add_node("search", search)
builder.add_node("availability", availability)
builder.add_node("borrow", borrow)
builder.add_node("policy", policy)
builder.add_node("other", other)
builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", route,
                              {"search": "search", "availability": "availability",
                               "borrow": "borrow", "policy": "policy", "other": "other"})
for node in ("search", "availability", "borrow", "policy", "other"):
    builder.add_edge(node, END)
app = builder.compile()


def run(msg):
    out = app.invoke({"message": msg, "intent": "", "reply": ""})
    print("Intent:", out["intent"])
    print("Reply:", out["reply"])


if __name__ == "__main__":
    run("Is Python Programming available?")
    run("I want to borrow Machine Learning.")
    run("What is the fine for a late return?")
    for step in app.stream({"message": "What are the library timings?", "intent": "", "reply": ""},
                           stream_mode="values"):
        print(step)
