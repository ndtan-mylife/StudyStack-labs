"""Money transfer agent. Run: python g05/solution.py start <id> <amount>  |  python g05/solution.py resume <id> yes|no"""
import sys
from typing import TypedDict

import psycopg
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

DB = "postgresql://postgres:dev@127.0.0.1:55499/lab"


class State(TypedDict, total=False):
    ref: str
    amount: int
    ok: bool


def approve(s: State):
    # interrupt stops the graph; on the next run it returns the value of Command(resume=...)
    return {"ok": interrupt({"ref": s["ref"], "amount": s["amount"], "question": "Transfer this amount?"}) == "yes"}


def transfer(s: State):
    with psycopg.connect(DB) as db:
        db.execute("INSERT INTO ledger (ref, amount) VALUES (%s, %s) ON CONFLICT (ref) DO NOTHING", (s["ref"], s["amount"]))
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
    with PostgresSaver.from_conn_string(DB) as saver:
        saver.setup()  # create the checkpoint tables; running it again is fine
        app = g.compile(checkpointer=saver)
        cfg = {"configurable": {"thread_id": ref}}
        out = app.invoke({"ref": ref, "amount": int(arg)} if cmd == "start" else Command(resume=arg), cfg)
    print("waiting for approval:" if "__interrupt__" in out else "done:", out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
