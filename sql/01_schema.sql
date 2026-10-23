--aeroquerey database schema
--instructions for table creation and relationships!


  
--table 1 airports (Utilizes OurAirports dastset)
-- defines airport codes, and location information
Create TABLE IF NOT EXISTS airport (
    airport_id SERIAL PRIMARY KEY,
    iata_code VARCHAR(3) NOT NULL,
    icao_code VARCHAR(10),
    name VARCHAR(255) NOT NULL,
    city VARCHAR(150) NOT NULL, 
    country VARCHAR(10),
    latitude DECIMAL(9,6),
    longitude DECIMAL(9,6)
);

--table 2 airlines (Utilizes OpenFlights dataset)
CREATE TABLE airline(
    airline_id serial PRIMARY KEY,
    airline_code VARCHAR(10) UNIQUE NOT NULL,
    name VARCHAR(150) NOT NULL
);

---table 3 flights (Utilizes OpenFlights dataset)
-- defines flight information, including departure and arrival airports, and flight times
Create TABLE flight (
    flight_id SERIAL PRIMARY KEY,
    flight_date DATE NOT NULL,
    flight_number INTEGER,

    --RELATIONSHIP TO OTHER TABLES
    airline_id INTEGER NOT NULL REFERENCES airline(airline_id), 
    origin_airport_id INTEGER NOT NULL REFERENCES airport(airport_id),
    destination_airport_id INTEGER NOT NULL REFERENCES airport(airport_id),

    --flight details
    scheduled_departure TIME,
    scheduled_arrival TIME,
    departure_delay NUMERIC(8,2),
    arrival_delay NUMERIC(8,2),
    cancelled BOOLEAN NOT NULL DEFAULT FALSE,
    diverted BOOLEAN NOT NULL DEFAULT FALSE,
    distance_miles NUMERIC(8,2)
);


--table 4 delays (5 types in kaggle, ea w different causes) (one to many w flights)

CREATE TABLE delay (
    delay_id SERIAL PRIMARY KEY,
    flight_id INTEGER NOT NULL REFERENCES flight(flight_id),
    delay_type VARCHAR(50) NOT NULL,
    delay_duration NUMERIC(8,2) NOT NULL
);