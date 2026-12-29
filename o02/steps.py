"""The assistant's three steps and its pretend model. You do not need to change this file."""
import time

DOCS = {"leave": "Staff have 14 days of leave a year.", "leave-2023": "Staff have 12 days of leave a year.", "remote": "Two remote days a week.", "lunch": "Lunch allowance is 40,000đ a day."}
ASKS = {"q1": ("How many leave days do I have?", "lan@example.com"), "q2": ("How many remote days?", "minh@example.com"),
        "q3": ("What is the lunch allowance?", "hoa@example.com"), "q4": ("What is the parking fee?", "lan@example.com")}
WORD = {"q1": "leave", "q2": "remote", "q3": "lunch", "q4": "parking"}


def search(qid):
    time.sleep(0.02)
    return [d for d in DOCS if WORD[qid] in d]


def rerank(qid, found):
    time.sleep(0.4 if qid == "q3" else 0.02)
    return sorted(found, reverse=True)[:1]  # the best one only


def generate(qid, best):
    """Returns the text and the tokens used."""
    time.sleep(0.05)
    if not best:
        raise TimeoutError("the model did not answer")
    return DOCS[best[0]], {"input": 180 + 10 * len(qid), "output": 12}
