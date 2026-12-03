import pytest
from fastapi.testclient import TestClient

from app.main import RateLimiter, app
from app.menus import MENUS
from tests.conftest import FakeAI


@pytest.fixture
def client():
    saved = (app.state.ai, app.state.at, app.state.limiter)
    app.state.ai = FakeAI("Osmosis is water moving through a membrane.")
    app.state.at = None
    app.state.limiter = RateLimiter(limit=1000, window=600)
    yield TestClient(app)
    app.state.ai, app.state.at, app.state.limiter = saved


def test_ussd_webhook_first_screen(client):
    r = client.post("/ussd", data={"sessionId": "s1", "serviceCode": "*384*24#", "phoneNumber": "+2348030000000", "text": ""})
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/plain")
    assert r.text == f"CON {MENUS['en'].main}"


def test_ussd_webhook_answer(client):
    r = client.post("/ussd", data={"sessionId": "s1", "phoneNumber": "+2348030000000", "text": "1*What is osmosis"})
    assert r.text.startswith("CON Osmosis is water")


def test_ussd_webhook_sms_without_at_credentials_fails_politely(client):
    r = client.post("/ussd", data={"sessionId": "s1", "phoneNumber": "+2348030000000", "text": "1*q*1"})
    assert r.text == f"END {MENUS['en'].sms_failed}"


def test_sim_ussd_returns_inspector_data_and_outbox(client):
    r = client.post("/api/sim/ussd", json={"text": "1*What is osmosis*1"})
    data = r.json()
    assert data["kind"] == "END" and data["reply"].startswith("END ")
    assert data["request"]["text"] == "1*What is osmosis*1"
    assert data["request"]["phoneNumber"].startswith("+234000")
    assert len(data["sms"]) == 1 and data["sms"][0]["parts"]
    assert data["chars"] <= data["limit"] == 182


def test_sim_ussd_never_uses_a_real_number(client):
    r = client.post("/api/sim/ussd", json={"text": "", "phoneNumber": "+2348031234567"})
    assert r.json()["request"]["phoneNumber"].startswith("+234000")


def test_sim_sms(client):
    data = client.post("/api/sim/sms", json={"text": "What is osmosis"}).json()
    assert data["message"].startswith("Osmosis") and data["parts"]


def test_sim_sms_help(client):
    data = client.post("/api/sim/sms", json={"text": "help"}).json()
    assert "*384*24#" in data["message"]


def test_rate_limit_counts_only_ai_screens(client):
    app.state.limiter = RateLimiter(limit=2, window=600)
    menus = [client.post("/api/sim/ussd", json={"text": "1"}).status_code for _ in range(5)]
    answers = [client.post("/api/sim/ussd", json={"text": "1*q"}).status_code for _ in range(3)]
    assert menus == [200] * 5
    assert answers == [200, 200, 429]


def test_sms_webhook(client):
    r = client.post("/sms", data={"from": "+2348030000000", "to": "12345", "text": "What is osmosis"})
    assert r.status_code == 200 and r.text == "OK"


def test_health(client):
    assert client.get("/health").json()["ok"] is True
