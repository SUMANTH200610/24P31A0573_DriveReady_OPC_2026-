# Day 9 - Capstone: Telegram Bot, Google Sheets & Gmail Adapters (SmartLib)

## 1. What You Will Learn
1. Putting the Day 8 team behind a real Telegram bot.
2. Async handlers with `asyncio.to_thread` for sync LangGraph code.
3. Librarian approval with inline Telegram buttons.
4. Security: only `ADMIN_CHAT_ID` can approve (anti-spoofing).
5. Saving to Google Sheets headlessly, with a CSV fallback.
6. Gmail notifications when a borrow request is saved.

## 2. Files
| File | What it does |
|---|---|
| `bot.py` | Telegram entry point (replaces `app.py`) |
| `team.py` | Supervisor team - same as Day 8 |
| `agents.py` | Worker agents + librarian email after a save |
| `tools.py` | Day 8 tools + Google Sheets + Gmail adapters |
| `requirements.txt` | Python packages |
| `.env.example` | All secrets the capstone needs |
| `.gitignore` | Files git must not upload |

## 3. Concept-by-Concept

### Topic 1 - bot.py Replaces app.py
The team does not change. Only the front door changes: terminal
input becomes Telegram messages, and the final reply goes back
to the student's chat.

### Topic 2 - Async + asyncio.to_thread
Telegram handlers are async, LangGraph `invoke` is sync. Running
it directly would block the bot for everyone, so each invoke runs
in a thread: `await asyncio.to_thread(team.invoke, ...)`.

### Topic 3 - Inline Approval Buttons
When a borrow request pauses the team (`__interrupt__`), the bot
sends the librarian the request with Approve / Decline buttons.
The button data carries the thread_id: `approve:<thread_id>`.

### Topic 4 - Security: Anti-Spoofing
Anyone can forward or press a button. The handler first checks
`query.from_user.id == ADMIN_CHAT_ID`. Anybody else gets
"You are not authorised to approve requests."

### Topic 5 - Headless Google Sheets + CSV Fallback
`get_sheet()` opens the sheet with a service account
(`credentials.json` + `SHEET_ID`). If that fails, the request is
saved to `data/borrow_requests.csv` instead - the student never
sees an error just because Sheets is down.

### Topic 6 - Email Notifications
After operations saves a request, `send_email` mails the librarian
(`LIBRARIAN_EMAIL`) through Gmail SMTP with an app password.
A failed email is logged, never crashes the bot.

## 4. Common Mistakes
| Mistake | Fix |
|---|---|
| Blocking the async handler | Wrap `team.invoke` in `asyncio.to_thread` |
| Approving without an ID check | Compare with `ADMIN_CHAT_ID` first |
| Losing requests when Sheets fails | Keep the CSV fallback |
| Real Gmail password in code | Use an app password, only in `.env` |
| Pending approvals kept forever | Pop the thread from `pending` on click |

## 5. How to Run
```bash
python -m venv .venv
pip install -r requirements.txt
# copy .env.example to .env and fill every value
# share your Google Sheet with the service-account email
python bot.py
# open your bot in Telegram and send /start
```

## 6. Learning Outcomes
I can ship an agent team as a Telegram bot, take approvals on
buttons safely, and connect Sheets and Gmail as adapters.
