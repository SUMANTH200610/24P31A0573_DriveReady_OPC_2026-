# Day 2 — Prompts, Memory and Python for Agents

**Drive Ready OPC 2026 | SmartLib AI Library Assistant | Roll No. 24P31A0573**

## Objective

Build a context-aware AI Library Assistant using Groq, Python and prompt engineering. SmartLib helps students search books, check availability and manage borrowing requests. This day prepares Python functions for later agent tool integration.

## Files

- `task.py` — standalone implementation of SmartLib assignments and Python demonstrations.
- `Prompts_Memory_Python.ipynb` — Colab notebook containing step-by-step exercises.
- `README.md` — project documentation.

## Concepts covered

1. System, user and assistant message roles
2. System prompt engineering: Role, Facts, Rules, Format
3. Few-shot prompting
4. JSON structured output and `json.loads()`
5. Conversation history and memory
6. Python dictionaries, `.get()` and `json.dumps()`
7. Functions, type hints and docstrings
8. Decorators, `functools.wraps`, `*args` and `**kwargs`
9. Exception handling for API, JSON and input failures

## Library Catalogue

| **Book** | **Available Copies** |
|---|---:|
| Python Programming | 3 |
| Data Structures | 2 |
| Artificial Intelligence | 0 |
| Database Management | 4 |
| Operating Systems | 2 |
| Computer Networks | 3 |

Library services: Students can search books, check availability and submit borrowing requests. Final borrowing confirmation is handled by the librarian.

## Official assignments

| **No.** | **Exercise** | **Implementation** |
|---|---|---|
| 1 | Compare prompts with and without rules for book borrowing questions | `prompt_experiment()` |
| 2 | Use few-shot examples to classify student messages | `classifier_experiment()` |
| 3 | Extract student name, book, quantity and date into JSON | `json_experiment()` / `extract_borrowing_details()` |
| 4 | Demonstrate conversation history and memory | `memory_experiment()` |
| 5 | Build the SmartLib AI Library Assistant with prompts, memory, Python functions and exceptions | `SmartLibChatbot`, `interactive_chat()` |

## Expected observations

- Rules help prevent unsupported book availability and borrowing promises.
- Few-shot examples help classify student messages into search, question, borrow and complaint.
- JSON extraction converts student borrowing details into Python dictionaries using `json.loads()`.
- Conversation history helps the assistant remember student names and previously requested books.
- The final chatbot provides book search, availability information and borrowing assistance.
- Actual borrowing confirmation remains the responsibility of the librarian.
- Python functions can later be integrated as tools for an AI agent.

## Implementation

This project adapts the trainer's example into SmartLib AI Library Assistant.

It includes a book catalogue, system prompts, message classification, structured JSON extraction, conversation memory and exception handling.

The chatbot uses Groq's OpenAI-compatible API and Python functions to manage library-related interactions.

The current implementation is a learning prototype. It does not connect to a real library database or automatically reserve books.

## Setup and execution

Install the OpenAI Python SDK:

```bash
python -m pip install openai
```

Set `GROQ_API_KEY` in your local environment or Colab Secrets.

In Windows PowerShell:

```powershell
$env:GROQ_API_KEY = "your-api-key"
```

The model used is `openai/gpt-oss-20b`, accessed through the Groq API endpoint.

Run from the Day-2 folder:

```bash
python task.py --help
python task.py chat
python task.py prompt
python task.py classify
python task.py borrow
```

Type `exit` to stop the chatbot.

## Test evidence

The following features can be tested:

- Book catalogue lookup
- Book availability checking
- Student message classification
- Borrowing information extraction
- Conversation history and memory
- API error handling

No real borrowing request is created or confirmed by this prototype.

## Future improvements

- Connect SmartLib to a real book database.
- Add student authentication.
- Implement actual borrowing and return management.
- Integrate Python functions as AI agent tools.
- Add persistent memory using a database.
- Develop a web-based library assistant interface.
