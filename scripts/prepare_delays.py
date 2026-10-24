##following will covert the 5 delay comumps present in the OG kaggle
##data set into separate records in the delay table. This will allow for more accurate
##analysis of the delays and their causes.


from pathlib import Path
import pandas as pd

project = Path(__file__).resolve().parent.parent

source = project / "data" / "processed" / "flights_sample.csv"
output = project / "data" / "processed" / "delays_staging.csv"

# match the five Kaggle columns to readable delay kinsd
delay_columns = {
    "DELAY_DUE_CARRIER": "Carrier",
    "DELAY_DUE_WEATHER": "Weather",
    "DELAY_DUE_NAS": "NAS",
    "DELAY_DUE_SECURITY": "Security",
    "DELAY_DUE_LATE_AIRCRAFT": "Late Aircraft"
}

flights = pd.read_csv(source)

# turn the five delay columns into individual delay records
delays = flights.melt(
    id_vars=[
        "FL_DATE", "AIRLINE_CODE", "FL_NUMBER",
        "ORIGIN", "DEST"
    ],
    value_vars=list(delay_columns),
    var_name="delay_type",
    value_name="delay_duration"
)

# remove records with missing or zero delay durations if any
delays = delays.dropna(subset=["delay_duration"])
delays = delays[delays["delay_duration"] > 0].copy()

# change column names and delay labels
delays["delay_type"] = delays["delay_type"].map(delay_columns)

delays = delays.rename(columns={
    "FL_DATE": "flight_date",
    "AIRLINE_CODE": "airline_code",
    "FL_NUMBER": "flight_number",
    "ORIGIN": "origin",
    "DEST": "dest"
})

delays.to_csv(output, index=False)

print(f"Prepared {len(delays)} delay records!!!!")
print(f"Saved to: {output}")

