"""Rule-based action identifier (no API needed).

Reads a customer message and works out which action is being requested by
counting keyword matches. Used as a baseline to compare against the LLM.
"""

from __future__ import annotations

import string

MAX_PROMPT_LENGTH = 1000
QUIT_WORDS = {"quit", "exit"}

# Each action maps to the keywords or phrases that signal it.
ACTIONS: dict[str, list[str]] = {
    "track_order": ["track", "where is my order", "shipping status", "delivery", "shipped"],
    "refund": ["refund", "money back", "return", "reimburse"],
    "cancel_order": ["cancel", "stop my order", "do not want"],
    "product_info": ["price", "cost", "size", "color", "available", "stock", "details"],
    "talk_to_agent": ["agent", "human", "representative", "manager", "complaint"],
    "greeting": ["hello", "hi", "hey", "good morning", "good evening"],
}

RESPONSES: dict[str, str] = {
    "track_order": "I'll look up your order status.",
    "refund": "I'll start a refund request for you.",
    "cancel_order": "I'll try to cancel your order.",
    "product_info": "Let me fetch the product details.",
    "talk_to_agent": "Connecting you to a human agent.",
    "greeting": "Hello! How can I help you today?",
    "empty": "Please type something.",
    "unknown": "Sorry, I didn't understand. Could you rephrase?",
}


def clean_text(text: str) -> str:
    """Lowercase, strip punctuation and collapse extra spaces."""
    text = text.lower()
    text = text.translate(str.maketrans("", "", string.punctuation))
    return " ".join(text.split())


def score_actions(cleaned_prompt: str) -> dict[str, int]:
    """Count how many keywords of each action appear as whole words/phrases."""
    padded = f" {cleaned_prompt} "
    return {
        action: sum(1 for keyword in keywords if f" {keyword} " in padded)
        for action, keywords in ACTIONS.items()
    }


def identify_action(prompt: str) -> str:
    """Return the best matching action, 'unknown' or 'empty'.

    A tie between two actions is treated as ambiguous and returns 'unknown'
    instead of silently picking whichever action is listed first.
    """
    if not prompt.strip():
        return "empty"

    scores = score_actions(clean_text(prompt))
    best_score = max(scores.values())
    if best_score == 0:
        return "unknown"

    winners = [action for action, score in scores.items() if score == best_score]
    if len(winners) > 1:
        return "unknown"
    return winners[0]


def respond(action: str) -> str:
    """Return a friendly reply for an action."""
    return RESPONSES.get(action, RESPONSES["unknown"])


def run_interactive() -> None:
    """Simple command-line loop. Type 'quit' (or press Ctrl+C) to exit."""
    print("Action Identifier (type 'quit' to exit)")
    print("-" * 40)

    while True:
        try:
            prompt = input("\nYour prompt: ")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if clean_text(prompt) in QUIT_WORDS:
            print("Goodbye!")
            break
        if len(prompt) > MAX_PROMPT_LENGTH:
            print(f"Please keep your message under {MAX_PROMPT_LENGTH} characters.")
            continue

        action = identify_action(prompt)
        print(f"Detected action : {action}")
        print(f"Response        : {respond(action)}")
