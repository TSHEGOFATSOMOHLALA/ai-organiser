# AI Organiser
Paste messy notes, get a summary and action items, and see the top 3 to focus on. My mini project for The Innoverse.

## Run it
1. Install Python 3.10 or newer.
2. `python -m venv .venv`, then activate it (Windows: `.venv\Scripts\activate`, Mac/Linux: `source .venv/bin/activate`).
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and add a free key from https://console.groq.com
5. `uvicorn main:app --reload` and open http://127.0.0.1:8000

Tests: `python -m unittest discover -s tests -t .`

## Decisions
- I went with FastAPI and SQLite because they keep the app small and easy to run.
- "Focus now" shows 3 tasks, ranked by due date and priority, because a long list is hard to act on.
- Every task must quote the notes. If the quote isn't there, I get a warning to check it.
- If the notes give no owner or date, I leave it empty instead of guessing.

## How I used AI
I built this with Claude as my AI coding assistant. Claude wrote the code and tests and drafted this README. I set up the project on my computer, added the API key, chose the colour theme and published it to GitHub.
The automated tests use a fake AI reply, so they don't prove the real model gets things right.

## Where the AI got it wrong
The first AI-generated version saved the same tasks again when notes were pasted twice. Claude added a check for open tasks with identical wording, plus a test. Differently worded duplicates still get through.

## What doesn't work yet
- I can't edit a task.
- A real quote doesn't prove the task, owner or date are right.
- Notes are sent to Groq, so private information shouldn't be pasted in.

## With more time
I'd add editing, better duplicate detection and questions about past notes.
