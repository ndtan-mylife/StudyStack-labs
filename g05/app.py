"""Money transfer agent. Run: python g05/app.py start <id> <amount>  |  python g05/app.py resume <id> yes|no"""
import sys
from typing import TypedDict

import psycopg
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt  # noqa: F401  (used in task 2)

DB = "postgresql://postgres:dev@127.0.0.1:55499/lab"


class State(TypedDict, total=False):
    ref: str
    amount: int
    ok: bool


def approve(s: State):
    # TODO task 2: stop here, show the amount to the approver and wait for "yes" / "no"
    return {"ok": True}


def transfer(s: State):
    with psycopg.connect(DB) as db:
        # TODO task 3: running again with the same ref must not transfer twice
        db.execute("INSERT INTO ledger (ref, amount) VALUES (%s, %s)", (s["ref"], s["amount"]))
    return {}


g = StateGraph(State)
g.add_node("approve", approve)
g.add_node("transfer", transfer)
g.add_edge(START, "approve")
g.add_conditional_edges("approve", lambda s: "transfer" if s["ok"] else END, ["transfer", END])
g.add_edge("transfer", END)


def main(cmd, ref, arg):
    with psycopg.connect(DB) as db:
        db.execute("CREATE TABLE IF NOT EXISTS ledger (ref text PRIMARY KEY, amount bigint NOT NULL)")
    app = g.compile(checkpointer=InMemorySaver())  # TODO task 1: save to Postgres
    cfg = {"configurable": {"thread_id": ref}}
    out = app.invoke({"ref": ref, "amount": int(arg)} if cmd == "start" else Command(resume=arg), cfg)
    print("waiting for approval:" if "__interrupt__" in out else "done:", out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
