import pandas as pd
from db import get_readonly_connection


def query(sql, params=()):
    with get_readonly_connection() as conn:
        conn.read_only = True
        with conn.cursor() as cur:
            cur.execute("SET LOCAL statement_timeout = '5s'")
            cur.execute('SET LOCAL search_path = pg_catalog, public')
            cur.execute(sql, params)
            return pd.DataFrame(
                cur.fetchall(), columns=[column.name for column in cur.description]
            )
