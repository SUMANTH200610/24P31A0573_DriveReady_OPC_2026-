# Day 6 - Workflows, Planning & LangGraph Router (SmartLib)

## 1. What You Will Learn
1. Agent vs workflow: when the steps are fixed, use a workflow.
2. Shared state in LangGraph (`LibraryState`).
3. Nodes and edges.
4. Structured intent classification.
5. Specialist nodes for search, availability, borrow and policy.
6. Streaming the graph while it runs.

## 2. Files
| File | What it does |
|---|---|
| `day6_langgraph_workflow.py` | LangGraph router for SmartLib |
| `day6_notebook.ipynb` | Same workflow step by step in Colab |
| `README.md` | This guide |

## 3. Concept-by-Concept

### Topic 1 - Agent vs Workflow
An agent decides its own steps. A workflow follows fixed steps:
classify first, then route. Library requests are predictable,
so a workflow is safer and easier to debug.

### Topic 2 - Shared State: LibraryState
Every node reads and updates one state: `message`, `intent`, `reply`.

### Topic 3 - Nodes and Edges
Nodes are small functions (`classify`, `search`, `availability`,
`borrow`, `policy`, `other`). Edges connect them: START -> classify,
then a conditional edge to exactly one specialist, then END.

### Topic 4 - Structured Intent
The classifier LLM returns a Pydantic `Intent` with only 5 allowed
values: search, availability, borrow, policy, other.

### Topic 5 - Specialist Nodes
Each specialist does one job with real catalogue/policy data:
search lists matching titles, availability reports copies,
borrow checks stock before noting a request, policy answers rules.

### Topic 6 - Streaming
`app.stream(..., stream_mode="values")` prints the state after
every node, so you can watch the routing happen.

## 4. Visual Flowchart
```mermaid
flowchart TD
    A[START] --> B[classify]
    B --> C{intent}
    C --> D[search]
    C --> E[availability]
    C --> F[borrow]
    C --> G[policy]
    C --> H[other]
    D --> I[END]
    E --> I
    F --> I
    G --> I
    H --> I
```

## 5. Common Beginner Mistakes
| Mistake | Fix |
|---|---|
| One node doing everything | Split into specialist nodes |
| Free-text intent from the LLM | Use the structured `Intent` model |
| Forgetting an edge to END | Connect every specialist to END |
| Guessing availability in a node | Read the `BOOKS` data in the node |
| No fallback intent | Route unknown intents to `other` |

## 6. How to Run
```bash
pip install langchain langchain-groq langgraph python-dotenv pydantic
python day6_langgraph_workflow.py
```

## 7. Learning Outcomes & Self-Check
Outcomes: I can design shared state, classify intent, build nodes
and conditional edges, and stream a LangGraph workflow.

Self-check:
1. Workflow vs agent - what is the difference?
2. What fields are in `LibraryState`?
3. How does `route()` choose the next node?
4. Why is structured intent safer than free text?
