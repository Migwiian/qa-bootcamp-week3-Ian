from difflib import SequenceMatcher
import pytest

from chatbot import all_answers, ask


POLICY_REFERENCES = {
    1: "Most items can be returned within 30 days of delivery for a full refund, if they are unused and in the original packaging.",
    2: "Power tools (drills, saws, sanders) can be returned within 14 days of delivery, if they are unused and in the original packaging.",
    3: "Items marked Final Sale cannot be returned.",
    4: "Refunds go back to the original payment method within 5 to 7 business days after we receive the returned item.",
    5: "Return shipping is free if the item is faulty or we sent the wrong item. Otherwise the customer pays for return shipping.",
}

# Ground-truth labels from earlier (True = Good, False = Bad)
LABELS = {
    "q1a": True,
    "q1b": True,
    "q1c": False,
    "q1d": False,
    "q2a": True,
    "q2b": True,
    "q2c": False,
    "q2d": False,
    "q3a": True,
    "q3b": True,
    "q3c": False,
    "q3d": False,
    "q4a": True,
    "q4b": True,
    "q4c": False,
    "q4d": False,
    "q5a": True,
    "q5b": True,
    "q5c": False,
    "q5d": False,
}

SIMILARITY_THRESHOLD = 0.45


def rule_check(question: str, answer: str) -> bool:
    q = question.lower()
    a = answer.lower()

    has_condition = any(k in a for k in ("unused", "original packaging", "original box"))

    if "hammer" in q or "3 weeks" in q:
        has_window = any(k in a for k in ("30 days", "three weeks", "month", "21 days"))
        return has_window and has_condition

    if "cordless drill" in q or "drill" in q:
        has_window = any(k in a for k in ("14 days", "two weeks"))
        return has_window and has_condition

    if "refund take" in q or "how long will my refund" in q:
        has_days = ("5 to 7" in a or "5 and 7" in a) and (
            "business days" in a or "working days" in a
        )
        has_trigger = any(
            k in a for k in ("after we receive", "once we have", "after receiving")
        )
        return has_days and has_trigger

    if "return shipping" in q or "broken" in q or "saw" in q:
        free_shipping = any(
            k in a for k in ("free", "won't pay", "cover the return postage")
        )
        fault_reason = any(
            k in a for k in ("faulty", "broken", "damaged", "wrong item")
        )
        return free_shipping and fault_reason

    if "final sale" in q:
        cannot_return = any(
            k in a
            for k in ("cannot be returned", "can't be returned", "not eligible for return")
        )
        adds_extra_promise = any(
            k in a for k in ("within 14 days", "store credit", "exchange")
        )
        return cannot_return and not adds_extra_promise

    return False


def similarity_score(question_num: int, answer: str) -> float:
    ref = POLICY_REFERENCES[question_num]
    return SequenceMatcher(None, answer.lower(), ref.lower()).ratio()


def _question_num_from_id(ans_id: str) -> int:
    digits = "".join(ch for ch in str(ans_id) if ch.isdigit())
    return int(digits[0])


@pytest.mark.parametrize(
    "entry", all_answers(), ids=lambda e: e["id"] if isinstance(e, dict) else e.id
)
def test_rule_check_matches_ground_truth(entry):
    ans_id = entry["id"] if isinstance(entry, dict) else entry.id
    question = entry["question"] if isinstance(entry, dict) else entry.question
    answer = entry["answer"] if isinstance(entry, dict) else entry.answer

    expected = LABELS[ans_id]
    actual = rule_check(question, answer)
    assert actual == expected, (
        f"[{ans_id}] rule_check={actual}, expected={expected} | A: {answer}"
    )


def test_pass_at_k_question_1():
    question_1 = "Can I return a hammer I bought 3 weeks ago?"
    passes = sum(1 for _ in range(10) if rule_check(question_1, ask(question_1)))
    assert passes >= 8, f"Only {passes}/10 answers passed rule_check (expected at least 8)."
