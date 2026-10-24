from pathlib import Path
import pandas as pd
##preparing the csv to match database columns and have no mitmachtes
##will then \cope in postgres in terminal
project = Path(__file__).resolve().parent.parent

source = project / "data" / "processed" / "flights_sample.csv"
output = project / "data" / "processed" / "flights_staging.csv"

columns = {
    "FL_DATE": "flight_date",
    "AIRLINE_CODE": "airline_code",
    "FL_NUMBER": "flight_number",
    "ORIGIN": "origin",
    "DEST": "dest",
    "CRS_DEP_TIME": "scheduled_departure",
    "CRS_ARR_TIME": "scheduled_arrival",
    "DEP_DELAY": "departure_delay",
    "ARR_DELAY": "arrival_delay",
    "CANCELLED": "cancelled",
    "DIVERTED": "diverted",
    "DISTANCE": "distance"
}

flights = pd.read_csv(source, usecols=list(columns.keys()))
flights = flights.rename(columns=columns)
flights = flights[list(columns.values())]

flights.to_csv(output, index=False)

print(f"Prepared {len(flights)} flights!")
print(f"Saved to: {output}")