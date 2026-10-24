-- Temporary staging table for Kaggle flight data
CREATE TABLE IF NOT EXISTS flight_staging (
    flight_date DATE,
    airline_code VARCHAR(10),
    flight_number INTEGER,
    origin VARCHAR(3),
    dest VARCHAR(3),
    scheduled_departure INTEGER,
    scheduled_arrival INTEGER,
    departure_delay NUMERIC(8,2),
    arrival_delay NUMERIC(8,2),
    cancelled NUMERIC,
    diverted NUMERIC,
    distance NUMERIC(8,2)
);