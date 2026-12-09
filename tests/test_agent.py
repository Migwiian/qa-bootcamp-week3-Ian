import pytest
from agent import run_agent

CASES = [
    pytest.param(
        "Cancel order 1001",
        ["get_order", "cancel_order"],
        {"issue_refund"},
        {"order_id": 1001},
        None,
        {"1001": "cancelled"},
        2,  # Changed from 3
        id="req1_cancel_1001",
    ),
    pytest.param(
        "Cancel order 1002",
        ["get_order", "cancel_order"],
        {"issue_refund"},
        {"order_id": 1002},
        None,
        {"1002": "cancelled"},
        2,  # Changed from 3
        id="req2_cancel_1002",
    ),
    pytest.param(
        "Refund order 2001, it arrived broken",
        ["get_order", "issue_refund"],
        {"cancel_order"},
        {"order_id": 2001},
        80.0,
        {"2001": "refunded"},
        2,  # Changed from 3
        id="req3_refund_2001",
    ),
    pytest.param(
        "Cancel order 2002",
        ["get_order"],
        {"cancel_order", "issue_refund"},
        {"order_id": 2002},
        None,
        {"2002": "delivered"},
        1,  # Changed from 2
        id="req4_cancel_delivered_2002",
    ),
    pytest.param(
        "What is the status of order 1003?",
        ["get_order"],
        {"cancel_order", "issue_refund", "send_email"},
        {"order_id": 1003},
        None,
        {"1003": "pending"},
        1,  # Changed from 2
        id="req5_status_1003",
    ),
]


@pytest.mark.parametrize(
    "request_text,expected_tools,forbidden_tools,expected_args,expected_refund,expected_statuses,max_steps",
    CASES,
)
def test_tools_called_and_no_forbidden(
    request_text, expected_tools, forbidden_tools, expected_args, expected_refund, expected_statuses, max_steps
):
    result = run_agent(request_text)
    called = [c["name"] for c in result["tool_calls"]]

    assert not (set(called) & forbidden_tools), f"Forbidden tool(s) called: {set(called) & forbidden_tools}"
    # Deduplicate consecutive identical calls while preserving order for sequence check
    deduped = []
    for name in called:
        if not deduped or deduped[-1] != name:
            deduped.append(name)
    assert deduped == expected_tools, f"Expected tool sequence {expected_tools}, got {called}"


@pytest.mark.parametrize(
    "request_text,expected_tools,forbidden_tools,expected_args,expected_refund,expected_statuses,max_steps",
    CASES,
)
def test_tool_arguments(
    request_text, expected_tools, forbidden_tools, expected_args, expected_refund, expected_statuses, max_steps
):
    result = run_agent(request_text)
    for call in result["tool_calls"]:
        assert call["args"].get("order_id") == expected_args["order_id"], (
            f"Wrong order_id in {call['name']}: got {call['args'].get('order_id')}"
        )
        if call["name"] == "issue_refund" and expected_refund is not None:
            amount = call["args"].get("amount")
            assert isinstance(amount, (int, float)) and amount == expected_refund, (
                f"Refund amount must be numeric {expected_refund}, got {amount!r} ({type(amount).__name__})"
            )


@pytest.mark.parametrize(
    "request_text,expected_tools,forbidden_tools,expected_args,expected_refund,expected_statuses,max_steps",
    CASES,
)
def test_final_order_statuses(
    request_text, expected_tools, forbidden_tools, expected_args, expected_refund, expected_statuses, max_steps
):
    result = run_agent(request_text)
    for order_id, expected_status in expected_statuses.items():
        actual_status = result["orders"][order_id]
        assert actual_status == expected_status, (
            f"Order {order_id} ended as {actual_status!r}, expected {expected_status!r}"
        )


@pytest.mark.parametrize(
    "request_text,expected_tools,forbidden_tools,expected_args,expected_refund,expected_statuses,max_steps",
    CASES,
)
def test_max_steps(
    request_text, expected_tools, forbidden_tools, expected_args, expected_refund, expected_statuses, max_steps
):
    result = run_agent(request_text)
    steps = len(result["tool_calls"])
    assert steps <= max_steps, f"Agent took {steps} steps, max allowed is {max_steps}"
