##following will read the delay csv that been prepared
##ir will then find the correct data (like flight id) a
#and then itll insert into the delay table in the database


from pathlib import Path
import os
import pandas as pd
import psycopg
from dotenv import load_dotenv

# find project files
project = Path(__file__).resolve().parent.parent
load_dotenv(project / ".env")

source = project / "data" / "processed" / "delays_staging.csv"

# Read prepared delay records
delays = pd.read_csv(source)

print(f"Prepared delay records: {len(delays)}")

# Connect to AeroQuery
with psycopg.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
) as conn:

    with conn.cursor() as cur:

        # Insert delays by matching each record to its flight
        insert_sql = """
            INSERT INTO delay (flight_id, delay_type, delay_duration)
            SELECT
                f.flight_id,
                %s,
                %s
            FROM flight f
            JOIN airline a ON f.airline_id = a.airline_id
            JOIN airport origin ON f.origin_airport_id = origin.airport_id
            JOIN airport dest ON f.destination_airport_id = dest.airport_id
            WHERE f.flight_date = %s
              AND a.airline_code = %s
              AND f.flight_number = %s
              AND origin.iata_code = %s
              AND dest.iata_code = %s
              AND NOT EXISTS (
                  SELECT 1
                  FROM delay d
                  WHERE d.flight_id = f.flight_id
                    AND d.delay_type = %s
              )
        """

        records = [
            (
                row.delay_type,
                row.delay_duration,
                row.flight_date,
                row.airline_code,
                row.flight_number,
                row.origin,
                row.dest,
                row.delay_type
            )
            for row in delays.itertuples(index=False)
        ]

        # Insert records in batches
        cur.executemany(insert_sql, records)

    # Transaction commits automatically if successful

print("Delay import finished!")
