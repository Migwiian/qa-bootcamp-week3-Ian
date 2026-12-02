import sqlite3
import pytest
import requests

BASE_URL = "https://api.practicesoftwaretesting.com"


@pytest.fixture
def cart():
    response = requests.post(f"{BASE_URL}/carts", timeout=10)
    assert response.status_code in (200, 201)
    cart_id = response.json()["id"]
    yield cart_id
    requests.delete(f"{BASE_URL}/carts/{cart_id}", timeout=10)


@pytest.fixture
def db():
    conn = sqlite3.connect("data/shop.db")
    yield conn
    conn.close()
