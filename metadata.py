#metadata information

##dictionary
TABLE_METADATA = {
    "airport": {
        "description": "Airport identification and geographic information.",
        "primary_key": "airport_id",
        "columns": {
            "iata_code": "IATA airport identification code.",
            "icao_code": (
                "Airport identifier imported from the OurAirports ident field. "
                "Not necessarily a verified ICAO code."
            ),
            "country": "ISO country code associated with the airport.",
            "latitude": "Geographic latitude in decimal degrees.",
            "longitude": "Geographic longitude in decimal degrees."
        }
    },
 "airline": {
        "description": "Airline identification information.",
        "primary_key": "airline_id",
        "columns": {
            "airline_code": "Airline identification code.",
            "name": "Name of the airline."
        }
    },

    "flight": {
        "description": "Historical flight operation records.",
        "primary_key": "flight_id",
        "columns":  {
            "flight_date": "Date of the historical flight.",
            "departure_delay": (
                "Departure delay in minutes. Negative values "
                "indicate early departures."
            ),
            "arrival_delay": (
                "Arrival delay in minutes. Negative values "
                "indicate early arrivals."
            ),
            "cancelled": "Indicates whether the flight was cancelled.",
            "diverted": "Indicates whether the flight was diverted.",
            "distance_miles": "Flight distance in miles.",
            "scheduled_departure": (
            "Scheduled departure time, not actual departure time."
            ),
            "scheduled_arrival": (
                "Scheduled arrival time, not actual arrival time."
            ),
            "flight_number": (
                "Flight number, which may be reused across airlines and dates."
            ),
        }
    },

    "delay": {
        "description": "Delay categories associated with flights.",
        "primary_key": "delay_id",
        "columns": {
            "flight_id": "References the associated flight.",
            "delay_type": (
            "Recorded delay category: Carrier, Weather, NAS, "
            "Security or Late Aircraft." ),
            "delay_duration": (
                "Positive recorded delay duration in minutes. "
                "Missing and non-positive durations were excluded."
            ),
        }
    }
}


def search_metadata(keyword: str) -> dict:
    """
    Search aviation database metadata for table descriptions,
    column meanings, and measurement units.

    Args:
        keyword: A table name, column name, or relevant
                 aviation terminology.

    Returns:
        Matching table and column metadata.
    """
    keyword = keyword.strip().lower()
    results = {}

    if not keyword:
        return results

    #search ea table and its associated metadata
    for table, metadata in TABLE_METADATA.items():
        #match table name/description
        if(
            keyword in table.lower()
            or keyword in metadata["description"].lower()
        ):
            results[table] = metadata
            continue

        #search individual col def

        matching_columns = {}

        for column, description in metadata["columns"].items():
            if(
                keyword in column.lower()
                or keyword in description.lower()
            ):
                matching_columns[column] = description

        if matching_columns:
           results[table] = {
                "description": metadata["description"],
                "columns": matching_columns
            }
    return results




#TESTING
if __name__ == "__main__":

    import json

    test_keywords = [
        "arrival_delay",
        "airport",
        "minutes",
        "cancelled",
        "distance",
        "unknown"
    ]

    for keyword in test_keywords:

        print("Keyword:", keyword)

        print(json.dumps(
            search_metadata(keyword),
            indent=4
        ))

        print("-" * 50)
##sources for ea database table (for provenance!!)


DATA_PROVENANCE = {

    "airport": {
        "source": "OurAirports",
        "raw_file": "data/raw/airports.csv",
        "processing_scripts": [
            "scripts/import_data.py"
        ],
        "transformations": [
            "Removed records missing IATA codes, names or municipalities.",
            "Removed duplicate IATA codes.",
            "Selected relevant identification and geographic fields."
        ],
        "limitations": [
            "Airports without required identification fields are excluded."
        ]
    },

    "airline": {
        "source": "Kaggle historical flight dataset",
        "raw_file": "data/raw/flights.csv",
        "processed_file": "data/processed/flights_sample.csv",
        "processing_scripts": [
            "scripts/sample_flights.py",
            "scripts/import_data.py"
        ],
        "transformations": [
            "Extracted airline codes and names from sampled flights.",
            "Removed missing values and duplicate airline codes."
        ],
        "limitations": [
            "Only airlines represented in the flight sample are included."
        ]
    },

    "flight": {
        "source": "Kaggle historical flight dataset",
        "raw_file": "data/raw/flights.csv",
        "processed_files": [
            "data/processed/flights_sample.csv",
            "data/processed/flights_staging.csv"
        ],
        "processing_scripts": [
            "scripts/sample_flights.py",
            "scripts/prepare_flights.py"
        ],
        "transformations": [
            "Read the original dataset in chunks of 100,000 rows.",
            "Randomly sampled approximately 1% of each chunk.",
            "Limited the combined sample to 20,000 records.",
            "Used random seed 42 for reproducibility.",
            "Renamed columns to align with the database schema."
        ],
        "limitations": [
            "Contains sampled historical flight records.",
            "Does not represent all aviation operations.",
            "Does not provide real-time flight information.",
            "Departure and arrival times are scheduled times.",
            "Does not contain separate meteorological observations."
        ]
    },

    "delay": {
        "source": "Kaggle historical flight dataset",
        "raw_file": "data/raw/flights.csv",
        "processed_file": "data/processed/delays_staging.csv",
        "processing_scripts": [
            "scripts/prepare_delays.py",
            "scripts/import_delays.py"
        ],
        "transformations": [
            "Converted five delay columns into individual records.",
            "Removed missing and non-positive delay durations.",
            "Mapped delay categories to readable names."
        ],
        "delay_categories": [
            "Carrier",
            "Weather",
            "NAS",
            "Security",
            "Late Aircraft"
        ],
        "limitations": [
            "Only positive recorded delay durations are included.",
            "A flight may have multiple delay categories.",
            "Weather delays do not provide actual weather observations."
        ]
    }
}
