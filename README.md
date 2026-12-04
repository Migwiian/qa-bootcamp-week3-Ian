# QA Bootcamp: Week 3

Working branch for Week 3 data quality checks, Python basics practice, API tests with fixtures, database integrity tests, agent regression tests, and chatbot evaluation experiments in pytest.

## What's in here

| Folder / File | What it's for |
|---|---|
| `data/` | `shop.db`, a SQLite database for an online hardware shop (customers, products, orders, order_items). |
| `sql/` | SQL checks, including `data-quality.sql` with data integrity rules and the order total vs. line items check. |
| `python_basics/` | Python practice scripts from the code-along (`dictionaries.py`, `functions.py`, `conditionals.py`). |
| `src/` | `profile_validator.py` (ported from Week 2 `profile-validator.ts`), plus `chatbot/` and `agent/` for black-box testing. |
| `tests/` | pytest tests (`test_setup.py`, `test_pytest_basics.py`, `test_profile_validator.py`, `test_api.py`, `test_cart.py`, `test_shop_data.py`, `test_agent.py`, and `conftest.py` fixtures). |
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

## Day 14 Summary

- Added chatbot rule and similarity evaluation checks in `experiments/test_chatbot_rules.py` (using keyword checks and `SequenceMatcher` similarity at a `0.50` threshold) alongside LLM judge rubric evaluation and comparison notes.
- Added parametrized agent trajectory and state regression tests in `tests/test_agent.py` checking allowed/forbidden tool calls, call order, arguments (`order_id` and numeric refund amount), final order statuses, and maximum step counts.
- Kept evaluation experiments in `experiments/` separate from regression tests in `tests/`.

## You need

Python 3.9 or newer. Check with `python3 --version` (on Windows: `python --version`).

## Set up

Create a virtual environment in the project folder:

```bash
python3 -m venv venv
```

Activate it.

Mac or Linux:

```bash
source venv/bin/activate
```

Windows:

```bash
venv\Scripts\activate
```

Install the packages:

```bash
pip install -r requirements.txt
```

## Running tests and experiments

- Run `pytest` (or `pytest tests/`) to run the regression tests in `tests/`.
- Run `pytest experiments/` to run evaluation experiments.

Run a specific test file:

```bash
pytest tests/test_shop_data.py
```
