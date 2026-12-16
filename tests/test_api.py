import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db

TEST_DB_URL = "sqlite:///./test_chat.db"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    if os.path.exists("./test_chat.db"):
        os.remove("./test_chat.db")

client = TestClient(app)

def get_auth_headers():
    client.post("/auth/register", json={"username": "testuser", "password": "password123"})
    res = client.post("/auth/login", json={"username": "testuser", "password": "password123"})
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

def test_create_session():
    headers = get_auth_headers()
    response = client.post("/chat/session", headers=headers)
    assert response.status_code == 201
    assert "id" in response.json()

def test_send_message_and_bot_reply():
    headers = get_auth_headers()
    session_res = client.post("/chat/session", headers=headers)
    session_id = session_res.json()["id"]

    msg_res = client.post(
        "/chat/message",
        json={"session_id": session_id, "text": "Как работает доставка?"},
        headers=headers
    )
    assert msg_res.status_code == 200
    data = msg_res.json()
    assert data["user_message"]["text"] == "Как работает доставка?"
    assert "Доставка занимает" in data["bot_message"]["text"]

def test_get_chat_history():
    headers = get_auth_headers()
    session_res = client.post("/chat/session", headers=headers)
    session_id = session_res.json()["id"]

    client.post("/chat/message", json={"session_id": session_id, "text": "Привет"}, headers=headers)

    history_res = client.get(f"/chat/history/{session_id}", headers=headers)
    assert history_res.status_code == 200
    history = history_res.json()
    assert len(history) == 2
    assert history[0]["sender"] == "user"
    assert history[1]["sender"] == "bot"
