def test_every_order_has_a_customer(db):
    query = """
    SELECT o.id, o.customer_id
    FROM orders o
    LEFT JOIN customers c ON o.customer_id = c.id
    WHERE c.id IS NULL;
    """
    rows = db.execute(query).fetchall()
    assert rows == [], f"Found {len(rows)} orphan orders: {rows}"


def test_no_duplicate_customer_emails(db):
    query = """
    SELECT email, COUNT(*) AS cnt
    FROM customers
    GROUP BY email
    HAVING COUNT(*) > 1;
    """
    rows = db.execute(query).fetchall()
    assert rows == [], f"Found {len(rows)} duplicate email groups: {rows}"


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


def test_every_order_has_at_least_one_item(db):
    query = """
    SELECT o.id
    FROM orders o
    LEFT JOIN order_items oi ON o.id = oi.order_id
    WHERE oi.id IS NULL;
    """
    rows = db.execute(query).fetchall()
    assert rows == [], f"Found {len(rows)} empty orders: {rows}"
