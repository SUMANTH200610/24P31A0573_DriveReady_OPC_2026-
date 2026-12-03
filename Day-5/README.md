# Day 5 - Memory (Threads) & RAG with ChromaDB (SmartLib)

## 1. What You Will Learn
1. Thread memory with `MemorySaver` - one thread per student.
2. Short-term memory: the agent recalls the same conversation.
3. RAG: answering policy questions from stored FAQs.
4. ChromaDB as the library's FAQ memory bank.
5. Testing the agent with `tests.csv`.

## 2. Files
| File | What it does |
|---|---|
| `day5_memory_and_rag.py` | SmartLib agent with memory + RAG + test runner |
| `day5_notebook.ipynb` | Same agent step by step in Colab |
| `tests.csv` | 10 test questions with expected keywords |
| `README.md` | This guide |

## 3. Concept-by-Concept

### Topic 1 - Memory (Threads)
Each student chats in a thread. `MemorySaver` stores the messages
per `thread_id`, so thread-001 remembers its books, while a fresh
thread-002 knows nothing about them.

### Topic 2 - RAG - Why the Agent Needs It
The LLM does not know SmartLib rules. RAG first searches the FAQ
collection for the matching policy, then the LLM answers from it.

### Topic 3 - ChromaDB - The Library's Memory Bank
12 policy FAQs (loan days, fine, timings, membership, renewal,
lost book, reservation, e-books...) are stored in a ChromaDB
collection named `smartlib_faq`. `search_library_faq` queries it.

### Topic 4 - Structured Output: BorrowRequest
Same as Day 4: member_name, book_title, copies, borrow_date are
validated by Pydantic before saving.

### Topic 5 - Testing with tests.csv
`run_tests()` asks each question in a fresh thread and checks
that every keyword in `must_include` appears in the reply.

## 4. Visual Flowchart
```mermaid
flowchart TD
    A[Student] --> B[SmartLib Agent]
    B --> C{Question type?}
    C -->|Policy| D[ChromaDB FAQ Search]
    C -->|Catalogue / Borrow| E[Book Tools]
    D --> F[Answer]
    E --> F
    F --> G[MemorySaver - saved per thread]
```

## 5. Common Beginner Mistakes
| Mistake | Fix |
|---|---|
| Same thread_id for all students | Use one thread per student |
| Expecting memory in a new thread | Memory lives only inside its thread |
| Storing FAQs as plain text files | Store and search them in ChromaDB |
| Testing by eye only | Use `tests.csv` + `run_tests()` |
| Guessing a policy | Always search the FAQ first |

## 6. How to Run
```bash
pip install langchain langchain-groq langgraph chromadb python-dotenv pydantic
python day5_memory_and_rag.py
```

## 7. Learning Outcomes & Self-Check
Outcomes: I can add thread memory, build a ChromaDB FAQ store,
answer with RAG, and test an agent automatically.

Self-check:
1. What is a thread?
2. How is RAG different from the LLM answering directly?
3. What is stored in the `smartlib_faq` collection?
4. How does `run_tests()` decide PASS or FAIL?
