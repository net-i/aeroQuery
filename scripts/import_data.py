
from pathlib import Path
import pandas as pd
import os

import psycopg
from dotenv import load_dotenv


##the following is ETL script for the raw aviation data so that it can fit the
##aeroquery database schema. It will import the airports and airlines tables



#find main AeroQuery folder
project = Path(__file__).resolve().parent.parent

# load database credentials from .env
load_dotenv(project / ".env")

# connect to PostgreSQL
with psycopg.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
) as conn:

    # Check that Python can access tables
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM airport;")
        count = cur.fetchone()[0]

        print("Successfully connected to AeroQuery!!")
        print(f"Airports currently in database: {count}")


#data import script for aero database
def import_airports():
    file = project / "data" / "raw" / "airports.csv"
    ## read airport dataset
    airports = pd.read_csv(file, low_memory=False)

    ## select only needed columns with an IATA code and city

    airports = airports.dropna(
        subset=["iata_code", "name", "municipality"]
    )

    #split so one record per IATA code
    airports = airports.drop_duplicates(subset=["iata_code"])
  
    with psycopg.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD")
        ) as conn:
         
        with conn.cursor() as cur:
                for _, row in airports.iterrows():
                    cur.execute(
                        """INSERT INTO airport (iata_code, icao_code, name, city, country, latitude, longitude)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                        (
                            row["iata_code"],
                            row["ident"],
                            row["name"],
                            row["municipality"],
                            row["iso_country"],
                            row["latitude_deg"] if pd.notna(row["latitude_deg"]) else None,
                            row["longitude_deg"] if pd.notna(row["longitude_deg"]) else None
                        )
                    )

    print(f"Imported {len(airports)} airports!")



##same thing but for airlines now


def import_airlines():
    file = project / "data" / "processed" / "flights_sample.csv"

    ## read airline dataset from sample
    airlines = pd.read_csv(file, usecols=["AIRLINE", "AIRLINE_CODE"])

    #remove dupes and missing codes
    airlines = airlines.dropna(subset=["AIRLINE", "AIRLINE_CODE"])
    airlines = airlines.drop_duplicates(subset=["AIRLINE_CODE"])

    with psycopg.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD")
        ) as conn:
         
        with conn.cursor() as cur:
                for _, row in airlines.iterrows():
                    cur.execute(
                        """ INSERT INTO airline (airline_code, name) VALUES (%s, %s) ON CONFLICT (airline_code) DO NOTHING;""",
                        (row["AIRLINE_CODE"], row["AIRLINE"])
                    )

    print(f"processed {len(airlines)} airlines!!!!")

def check_flight_airports():
    file = project / "data" / "processed" / "flights_sample.csv"
    flights = pd.read_csv(file, usecols=["ORIGIN", "DEST"])

     #collect every airport code used in the flight sample
    flight_codes = set(flights["ORIGIN"].dropna())
    flight_codes.update(flights["DEST"].dropna())

    with psycopg.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD")
        ) as conn:
        with conn.cursor() as cur:
                cur.execute("SELECT iata_code FROM airport;")
                airport_codes = {row[0] for row in cur.fetchall()}


    missing = sorted(flight_codes - airport_codes)

    print(f"Airport codes in flight sample: {len(flight_codes)}")
    print(f"Airport codes found in database: {len(flight_codes) - len(missing)}")
    print(f"Missing airport codes: {len(missing)}")
    print(f"Missing codes: {missing}")



def inspect_missing_airports():
    file = project / "data" / "raw" / "airports.csv"

    airports = pd.read_csv(file, low_memory=False)

    missing = airports[
        airports["iata_code"].isin(["ISN", "PBI"])
    ]

    print(missing[
        ["ident", "iata_code", "name", "municipality", "iso_country"]
    ].to_string(index=False))



def inspect_missing_airports():
    file = project / "data" / "raw" / "airports.csv"

    airports = pd.read_csv(file, low_memory=False)

    missing = airports[
        airports["iata_code"].isin(["ISN", "PBI"])
    ]

    print(missing[
        ["ident", "iata_code", "name", "municipality", "iso_country"]
    ].to_string(index=False))



check_flight_airports()
