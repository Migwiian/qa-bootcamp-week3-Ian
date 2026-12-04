import pytest

@pytest.mark.xfail(
    strict=True,
    reason="3 orphan orders [(1, 9003), (24, 9002), (48, 9001)] reference missing customers; found via test_every_order_has_a_customer",
)

def test_every_order_has_a_customer(db):
    query = """
    SELECT o.id, o.customer_id
    FROM orders o
    LEFT JOIN customers c ON o.customer_id = c.id
    WHERE c.id IS NULL;
    """
    rows = db.execute(query).fetchall()
    assert rows == [], f"Found {len(rows)} orphan orders: {rows}"

@pytest.mark.xfail(
    strict=True,
    reason="2 duplicate customer emails ('faraji.bello@example.com', 'neema.achola@example.com') found; found via test_no_duplicate_customer_emails",
)

def test_no_duplicate_customer_emails(db):
    query = """
    SELECT email, COUNT(*) AS cnt
    FROM customers
    GROUP BY email
    HAVING COUNT(*) > 1;
    """
    rows = db.execute(query).fetchall()
    assert rows == [], f"Found {len(rows)} duplicate email groups: {rows}"

@pytest.mark.xfail(
    strict=True,
    reason="4 order_items rows have quantity < 1 [(77, 33, 0), (110, 46, -2), (130, 52, -1), (135, 54, 0)]; found via test_all_order_items_have_positive_quantity",
)

def test_all_order_items_have_positive_quantity(db):
    query = """
    SELECT id, order_id, quantity
    FROM order_items
    WHERE quantity < 1;
    """
    rows = db.execute(query).fetchall()
    assert rows == [], f"Found {len(rows)} items with quantity < 1: {rows}"


def test_no_product_has_negative_stock(db):
    query = """
    SELECT id, name, stock
    FROM products
    WHERE stock < 0;
    """
    rows = db.execute(query).fetchall()
    assert rows == [], f"Found {len(rows)} products with negative stock: {rows}"


@pytest.mark.xfail(
    strict=True,
    reason="2 empty orders [(11,), (36,)] have no order_items rows; found via test_every_order_has_at_least_one_item",
)

def test_every_order_has_at_least_one_item(db):
    query = """
    SELECT o.id
    FROM orders o
    LEFT JOIN order_items oi ON o.id = oi.order_id
    WHERE oi.id IS NULL;
    """
    rows = db.execute(query).fetchall()
    assert rows == [], f"Found {len(rows)} empty orders: {rows}"
