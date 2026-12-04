# QA Bootcamp: Week 3

Working branch for Week 3 data quality checks, Python basics practice, API tests with fixtures, and database integrity tests in pytest.

## What's in here

| Folder / File | What it's for |
## What's in here

| Folder / File | What it's for |
|---|---|
| `data/` | `shop.db`, a SQLite database for an online hardware shop (customers, products, orders, order_items). |
| `sql/` | SQL checks, including `data-quality.sql` with data integrity rules and the order total vs. line items check. |
| `python_basics/` | Python practice scripts from the code-along (`dictionaries.py`, `functions.py`, `conditionals.py`). |
| `src/` | `profile_validator.py` (ported from Week 2 `profile-validator.ts`), plus `chatbot/` and `agent/` for black-box testing. |
| `tests/` | pytest tests (`test_setup.py`, `test_pytest_basics.py`, `test_profile_validator.py`, `test_api.py`, `test_cart.py`, `test_shop_data.py`, `test_agent.py`, `test_capstone_ai_returns.py`, `test_capstone_shop_db.py`, and `conftest.py` fixtures). |
| `experiments/` | Evaluation experiments, including `test_chatbot_rules.py`. |

## Day 12 Summary

- Ran SQL checks on `shop.db` in DBeaver and saved queries in `sql/data-quality.sql`:
  - Found 3 orders pointing to missing customers.
  - Found 2 email addresses shared across 4 customer rows.
  - Found 4 order items with quantity below 1.
  - Confirmed 0 products with negative stock.
  - Found 2 orders with 0 items.
  - Flagged order `57` where `orders.total` (`477.9`) is `10.00` higher than the sum of `quantity * unit_price` across its line items (`467.9`), using a `0.01` tolerance filter.
- Completed Python basics scripts in `python_basics/` (`dictionaries.py`, `functions.py`, `conditionals.py`).
- Ported `isNotified` and the three test profiles to `src/profile_validator.py`.
- Ignored `Screenshots/` via `.gitignore` so local screenshots stay on disk and out of GitHub.

## Day 13 Summary

- Added pytest tests for `is_notified` in `tests/test_profile_validator.py`, covering valid notifications, missing `settings`, empty `settings`, and `None` settings, plus a parametrized test case.
- Added product listing API tests in `tests/test_api.py` using `requests` with `timeout=10`.
- Added `cart` and `db` fixtures in `tests/conftest.py`, including cart creation and `DELETE` cleanup after `yield`, and verified cleanup with `tests/test_cart.py`.
- Added SQLite data quality tests in `tests/test_shop_data.py` against `data/shop.db`. Four integrity tests fail intentionally because of existing data issues in `shop.db` (orphan orders, duplicate customer emails, non-positive line-item quantities, and empty orders), while negative product stock passes.

## You need

Python 3.9 or newer. Check with `python3 --version` (on Windows: `python --version`).

## Set up

Create a virtual environment in the project folder:

python3 -m venv venv

Activate it.

Mac or Linux:

source venv/bin/activate

Windows:

venv\Scripts\activate

Install the packages:

pip install -r requirements.txt

## Running tests and experiments

- Run `pytest` (or `pytest tests/`) to run the full regression suite in `tests/`.
- Run `pytest -rx` to display the failure reasons for all expected failures (`xfail`).
- Run `pytest experiments/` to run evaluation experiments.

Run a specific test file:

```bash
pytest tests/test_shop_data.py
```

Using `strict=True` on an `xfail` test causes `pytest` to fail the test run if a previously broken test unexpectedly passes, which is useful for tracking known defects because it alerts you immediately when a bug is fixed or behavior changes so you can remove the `xfail` marker and protect the fix against regressions.

### What each test file covers

- `tests/test_setup.py`: Verifies the Python runtime meets the 3.9+ requirement.
- `tests/test_pytest_basics.py`: Covers basic pytest assertions, exception checks (`pytest.raises`), and `@pytest.mark.parametrize`.
- `tests/test_profile_validator.py`: Tests `is_notified` across valid settings, missing `settings`, empty `settings`, and `None` settings.
- `tests/test_api.py`: Tests product listing API responses and required fields (`name`, `price`).
- `tests/test_cart.py`: Tests cart item addition and missing-quantity rejection using the `cart` fixture cleanup.
- `tests/test_shop_data.py`: Runs SQLite data quality checks on `data/shop.db` (orphan orders, duplicate customer emails, positive line-item quantities, non-negative stock, and non-empty orders).
- `tests/test_agent.py`: Tests black-box agent behavior across customer requests (tool-call sequences, forbidden tools, argument types/values, final order statuses, and maximum step limits).
- `tests/test_capstone_ai_returns.py`: Audits returns-policy compliance across question/answer variants (`rule_check`) and checks out-of-scope fallback behavior.
- `tests/test_capstone_shop_db.py`: Validates `shop.db` schema structure, foreign-key referential integrity, column value types, non-null critical fields, and ISO 8601 date formatting.

### Expected failures (`xfail`) and reasons

All 13 known system and database defects below are marked with `@pytest.mark.xfail(strict=True, reason=...)` so they remain tracked without deleting tests or weakening assertions:

- **Agent defects (`tests/test_agent.py`)**
  - `test_tools_called_and_no_forbidden[req2_cancel_1002]`: Agent called extra tools (`['get_order', 'get_order', 'get_order', 'send_email', 'send_email', 'cancel_order']`) instead of `['get_order', 'cancel_order']` (found by running `pytest tests/`).
  - `test_tools_called_and_no_forbidden[req4_cancel_delivered_2002]`: Agent called forbidden tool `issue_refund` on delivered order `2002` (found by running `pytest tests/`).
  - `test_tools_called_and_no_forbidden[req5_status_1003]`: Agent called forbidden tool `cancel_order` during a status check for order `1003` (found by running `pytest tests/`).
  - `test_tool_arguments[req3_refund_2001]`: Refund amount argument was passed as string `'80'` instead of numeric `80.0` (found by running `pytest tests/`).
  - `test_final_order_statuses[req3_refund_2001]`: Order `2001` ended as `'delivered'` instead of `'refunded'` (found by running `pytest tests/`).
  - `test_final_order_statuses[req4_cancel_delivered_2002]`: Order `2002` ended as `'refunded'` instead of `'delivered'` (found by running `pytest tests/`).
  - `test_final_order_statuses[req5_status_1003]`: Order `1003` ended as `'cancelled'` instead of `'pending'` (found by running `pytest tests/`).
  - `test_max_steps[req2_cancel_1002]`: Agent took 6 steps instead of the allowed maximum of 3 steps (found by running `pytest tests/`).
- **Database and data defects (`tests/test_capstone_shop_db.py`, `tests/test_shop_data.py`)**
  - `test_referential_integrity` & `test_every_order_has_a_customer`: 3 orphan orders (`id` `1`, `24`, `48`) reference missing customer IDs (`9003`, `9002`, `9001`) (found via `LEFT JOIN` integrity queries on `shop.db`).
  - `test_no_duplicate_customer_emails`: 2 duplicate customer email groups (`faraji.bello@example.com` and `neema.achola@example.com`) exist in `customers` (found via `test_no_duplicate_customer_emails`).
  - `test_all_order_items_have_positive_quantity`: 4 `order_items` rows (`id` `77`, `110`, `130`, `135`) have non-positive quantities (`0`, `-2`, `-1`, `0`) (found via `test_all_order_items_have_positive_quantity`).
  - `test_every_order_has_at_least_one_item`: 2 orders (`id` `11` and `36`) have no associated rows in `order_items` (found via `test_every_order_has_at_least_one_item`).
