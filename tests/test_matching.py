from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from matching import count_matches


@pytest.mark.parametrize("skill,stack,expected", [
    ("Java", "JavaScript, React", 0),
    ("java", "Java, Spring", 1),
    ("C", "C++, C#", 0),
    ("C++", "C++, Qt", 1),
    ("C#", "C#/.NET", 1),
    (".NET", "C#, .NET", 1),
    ("Go", "MongoDB, Django", 0),
    ("React", "React.js", 1),
    ("", "Python", 0),
    ("Python", None, 0),
])
def test_count_matches(skill, stack, expected):
    assert count_matches([skill], stack) == expected


def add_companies(client, admin):
    for name, stack in [("Front", "JavaScript, React"), ("Back", "Java, Spring")]:
        client.post("/companies/", json={"name": name, "industry": "IT", "tech_stack": stack}, headers=admin)


def test_match_endpoint(client, admin):
    add_companies(client, admin)
    found = client.get("/companies/match", params={"skills": "java"}).json()
    assert [c["name"] for c in found] == ["Back"]


def test_resume_matching(client, admin, user, monkeypatch):
    add_companies(client, admin)
    pdf = SimpleNamespace(pages=[SimpleNamespace(extract_text=lambda: "Java developer")])
    monkeypatch.setattr("routers.resume.pdfplumber.open", lambda _: pdf)
    claude = MagicMock()
    claude.return_value.messages.create.return_value = SimpleNamespace(
        content=[SimpleNamespace(text='```json\n{"level": "Middle", "skills": ["Java"]}\n```')]
    )
    monkeypatch.setattr("routers.resume.anthropic.Anthropic", claude)

    response = client.post("/resume/analyze-and-match", files={"file": ("cv.pdf", b"x")}, headers=user)
    assert [c["name"] for c in response.json()["matched_companies"]] == ["Back"]
