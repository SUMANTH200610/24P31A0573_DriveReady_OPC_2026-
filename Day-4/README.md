# Day 4 - Tools, Structured Output & Google Sheets (SmartLib)

SmartLib is an AI library assistant. It searches books, answers
availability questions and manages borrowing requests.

## 1. What You Will Learn
1. Why an agent should call tools instead of guessing answers.
2. How to write tools for search and availability.
3. Structured output with a Pydantic model (`BorrowRequest`).
4. The tool-calling loop: user -> LLM -> tool -> LLM -> answer.
5. Saving borrowing requests to Google Sheets, with a CSV fallback.

## 2. Files
| File | What it does |
|---|---|
| `day4_tools_and_sheets.py` | Runs the full SmartLib agent in the terminal |
| `day4_notebook.ipynb` | Runs the same agent step by step in Colab |
| `README.md` | This guide |

## 3. Concept-by-Concept

### Topic 1 - What Is a Tool?
Library facts live in code, not in the LLM. The `BOOKS` dictionary
holds the catalogue (title, price, copies) and `RULES` holds the
loan rules: 14 days, Rs 10 fine per day, maximum 3 books per member.
`search_books` and `check_availability` read this data.

### Topic 2 - Why Structured Output?
A borrowing request must have fixed fields. The `BorrowRequest`
Pydantic model (member_name, book_title, copies, borrow_date)
checks the data before anything is saved.

### Topic 3 - The Tool-Calling Loop
The user asks a question, the LLM decides which tool to call,
the tool returns real library data, and the LLM answers using
only that data.

### Topic 4 - Google Sheets as Storage
`save_borrow_request` first tries Google Sheets using `gspread`
(service account `credentials.json` + `SHEET_ID`). If Sheets is
not configured, it saves the same row to `data/borrow_requests.csv`.

## 4. Visual Flowchart
```mermaid
flowchart TD
    A[Student] --> B[SmartLib Agent]
    B --> C{Tool needed?}
    C -->|Search / Availability| D[Catalogue Tools]
    C -->|Borrow| E[save_borrow_request]
    C -->|No| F[Direct Answer]
    E --> G[Google Sheets / CSV]
    D --> F
    G --> F
```

## 5. Common Beginner Mistakes
| Mistake | Fix |
|---|---|
| Letting the LLM guess availability | Always call `check_availability` |
| Saving free text instead of fields | Validate with `BorrowRequest` first |
| Hard-coding the API key | Read `GROQ_API_KEY` from the environment |
| No fallback when Sheets fails | Keep the CSV fallback |
| Book title in different case | Compare titles in lower case |

## 6. How to Run
```bash
pip install langchain langchain-groq python-dotenv gspread pydantic
# set GROQ_API_KEY and SHEET_ID in a .env file (optional for Sheets)
python day4_tools_and_sheets.py
```
Sample:
- "Is Python Programming available?" -> Python Programming: 3 copies available.
- "I am Ravi. I want to borrow Data Structures..." -> request saved.

## 7. Learning Outcomes & Self-Check
Outcomes: I can define tools, validate data with Pydantic, build a
tool-calling agent, and save records to Sheets/CSV.

Self-check:
1. Why should availability come from a tool, not the LLM?
2. What does `BorrowRequest` check?
3. When is the CSV fallback used?
4. What are the SmartLib loan rules?
