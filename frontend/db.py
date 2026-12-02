import os
from pathlib import Path
import pandas as pd
import psycopg
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / '.env')

def query(sql, params=()):
    with psycopg.connect(host=os.getenv(
        'DB_HOST',
        'localhost',
    ), port=os.getenv(
        'DB_PORT',
        '5432',
    ), dbname=os.getenv(
        'DB_NAME',
        'aeroquery',
    ), user=os.getenv('DB_USER'), password=os.getenv('DB_PASSWORD'), connect_timeout=5) as conn:
        with conn.cursor() as cur:
            cur.execute('SET TRANSACTION READ ONLY')
            cur.execute("SET LOCAL statement_timeout = '8s'")
            cur.execute(sql, params)
            return pd.DataFrame(cur.fetchall(), columns=[c.name for c in cur.description])
