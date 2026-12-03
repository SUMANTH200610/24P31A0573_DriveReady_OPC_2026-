"""Day 9 - team.py - Supervisor team, same structure as Day 8.
Only tools.py (Sheets + Gmail) and the entry point (bot.py) change.
Code rules run first (finished / approved states), the LLM supervisor
decides only when a rule does not apply."""
import os
from typing import TypedDict, Literal
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from agents import catalog_agent, info_agent, librarian_approval, operations, decline

load_dotenv()
supervisor_llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0)


class TeamState(TypedDict):
    message: str
    intent: str
    reply: str
    request: dict | None
    pending_request: dict | None
    done: list
    next: str
    post: str


class NextStep(BaseModel):
    next: Literal["catalog", "info", "librarian_approval", "operations", "decline", "FINISH"] = Field(
        description="Which agent should act next")


def supervisor(state):
    done = state.get("done", [])
    post = state.get("post", "")
    if post == "approved":
        return {"next": "operations"}
    if post == "declined":
        return {"next": "decline"}
    if state.get("pending_request") and "catalog" in done:
        return {"next": "librarian_approval"}
    if "catalog" in done or "info" in done:
        return {"next": "FINISH"}
    out = supervisor_llm.with_structured_output(NextStep).invoke(
        "You are the SmartLib supervisor. Choose exactly one next agent: "
        "catalog (book search, availability or a borrow request), "
        "info (policy or general library question), or FINISH. "
        f"Done so far: {done}. Message: {state['message']}")
    return {"next": out.next}


def mark(name, post=""):
    def fn(state):
        return {"done": state.get("done", []) + [name], "post": post}
    return fn


def route(state):
    return state.get("next", "FINISH")


builder = StateGraph(TeamState)
builder.add_node("supervisor", supervisor)
builder.add_node("catalog", catalog_agent)
builder.add_node("info", info_agent)
builder.add_node("librarian_approval", librarian_approval)
builder.add_node("operations", operations)
builder.add_node("decline", decline)
builder.add_edge(START, "supervisor")
builder.add_conditional_edges("supervisor", route,
                              {"catalog": "catalog", "info": "info",
                               "librarian_approval": "librarian_approval",
                               "operations": "operations", "decline": "decline",
                               "FINISH": END})
builder.add_edge("catalog", "supervisor")
builder.add_edge("info", "supervisor")
builder.add_conditional_edges("librarian_approval",
                              lambda s: "operations" if s.get("request") else "decline",
                              {"operations": "operations", "decline": "decline"})
builder.add_edge("operations", END)
builder.add_edge("decline", END)
team = builder.compile(checkpointer=MemorySaver())
