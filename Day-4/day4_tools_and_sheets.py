"""
Day 4 - Tools, Structured Output & Google Sheets (SmartLib)
The agent does not guess. It calls tools for book search,
availability and borrowing requests, and saves approved
requests to Google Sheets (or a CSV file as fallback).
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

load_dotenv()
if not os.environ.get("GROQ_API_KEY"):
    os.environ["GROQ_API_KEY"] = getpass.getpass("Enter your Groq API key: ")

llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2)

# SmartLib catalogue: title -> price (Rs), copies in the library
BOOKS = {
    "Python Programming": {"price": 499, "copies": 3},
    "Data Structures": {"price": 599, "copies": 2},
    "Artificial Intelligence": {"price": 799, "copies": 0},
    "Machine Learning": {"price": 899, "copies": 1},
    "Operating Systems": {"price": 699, "copies": 2},
}
RULES = {"borrow_days": 14, "fine_per_day": 10, "max_books": 3}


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
def save_borrow_request(member_name: str, book_title: str, copies: int, borrow_date: str) -> str:
    """Save a borrowing request to Google Sheets, or to data/borrow_requests.csv as fallback."""
    req = BorrowRequest(member_name=member_name, book_title=book_title,
                        copies=copies, borrow_date=borrow_date)
    row = [req.member_name, req.book_title, req.copies, req.borrow_date]
    try:
        import gspread
        gc = gspread.service_account(filename="credentials.json")
        ws = gc.open_by_key(os.environ["SHEET_ID"]).sheet1
        ws.append_row(row)
        return "Borrow request saved to Google Sheets."
    except Exception:
        os.makedirs("data", exist_ok=True)
        path = "data/borrow_requests.csv"
        new = not os.path.exists(path)
        with open(path, "a", newline="") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["member_name", "book_title", "copies", "borrow_date"])
            w.writerow(row)
        return "Borrow request saved to CSV (Google Sheets not configured)."


SYSTEM = """You are the SmartLib library assistant.
Rules:
1. Answer search and availability questions only by calling the tools. Never guess.
2. To borrow, collect member name, book title, copies and borrow date,
   then call save_borrow_request.
3. Loan period is 14 days, fine is Rs 10 per day, maximum 3 books per member.
Confirm every saved request in simple English."""

agent = create_agent(llm, [search_books, check_availability, save_borrow_request],
                     system_prompt=SYSTEM)
history = []


def chat(text):
    history.append(HumanMessage(content=text))
    result = agent.invoke({"messages": history})
    reply = result["messages"][-1]
    history.append(reply)
    return reply.content


if __name__ == "__main__":
    print(chat("Is Python Programming available?"))
    print(chat("I am Ravi. I want to borrow Data Structures, 1 copy, on 2026-01-05."))
    for m in history:
        m.pretty_print()
