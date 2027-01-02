"""Public read-only demo: fictional companies in a temporary file, no secrets, no paid API.

Admin key and JWT secret are random and never shown, and there is no login route,
so nothing here can be changed from outside.
"""
import os
import secrets
import tempfile

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["JWT_SECRET"] = secrets.token_urlsafe(48)
os.environ["ADMIN_API_KEY"] = secrets.token_urlsafe(48)
os.environ["ANTHROPIC_API_KEY"] = ""

from fastapi import FastAPI
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database import Base, get_db
from models.company import CompanyDB
from models.review import ReviewDB
from routers import companies, resume, reviews

COMPANIES = [
    ("Northlight Studio", "Product design", "React, TypeScript, Next.js, GraphQL, Figma",
     [(5, "Clear stages and a reply within two days. The test task took an hour, as promised."), (4, "Friendly interview, the offer took a week longer than planned."), (5, "Got useful feedback even though I was rejected.")]),
    ("Ferrum Pay", "Fintech", "Java, Spring, PostgreSQL, Kafka, Docker",
     [(4, "Serious technical interview without trick questions."), (3, "Four stages, two of them repeated the same topics.")]),
    ("Tidewater Logistics", "Logistics", "Python, Django, PostgreSQL, Redis, AWS",
     [(4, "The recruiter knew the stack and answered questions about the team."), (4, "The salary range was named on the first call."), (2, "No news for three weeks after the final interview.")]),
    ("Juniper Health", "Healthcare", "TypeScript, Node.js, React, MongoDB, Docker",
     [(5, "Talked to the future team, not only to HR."), (4, "Short process: two calls and an offer.")]),
    ("Cobalt Games", "Game development", "C++, C#, Linux, Git",
     [(3, "Interesting tasks, but the schedule moved twice."), (4, "The lead reviewed my code together with me.")]),
    ("Harvest Grid", "Energy", "Go, gRPC, Kubernetes, Terraform, AWS",
     [(5, "The best system design interview I have had."), (4, "Honest about on-call duties from the start.")]),
    ("Papercut Commerce", "E-commerce", "PHP, Laravel, MySQL, Vue, JavaScript",
     [(2, "A two-day unpaid test task."), (3, "Polite recruiter, vague requirements.")]),
    ("Lumen Mobile", "Mobile apps", "Swift, SwiftUI, Kotlin, Android, CI/CD",
     [(4, "Live coding on a real screen from the app."), (5, "Decision the next morning.")]),
    ("Quarry Data", "Analytics", "Python, SQL, Airflow, Pandas, PyTorch",
     [(4, "Practical SQL round, no puzzles."), (3, "Good team, slow paperwork.")]),
    ("Brightline QA", "Testing services", "Playwright, TypeScript, Postman, CI/CD, Jira",
     [(4, "The test task was paid."), (4, "Everything was done remotely and on time.")]),
]

# A file, not sqlite://: an in-memory database is one connection, and parallel requests break each other on it
engine = create_engine(f"sqlite:///{tempfile.mkdtemp()}/demo.db")
Session = sessionmaker(bind=engine)
Base.metadata.create_all(engine)
with Session() as session:
    for company_id, (name, industry, stack, items) in enumerate(COMPANIES, start=1):
        session.add(CompanyDB(id=company_id, name=name, industry=industry, tech_stack=stack))
        session.flush()
        session.add_all(ReviewDB(company_id=company_id, rating=r, comment=c) for r, c in items)
    session.commit()


def get_demo_db():
    with Session() as db:
        yield db


app = FastAPI(title="RecruiterWatch demo API", root_path="/api")
app.include_router(companies.router)
app.include_router(reviews.router)
app.include_router(resume.router)
app.dependency_overrides[get_db] = get_demo_db
