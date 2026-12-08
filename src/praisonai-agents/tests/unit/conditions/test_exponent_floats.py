"""Numeric conditions with floats that str() writes with an exponent."""

import pytest

from praisonaiagents.conditions.evaluator import ExpressionCondition, evaluate_condition


@pytest.mark.parametrize(
    "condition, variables, expected",
    [
        # str(0.00003) == "3e-05", str(1e16) == "1e+16"
        ("{{p_value}} < 0.05", {"p_value": 0.00003}, True),
        ("{{p_value}} > 0.05", {"p_value": 0.00003}, False),
        ("{{p_value}} <= {{alpha}}", {"p_value": 2.5e-7, "alpha": 1e-6}, True),
        ("{{tokens}} > 1000", {"tokens": 1e16}, True),
        ("{{tokens}} < 1000", {"tokens": 1e16}, False),
        ("{{delta}} < 0", {"delta": -4e-05}, True),
        ("{{loss}} == 0.00001", {"loss": 1e-05}, True),
        ("{{loss}} != 0.00001", {"loss": 1e-05}, False),
        # An exponent written in the template itself
        ("{{loss}} < 1e-3", {"loss": 0.0005}, True),
        # Floats without an exponent are unchanged
        ("{{p_value}} < 0.05", {"p_value": 0.0003}, True),
        ("{{score}} > 80", {"score": 90}, True),
    ],
)
def test_numeric_comparison_with_exponent(condition, variables, expected):
    assert evaluate_condition(condition, variables) is expected


def test_expression_condition_with_small_float():
    assert ExpressionCondition("{{p_value}} < 0.05").evaluate({"p_value": 0.00003}) is True


def test_non_numeric_operand_still_fails_safe():
    assert evaluate_condition("{{score}} > 80", {"score": "e5"}) is False
    assert evaluate_condition("{{score}} > 80", {"score": "9e"}) is False
