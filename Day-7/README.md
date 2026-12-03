# Day 7 - VS Code, Hand-offs & Librarian Approval (SmartLib)

## 1. What You Will Learn
1. Moving from Colab notebooks to a VS Code project.
2. Splitting code into modules: `tools.py`, `graph.py`, `app.py`.
3. Keeping secrets in `.env`, never in code.
4. Hand-offs inside a graph: assistant -> librarian approval -> save / decline.
5. Human approval with LangGraph `interrupt` and `Command(resume=...)`.

## 2. Files
| File | What it does |
|---|---|
| `app.py` | Terminal runner (chat loop + approval prompt) |
| `graph.py` | State, nodes, routing and the approval step |
| `tools.py` | LLM, catalogue, rules and CSV saving |
| `requirements.txt` | Python packages |
| `.env.example` | Sample environment file |
| `.gitignore` | Files git must not upload |

## 3. Concept-by-Concept

### Topic 1 - Why VS Code and Modular Files?
One big notebook is hard to reuse. In a project, shared helpers
live in `tools.py`, the workflow in `graph.py`, and the user
interface (terminal) in `app.py`. Each file has one job.

### Topic 2 - Secrets: .env and .gitignore
The Groq key goes in `.env`. `.gitignore` stops `.env`, `.venv`,
`data/` and `credentials.json` from being pushed to GitHub.

### Topic 3 - Hand-offs
```mermaid
flowchart TD
    A[Student] --> B[classify]
    B --> C[search / availability / policy]
    B --> D[borrow]
    D --> E[librarian approval]
    E -->|yes| F[save request]
    E -->|no| G[decline]
```

### Topic 4 - Human Approval: interrupt and resume
A borrow request is not saved directly. The `borrow` node fills
`pending_request`, then `approve` calls `interrupt(...)` and the
graph pauses. The librarian's answer resumes it with
`Command(resume=answer)`: yes -> save, no -> decline.

## 4. Common Mistakes
| Mistake | Fix |
|---|---|
| API key written in code | Keep it only in `.env` |
| `.env` pushed to GitHub | Add it to `.gitignore` first |
| Saving before approval | Save only after `resume` says yes |
| All code in one file | Split tools / graph / app |
| No checkpointer | `interrupt` needs `MemorySaver` |

## 5. How to Run
```bash
python -m venv .venv
pip install -r requirements.txt
# copy .env.example to .env and add your GROQ_API_KEY
python app.py
```

## 6. Learning Outcomes
I can structure a VS Code agent project, protect secrets, hand
work between nodes, and pause a graph for human approval.
