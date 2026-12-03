"""
Day 5 - Memory (Threads) & RAG with ChromaDB (SmartLib)
Adds two things to the Day 4 agent:
1. Thread memory - the agent remembers one student's conversation.
2. RAG - library policy questions are answered from a ChromaDB
   collection of SmartLib FAQs, not from the LLM's own knowledge.
"""
import os
import csv
import getpass
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langchain.messages import HumanMessage
from langchain_core.tools import tool
import chromadb
from langgraph.checkpoint.memory import MemorySaver

load_dotenv()
if not os.environ.get("GROQ_API_KEY"):
    os.environ["GROQ_API_KEY"] = getpass.getpass("Enter your Groq API key: ")

llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2)

BOOKS = {
    "Python Programming": {"price": 499, "copies": 3},
    "Data Structures": {"price": 599, "copies": 2},
    "Artificial Intelligence": {"price": 799, "copies": 0},
    "Machine Learning": {"price": 899, "copies": 1},
    "Operating Systems": {"price": 699, "copies": 2},
}

FAQS = [
    {"id": "f1", "q": "How many days can I borrow a book?", "a": "You can borrow a book for 14 days."},
    {"id": "f2", "q": "What is the fine for a late return?", "a": "The fine is Rs 10 per day after the due date."},
    {"id": "f3", "q": "How many books can I borrow at a time?", "a": "A member can borrow a maximum of 3 books at a time."},
    {"id": "f4", "q": "What are the library timings?", "a": "SmartLib is open 9 AM to 8 PM, Monday to Saturday."},
    {"id": "f5", "q": "Is the library open on Sunday?", "a": "No, SmartLib is closed on Sunday."},
    {"id": "f6", "q": "How do I become a member?", "a": "Show your college ID card at the desk to activate membership."},
    {"id": "f7", "q": "Can I renew a book?", "a": "Yes, a book can be renewed once for 7 more days if nobody reserved it."},
    {"id": "f8", "q": "What if I lose a book?", "a": "Report it at the desk. You pay the book price plus the fine till that day."},
    {"id": "f9", "q": "Can I reserve a book that is issued?", "a": "Yes, you can reserve an issued book and we inform you when it returns."},
    {"id": "f10", "q": "Where is SmartLib located?", "a": "SmartLib is on the first floor of the main library block."},
    {"id": "f11", "q": "Do you have e-books?", "a": "Yes, members can access e-books using their college login."},
    {"id": "f12", "q": "How do I return a book?", "a": "Return the book at the circulation desk or the drop box near the entrance."},
]


def build_faq_collection():
    client = chromadb.Client()
    col = client.get_or_create_collection("smartlib_faq")
    col.upsert(ids=[f["id"] for f in FAQS],
               documents=[f["q"] + " " + f["a"] for f in FAQS],
               metadatas=[{"question": f["q"]} for f in FAQS])
    return col


FAQ_COLLECTION = build_faq_collection()


class BorrowRequest(BaseModel):
    member_name: str = Field(description="Name of the library member")
    book_title: str = Field(description="Exact title from the SmartLib catalogue")
    copies: int = Field(default=1, description="Number of copies requested")
    borrow_date: str = Field(description="Borrow date, e.g. 2026-01-05")


@tool
def search_books(query: str) -> str:
    """Search the SmartLib catalogue by a keyword in the book title."""
    hits = [t for t in BOOKS if query.lower() in t.lower()]
    return ", ".join(hits) if hits else "No matching book in the catalogue."


@tool
def check_availability(book_title: str) -> str:
    """Check how many copies of a book are available in SmartLib."""
    for title, info in BOOKS.items():
        if title.lower() == book_title.lower():
            return f"{title}: {info['copies']} copy/copies available, price Rs {info['price']}."
    return "This book is not in the SmartLib catalogue."


@tool
def search_library_faq(question: str) -> str:
    """Search SmartLib policy FAQs (loan period, fine, timings, membership)."""
    res = FAQ_COLLECTION.query(query_texts=[question], n_results=3)
    docs = res["documents"][0]
    return "\n".join(docs) if docs else "No matching FAQ found."


@tool
def save_borrow_request(member_name: str, book_title: str, copies: int, borrow_date: str) -> str:
    """Save a borrowing request to data/borrow_requests.csv."""
    req = BorrowRequest(member_name=member_name, book_title=book_title,
                        copies=copies, borrow_date=borrow_date)
    os.makedirs("data", exist_ok=True)
    path = "data/borrow_requests.csv"
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["member_name", "book_title", "copies", "borrow_date"])
        w.writerow([req.member_name, req.book_title, req.copies, req.borrow_date])
    return "Borrow request saved."


SYSTEM = """You are the SmartLib library assistant.
Use search_books and check_availability for catalogue questions.
Use search_library_faq for policy questions (days, fine, timings, membership).
To borrow, collect member name, book title, copies and borrow date,
then call save_borrow_request. Never guess - always use a tool."""

checkpointer = MemorySaver()
agent = create_agent(llm, [search_books, check_availability, search_library_faq,
                           save_borrow_request],
                     system_prompt=SYSTEM, checkpointer=checkpointer)


def chat(text, thread_id):
    config = {"configurable": {"thread_id": thread_id}}
    result = agent.invoke({"messages": [HumanMessage(content=text)]}, config)
    return result["messages"][-1].content


def run_tests(path="tests.csv"):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    passed = 0
    for i, row in enumerate(rows):
        reply = chat(row["question"], thread_id=f"test-{i}")
        keys = [k.strip().lower() for k in row["must_include"].split("|")]
        ok = all(k in reply.lower() for k in keys)
        passed += ok
        print(("PASS" if ok else "FAIL"), "-", row["question"])
    print(f"{passed}/{len(rows)} tests passed")


if __name__ == "__main__":
    print(chat("I want to borrow Machine Learning.", "thread-001"))
    print(chat("Which book did I just ask for?", "thread-001"))
    print(chat("Which book did I just ask for?", "thread-002"))
    run_tests()
