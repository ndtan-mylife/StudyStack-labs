"""One way to pass. Look only after you have tried."""


def transfer(conn, user, key, src, dst, amount):
    if amount <= 0 or src == dst:
        return "refused"
    asked = f"{src}>{dst}:{amount}"
    with conn.transaction():  # all of it, or none of it
        new = conn.execute("INSERT INTO requests VALUES (%s, %s, %s, NULL) ON CONFLICT DO NOTHING RETURNING 1", (user, key, asked)).fetchone()
        if not new:  # a twin request waits at the INSERT until the first one has finished
            old, result = conn.execute("SELECT asked, result FROM requests WHERE user_id = %s AND key = %s", (user, key)).fetchone()
            return result if old == asked else "refused"
        rows = dict(conn.execute("SELECT id, owner FROM accounts WHERE id IN (%s, %s) ORDER BY id FOR UPDATE", (src, dst)).fetchall())  # lower number first
        if rows.get(src) != user or dst not in rows:
            result = "refused"
        elif not conn.execute("UPDATE accounts SET balance = balance - %s WHERE id = %s AND balance >= %s RETURNING 1", (amount, src, amount)).fetchone():
            result = "not enough"
        else:
            conn.execute("UPDATE accounts SET balance = balance + %s WHERE id = %s", (amount, dst))
            conn.execute("INSERT INTO ledger VALUES (%s, %s, %s, %s), (%s, %s, %s, %s)", (user, key, src, -amount, user, key, dst, amount))
            result = "done"
        conn.execute("UPDATE requests SET result = %s WHERE user_id = %s AND key = %s", (result, user, key))
    return result
