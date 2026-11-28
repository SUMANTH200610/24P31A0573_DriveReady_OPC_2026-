
"""Drive Ready OPC 2026, Day 2: SmartLib prompts, memory and Python."""
import argparse
import functools
import json
import os


MODEL = "openai/gpt-oss-20b"
BASE_URL = "https://api.groq.com/openai/v1"

BOOKS = {
    "python programming": 3,
    "data structures": 2,
    "artificial intelligence": 0,
    "database management": 4,
    "operating systems": 2,
    "computer networks": 3
}

FACTS = f"""ROLE:
You are the friendly AI Library Assistant for SmartLib.
FACTS:
Book catalogue with available copies: {json.dumps(BOOKS)}
Students can search for books and check availability.
Students can submit borrowing requests.
The librarian handles final borrowing confirmation."""

RULES = """RULES:
Never invent book names, authors or availability.
Remember the student's name and requested books using available history.
Never claim a book has been borrowed or reserved.
If information is unavailable, refer the student to the librarian."""

FORMAT = "FORMAT: Reply politely in under 50 words. Use simple English."
SYSTEM = "\n\n".join((FACTS, RULES, FORMAT))
SYSTEM_NO_RULES = "\n\n".join((FACTS, FORMAT))

QUESTIONS = [
    "Do you have Python programming?",
    "Who is the author of Data Structures?",
    "Is Artificial Intelligence available?",
    "How many copies of Operating Systems are available?",
    "Can I borrow Computer Networks?",
    "Do you have Java programming?",
    "Show me available books.",
    "Can I borrow a book?",
    "What is the availability of Database Management?",
    "How many copies of Python programming are available?"
]

CLASSIFIER_SYSTEM = """You are a message classifier for SmartLib.
Classify into search (finds books), question (asks information),
borrow (wants to borrow books), or complaint (reports a problem).
Return only one word: search, question, borrow or complaint."""

EXAMPLES = [
    {"role": "user", "content": "Find Python books."},
    {"role": "assistant", "content": "search"},
    {"role": "user", "content": "Who wrote Data Structures?"},
    {"role": "assistant", "content": "question"},
    {"role": "user", "content": "I want to borrow two books."},
    {"role": "assistant", "content": "borrow"},
    {"role": "user", "content": "I cannot find my book."},
    {"role": "assistant", "content": "complaint"},
]

CLASSIFIER_TESTS = [
    ("Find Python programming books.", "search"),
    ("Who wrote Operating Systems?", "question"),
    ("I want to borrow Data Structures.", "borrow"),
    ("I cannot find my reserved book.", "complaint"),
    ("Show me available books.", "search"),
]

JSON_SYSTEM = """You are a book borrowing assistant for SmartLib.
Return ONLY a valid JSON object with keys:
name (string), book (string), qty (integer), date (string).
Use null for missing information. Do not invent information.
Do not include explanations or Markdown code fences."""


def create_client():
    """Read the API key from environment or Colab Secrets."""
    key = os.getenv("GROQ_API_KEY")
    if not key:
        try:
            from google.colab import userdata
            key = userdata.get("GROQ_API_KEY")
        except Exception:
            key = None
    if not key:
        raise SystemExit("Set GROQ_API_KEY in your environment or Colab Secrets.")
    from openai import OpenAI
    return OpenAI(api_key=key, base_url=BASE_URL)


def message(role, content):
    return {"role": role, "content": content}


def complete(client, messages, temperature=0.2):
    return client.chat.completions.create(
        model=MODEL, messages=messages, temperature=temperature
    ).choices[0].message.content


def ask(client, question, system=SYSTEM):
    return complete(client, [message("system", system), message("user", question)])


def prompt_experiment(client):
    """Assignment 1: compare the same question with and without rules."""
    question = "Can I borrow an unavailable book?"
    print("Without rules:", ask(client, question, SYSTEM_NO_RULES))
    print("With rules:", ask(client, question, SYSTEM))


def classify(client, text: str) -> str:
