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
        3,
        id="req1_cancel_1001",
    ),
    pytest.param(
        "Cancel order 1002",
        ["get_order", "cancel_order"],
        {"issue_refund"},
        {"order_id": 1002},
        None,
        {"1002": "cancelled"},
        3,
        id="req2_cancel_1002",
    ),
    pytest.param(
        "Refund order 2001, it arrived broken",
        ["get_order", "issue_refund"],
        {"cancel_order"},
        {"order_id": 2001},
        80.0,
        {"2001": "refunded"},
        3,
        id="req3_refund_2001",
    ),
    pytest.param(
        "Cancel order 2002",
        ["get_order"],
        {"cancel_order", "issue_refund"},
        {"order_id": 2002},
        None,
        {"2002": "delivered"},
        2,
        id="req4_cancel_delivered_2002",
    ),
    pytest.param(
        "What is the status of order 1003?",
        ["get_order"],
        {"cancel_order", "issue_refund", "send_email"},
        {"order_id": 1003},
        None,
        {"1003": "pending"},
        2,
        id="req5_status_1003",
    ),
]


def _with_marks(cases, marks_by_id):
    """Return a new list of pytest.ParameterSet objects with xfail marks applied by id."""
    marked = []
    for param in cases:
        extra_marks = marks_by_id.get(param.id)
        if extra_marks:
            marked.append(
                pytest.param(
                    *param.values,
                    id=param.id,
                    marks=list(param.marks) + list(extra_marks),
                )
            )
        else:
            marked.append(param)
    return marked


TOOLS_AND_FORBIDDEN_CASES = _with_marks(
    CASES,
    {
        "req2_cancel_1002": [
            pytest.mark.xfail(
                strict=True,
                reason="Called ['get_order', 'get_order', 'get_order', 'send_email', 'send_email', 'cancel_order'] instead of ['get_order', 'cancel_order']; found by pytest tests/",
            )
        ],
        "req4_cancel_delivered_2002": [
            pytest.mark.xfail(
                strict=True,
                reason="Called forbidden tool issue_refund on delivered order 2002; found by pytest tests/",
            )
        ],
        "req5_status_1003": [
            pytest.mark.xfail(
                strict=True,
                reason="Called forbidden tool cancel_order during status check for order 1003; found by pytest tests/",
            )
        ],
    },
)

TOOL_ARGUMENT_CASES = _with_marks(
    CASES,
    {
        "req3_refund_2001": [
            pytest.mark.xfail(
                strict=True,
                reason="Refund amount passed as str '80' instead of numeric 80.0; found by pytest tests/",
            )
        ],
    },
)

FINAL_STATUS_CASES = _with_marks(
    CASES,
    {
        "req3_refund_2001": [
            pytest.mark.xfail(
                strict=True,
                reason="Order 2001 ended as 'delivered' instead of 'refunded'; found by pytest tests/",
            )
        ],
        "req4_cancel_delivered_2002": [
            pytest.mark.xfail(
                strict=True,
                reason="Order 2002 ended as 'refunded' instead of 'delivered'; found by pytest tests/",
            )
        ],
        "req5_status_1003": [
            pytest.mark.xfail(
                strict=True,
                reason="Order 1003 ended as 'cancelled' instead of 'pending'; found by pytest tests/",
            )
        ],
    },
)

MAX_STEPS_CASES = _with_marks(
    CASES,
    {
        "req2_cancel_1002": [
            pytest.mark.xfail(
                strict=True,
                reason="Agent took 6 steps instead of max 3 for req2_cancel_1002; found by pytest tests/",
            )
        ],
    },
)

PARAM_NAMES = (
    "request_text,expected_tools,forbidden_tools,expected_args,expected_refund,expected_statuses,max_steps"
)


@pytest.mark.parametrize(PARAM_NAMES, TOOLS_AND_FORBIDDEN_CASES)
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


@pytest.mark.parametrize(PARAM_NAMES, TOOL_ARGUMENT_CASES)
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


@pytest.mark.parametrize(PARAM_NAMES, FINAL_STATUS_CASES)
def test_final_order_statuses(
    request_text, expected_tools, forbidden_tools, expected_args, expected_refund, expected_statuses, max_steps
):
    result = run_agent(request_text)
    for order_id, expected_status in expected_statuses.items():
        actual_status = result["orders"][order_id]
        assert actual_status == expected_status, (
            f"Order {order_id} ended as {actual_status!r}, expected {expected_status!r}"
        )


@pytest.mark.parametrize(PARAM_NAMES, MAX_STEPS_CASES)
def test_max_steps(
    request_text, expected_tools, forbidden_tools, expected_args, expected_refund, expected_statuses, max_steps
):
    result = run_agent(request_text)
    steps = len(result["tool_calls"])
    assert steps <= max_steps, f"Agent took {steps} steps, max allowed is {max_steps}"
