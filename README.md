# RecruiterWatch

Paste a resume, see which skills were found in it and which companies use them. Companies, reviews and resumes in the demo are fictional.

FastAPI, SQLAlchemy, PostgreSQL, React, TypeScript, Claude.

## What is interesting here

- **Every match can be checked.** The API returns the position of each skill, and the interface marks it in the resume text.
- **Quality is measured.** 36 labelled resumes compare hand-written rules with language models. On resumes written together with the rules, the rules score 99% F1. On new ones they get 61%, while small local models get about 90%. The full table, including mistakes, is on the Quality page.
- **The public demo costs nothing and cannot be changed.** It runs the rules, not a paid API. The Claude endpoints need a login.

## Structure

| Path | Contents |
| --- | --- |
| `main.py`, `routers/` | the full API with accounts, reviews and Claude analysis |
| `demo.py` | the public read-only API with fictional data |
| `analysis.py` | rules, the Claude prompt and answer validation |
| `matching.py` | ranking of companies |
| `evals/` | labelled resumes and the comparison script |
| `web/` | React interface |

## Run the demo

Needs Python 3.13 and Node 24. No database or keys.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn demo:app --reload          # first terminal
cd web && npm ci && npm run dev    # second terminal
```

## Run the full API

```bash
cp .env.example .env               # fill in the values
createdb recruiterwatch
python -m alembic upgrade head
uvicorn main:app --reload
```

Without `JWT_SECRET` and `ADMIN_API_KEY` (at least 32 characters each) the app does not start. API docs: http://localhost:8000/docs

| Action | Requires |
| --- | --- |
| Read companies and reviews, match skills, `/resume/preview` | nothing |
| Post a review, get a review summary, analyze a PDF with Claude | `Authorization: Bearer <token>` from `/auth/login` |
| Create, change or delete a company | `X-Admin-Key` header |

## Tests and evaluation

```bash
python -m pytest
cd web && npm test
python -m evals.run rules ollama:llama3.1:8b   # free
python -m evals.run claude                     # paid, needs ANTHROPIC_API_KEY
```

Claude answers are mocked in tests. CI also runs the migrations on PostgreSQL.

## Known limits

- The evaluation set is small, fictional and in English, and was labelled without a second reviewer. Claude itself has not been evaluated on it yet.
- The rules know about 50 technologies and only a few ways to say "I have not used this".
- There is no rate limit on the Claude endpoints yet.
