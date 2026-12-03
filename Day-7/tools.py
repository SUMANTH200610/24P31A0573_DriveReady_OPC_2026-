"""Day 7 - tools.py - Shared SmartLib helpers: LLM, catalogue and saving."""
import csv
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()
llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2, max_retries=3)

BOOKS = {
    "Python Programming": {"price": 499, "copies": 3},
    "Data Structures": {"price": 599, "copies": 2},
    "Artificial Intelligence": {"price": 799, "copies": 0},
    "Machine Learning": {"price": 899, "copies": 1},
    "Operating Systems": {"price": 699, "copies": 2},
}
RULES = {"borrow_days": 14, "fine_per_day": 10, "max_books": 3}


def find_book(message):
    for title in BOOKS:
        if title.lower() in message.lower():
            return title
    return None


def save_borrow_request(request: dict, path="data/borrow_requests.csv"):
    os.makedirs("data", exist_ok=True)
    fields = ["member_name", "book_title", "copies", "borrow_date"]
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if new:
            w.writeheader()
        w.writerow({k: request.get(k, "") for k in fields})
