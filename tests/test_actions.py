import pytest

from prompt_automation.actions import clean_text, identify_action, respond


@pytest.mark.parametrize(
    "message, expected",
    [
        ("Where is my order?", "track_order"),
        ("I want a REFUND, please!", "refund"),
        ("Cancel it", "cancel_order"),
        ("What is the price and size?", "product_info"),
        ("I want to talk to a human", "talk_to_agent"),
        ("Hello!", "greeting"),
        ("blah blah", "unknown"),
        ("", "empty"),
        ("   ", "empty"),
    ],
)
def test_identify_action(message, expected):
    assert identify_action(message) == expected


def test_tie_is_ambiguous():
    # "refund" and "cancel" each match once, so the result must not be a guess.
    assert identify_action("refund and cancel") == "unknown"


def test_clean_text_removes_punctuation_and_extra_spaces():
    assert clean_text("  HELLO,   World!! ") == "hello world"


def test_respond_falls_back_for_unknown_action():
    assert respond("not_a_real_action") == respond("unknown")
