import subprocess
import sys

import pytest

COMPANY = {"name": "Acme", "industry": "IT", "tech_stack": "React"}


@pytest.fixture
def company(client, admin):
    return client.post("/companies/", json=COMPANY, headers=admin).json()["id"]


@pytest.mark.parametrize("rating", [0, 6, -1])
def test_rating_is_limited(client, company, user, rating):
    assert client.post(f"/companies/{company}/reviews/", json={"rating": rating}, headers=user).status_code == 422


def test_review_for_missing_company(client, user):
    assert client.post("/companies/99/reviews/", json={"rating": 5}, headers=user).status_code == 404


def test_company_with_reviews_is_not_deleted(client, company, admin, user):
    for rating in (5, 4):
        client.post(f"/companies/{company}/reviews/", json={"rating": rating}, headers=user)
    assert client.delete(f"/companies/{company}", headers=admin).status_code == 409
    listed = client.get("/companies/").json()[0]
    assert (listed["avg_rating"], listed["review_count"]) == (4.5, 2)


def test_preview_is_public(client, company):
    body = client.post("/resume/preview", json={"text": "Frontend developer, 3 years. React every day."}).json()
    assert (body["level"], body["skills"]) == ("Middle", ["React"])
    assert body["matched_companies"][0]["matched_skills"] == ["React"]
    assert client.post("/resume/preview", json={"text": "short"}).status_code == 422


def test_claude_endpoints(client, user, monkeypatch):
    upload = {"files": {"file": ("cv.pdf", b"not a pdf")}}
    assert client.post("/resume/analyze", **upload).status_code == 401
    assert client.post("/resume/analyze", **upload, headers=user).status_code == 422
    monkeypatch.setenv("ANTHROPIC_API_KEY", "")
    assert client.post("/resume/analyze", **upload, headers=user).status_code == 503


def test_demo_is_read_only():
    # Separate process: demo.py replaces the environment of the whole application
    code = """
from fastapi.testclient import TestClient
from demo import app
c = TestClient(app)
assert len(c.get('/companies/').json()) == 10
assert c.post('/companies/', json={'name': 'x', 'industry': 'y'}).status_code == 403
assert c.post('/companies/1/reviews/', json={'rating': 1}).status_code == 401
assert c.get('/companies/1/summary').status_code == 401
assert c.post('/auth/register', json={'email': 'a', 'password': 'b'}).status_code == 404
assert c.post('/resume/preview', json={'text': 'Java and Spring developer, 5 years'}).json()['matched_companies'][0]['name'] == 'Ferrum Pay'
"""
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


def test_demo_handles_parallel_requests():
    code = """
from concurrent.futures import ThreadPoolExecutor
from fastapi.testclient import TestClient
from demo import app
with TestClient(app) as c, ThreadPoolExecutor(16) as pool:
    sizes = list(pool.map(lambda _: len(c.get('/companies/').json()), range(300)))
assert set(sizes) == {10}, sizes
"""
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
