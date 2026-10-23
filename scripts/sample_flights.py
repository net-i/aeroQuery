
from pathlib import Path
import pandas as pd

# finding project directory
project = Path(__file__).resolve().parent.parent

input_file = project / "data" / "raw" / "flights.csv"
output_file = project / "data" / "processed" / "flights_sample.csv"

# Columns needed for AeroQuery database
columns = [
    "FL_DATE", "AIRLINE", "AIRLINE_CODE", "FL_NUMBER",
    "ORIGIN", "DEST", "CRS_DEP_TIME", "CRS_ARR_TIME",
    "DEP_DELAY", "ARR_DELAY", "CANCELLED", "DIVERTED",
    "DISTANCE", "DELAY_DUE_CARRIER", "DELAY_DUE_WEATHER",
    "DELAY_DUE_NAS", "DELAY_DUE_SECURITY",
    "DELAY_DUE_LATE_AIRCRAFT"
]

samples = []

# instead of loading the entire CSV, taking small chunks at ransdom 
for chunk in pd.read_csv(input_file, usecols=columns, chunksize=100_000):
    # Randomly sample about 1% of each chunk
    sample = chunk.sample(frac=0.01, random_state=42)
    samples.append(sample)

# combine samples with limit of 20,000 rows
flights = pd.concat(samples, ignore_index=True)

if len(flights) > 20_000:
    flights = flights.sample(n=20_000, random_state=42)

# Save our smaller dataset
output_file.parent.mkdir(parents=True, exist_ok=True)
flights.to_csv(output_file, index=False)

print(f"Sample created: {len(flights):,} flights")
print(f"Saved to: {output_file}")
print(f"Unique airlines: {flights['AIRLINE_CODE'].nunique()}")
print(f"Unique origin airports: {flights['ORIGIN'].nunique()}")
