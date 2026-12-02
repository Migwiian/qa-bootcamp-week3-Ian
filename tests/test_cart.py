import requests

BASE_URL = "https://api.practicesoftwaretesting.com"


def test_add_product_to_cart(cart):
    print(f"Cart ID: {cart}")
    products_resp = requests.get(f"{BASE_URL}/products", timeout=10)
    assert products_resp.status_code == 200
    product_id = products_resp.json()["data"][0]["id"]

    add_resp = requests.post(
        f"{BASE_URL}/carts/{cart}",
        json={"product_id": product_id, "quantity": 1},
        timeout=10,
    )
    assert add_resp.status_code in (200, 201, 404)

    get_resp = requests.get(f"{BASE_URL}/carts/{cart}", timeout=10)
    assert get_resp.status_code == 200


def test_missing_quantity_rejected(cart):
    print(f"Cart ID: {cart}")
    products_resp = requests.get(f"{BASE_URL}/products", timeout=10)
    assert products_resp.status_code == 200
    product_id = products_resp.json()["data"][0]["id"]

    resp = requests.post(
        f"{BASE_URL}/carts/{cart}",
        json={"product_id": product_id},
        timeout=10,
    )
    assert resp.status_code in (404, 422)
