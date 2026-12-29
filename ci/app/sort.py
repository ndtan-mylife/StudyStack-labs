"""Sorts an expense. The "model" is a stand-in: it reads the words in prompt.txt and needs no key."""
from pathlib import Path

PROMPT = Path(__file__).with_name("prompt.txt")
WORDS = {"food": ("rice", "coffee", "lunch"), "travel": ("taxi", "bus", "fuel"), "bills": ("water", "rent", "internet")}


def sort(text):
    known = PROMPT.read_text(encoding="utf-8").lower()
    for kind, words in WORDS.items():
        if kind in known and any(w in text.lower() for w in words):
            return kind
    return "refuse" if "refuse" in known and not any(c.isdigit() for c in text) else "other"


def total(rows):
    return sum(amount for _, amount in rows)
