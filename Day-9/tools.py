"""Day 9 - tools.py - SmartLib helpers + Google Sheets and Gmail adapters.
Borrow requests are saved to Google Sheets first; if Sheets is not
configured, they fall back to the local CSV file."""
import csv
import os
import smtplib
import logging
from email.message import EmailMessage
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langchain.messages import HumanMessage
from langchain_core.tools import tool
import chromadb

load_dotenv()
llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2, max_retries=3)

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
    client = chromadb.PersistentClient(path="data/chroma")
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
    borrow_date: str = Field(default="today", description="Borrow date")


def find_book(message):
    for title in BOOKS:
        if title.lower() in message.lower():
            return title
    return None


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


logger = logging.getLogger("smartlib")


def get_sheet():
    try:
        import gspread
        gc = gspread.service_account(filename="credentials.json")
        return gc.open_by_key(os.environ["SHEET_ID"]).sheet1
    except Exception as e:
        logger.warning("Google Sheets unavailable, using CSV fallback: %s", e)
        return None


def send_email(to, subject, body):
    try:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = os.environ["GMAIL_ADDRESS"]
        msg["To"] = to
        msg.set_content(body)
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
            s.login(os.environ["GMAIL_ADDRESS"], os.environ["GMAIL_APP_PASSWORD"])
            s.send_message(msg)
        logger.info("Email sent to %s", to)
    except Exception as e:
        logger.warning("Email failed: %s", e)


def save_borrow_request(request: dict, path="data/borrow_requests.csv"):
    row = [request.get("member_name", ""), request.get("book_title", ""),
           request.get("copies", 1), request.get("borrow_date", "")]
    ws = get_sheet()
    if ws is not None:
        ws.append_row(row)
        return
    os.makedirs("data", exist_ok=True)
    fields = ["member_name", "book_title", "copies", "borrow_date"]
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if new:
            w.writeheader()
        w.writerow({k: request.get(k, "") for k in fields})
