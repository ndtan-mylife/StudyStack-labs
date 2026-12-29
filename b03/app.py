"""Lab B03: move money while twenty people press at once and the power goes out. Only transfer() is yours."""


def transfer(conn, user, key, src, dst, amount):
    """Move `amount` from account src to account dst for `user`. Returns "done", "not enough" or "refused".

    conn is a psycopg connection outside any transaction (autocommit is on): use `with conn.transaction():`.
    The same user and key again returns the first answer and moves nothing. See schema.sql for the tables.
    """
    balance = conn.execute("SELECT balance FROM accounts WHERE id = %s", (src,)).fetchone()[0]
    if balance < amount:
        return "not enough"
    conn.execute("UPDATE accounts SET balance = %s WHERE id = %s", (balance - amount, src))
    conn.execute("UPDATE accounts SET balance = balance + %s WHERE id = %s", (amount, dst))
    return "done"
