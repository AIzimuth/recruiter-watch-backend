import os
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from jose import jwt

COMPANY = {"name": "Acme", "industry": "IT", "tech_stack": "JavaScript, React"}


@pytest.mark.parametrize("name", ["JWT_SECRET", "ADMIN_API_KEY"])
@pytest.mark.parametrize("value", ["", "supersecretkey"])
def test_app_refuses_weak_secrets(name, value):
    result = subprocess.run(
        [sys.executable, "-c", "import config"],
        env={**os.environ, name: value}, capture_output=True, text=True,
    )
    assert result.returncode != 0
    assert name in result.stderr


def test_token_signed_with_old_secret_is_rejected(client, admin, user):
    client.post("/companies/", json=COMPANY, headers=admin)
    forged = jwt.encode({"sub": "a@example.com"}, "supersecretkey", algorithm="HS256")
    url, body = "/companies/1/reviews/", {"rating": 5}
    assert client.post(url, json=body, headers={"Authorization": f"Bearer {forged}"}).status_code == 401
    assert client.post(url, json=body, headers=user).status_code == 200


@pytest.mark.parametrize("headers", [{}, {"X-Admin-Key": "wrong"}])
@pytest.mark.parametrize("method,url", [
    ("POST", "/companies/"), ("PUT", "/companies/1"), ("DELETE", "/companies/1"),
])
def test_company_changes_require_admin_key(client, admin, method, url, headers):
    client.post("/companies/", json=COMPANY, headers=admin)
    body = None if method == "DELETE" else {**COMPANY, "name": "Hacked"}
    assert client.request(method, url, json=body, headers=headers).status_code == 403
    assert [c["name"] for c in client.get("/companies/").json()] == ["Acme"]


def test_user_token_is_not_admin(client, user):
    assert client.post("/companies/", json=COMPANY, headers=user).status_code == 403


def test_admin_can_change_companies(client, admin):
    assert client.post("/companies/", json=COMPANY, headers=admin).status_code == 200
    assert client.put("/companies/1", json={**COMPANY, "name": "New"}, headers=admin).json()["name"] == "New"
    assert client.delete("/companies/1", headers=admin).status_code == 200


def test_summary_requires_login_before_calling_claude(client, admin, user, monkeypatch):
    claude = MagicMock()
    claude.return_value.messages.create.return_value = SimpleNamespace(content=[SimpleNamespace(text="Good")])
    monkeypatch.setattr("routers.companies.anthropic.Anthropic", claude)
    client.post("/companies/", json=COMPANY, headers=admin)
    client.post("/companies/1/reviews/", json={"rating": 5}, headers=user)

    assert client.get("/companies/1/summary").status_code == 401
    claude.assert_not_called()
    assert client.get("/companies/1/summary", headers=user).json() == {"summary": "Good"}
