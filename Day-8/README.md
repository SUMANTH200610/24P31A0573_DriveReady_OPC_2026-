# Day 8 - Multi-Agent AI Workforce with a Supervisor & Logging (SmartLib)

## 1. What You Will Learn
1. The supervisor pattern: one boss agent, many worker agents.
2. Code rules first, LLM second, inside the supervisor.
3. Persistent ChromaDB for the policy FAQ collection.
4. Guardrails: logging and a recursion limit.
5. Debugging a team using `team.log`.

## 2. Files
| File | What it does |
|---|---|
| `tools.py` | LLM, catalogue, FAQs, ChromaDB and saving |
| `agents.py` | Catalog, info, approval, operations and decline agents |
| `team.py` | Supervisor + graph wiring |
| `app.py` | Terminal runner with logging |
| `requirements.txt` | Python packages |
| `.env.example` | Sample environment file |
| `.gitignore` | Files git must not upload |

## 3. Concept-by-Concept

### Topic 1 - The Supervisor Pattern
```mermaid
flowchart TD
    A[Student] --> B[Supervisor]
    B --> C[Catalog Agent]
    B --> D[Info Agent]
    B --> E[Librarian Approval]
    E --> F[Operations]
    E --> G[Decline]
    C --> B
    D --> B
```
The supervisor reads the state and picks the next agent:
catalog, info, librarian_approval, operations, decline or FINISH.

### Topic 2 - Code Rules First, LLM Second
Predictable cases never reach the LLM: an approved request goes
straight to operations, a declined one to decline, a finished
catalog/info job to FINISH. Only a fresh message needs the LLM.

### Topic 3 - Persistent ChromaDB
Day 5 used in-memory ChromaDB. Day 8 uses
`PersistentClient(path="data/chroma")`, so the `smartlib_faq`
collection survives restarts.

### Topic 4 - Guardrails: Logging and Recursion Limits
Every run logs to `team.log` and the console. The team is invoked
with `recursion_limit=15`, so a looping supervisor stops safely
instead of running forever.

## 4. Common Mistakes
| Mistake | Fix |
|---|---|
| Supervisor deciding everything with the LLM | Add code rules first |
| Agents calling each other directly | Agents report back to the supervisor |
| In-memory ChromaDB in production code | Use `PersistentClient` |
| No recursion limit | Always set `recursion_limit` |
| No logs | Log every finish and failure |

## 5. How to Run
```bash
python -m venv .venv
pip install -r requirements.txt
# copy .env.example to .env and add your GROQ_API_KEY
python app.py
cat team.log
```

## 6. Learning Outcomes
I can build a supervisor-led agent team, persist a vector store,
and protect the system with logging and recursion limits.
