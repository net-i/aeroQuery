
--following makes INSERT statements to fill real flight table w data
--done by matching each flight to its airline and dep/arrival airports

INSERT INTO flight (
    flight_date,
    flight_number,
    airline_id,
    origin_airport_id,
    destination_airport_id,
    scheduled_departure,
    scheduled_arrival,
    departure_delay,
    arrival_delay,
    cancelled,
    diverted,
    distance_miles
)
SELECT
    s.flight_date,
    s.flight_number,
    a.airline_id,
    orig.airport_id,
    dest.airport_id,
    make_time(s.scheduled_departure / 100,
              s.scheduled_departure % 100, 0),
    make_time(s.scheduled_arrival / 100,
              s.scheduled_arrival % 100, 0),
    s.departure_delay,
    s.arrival_delay,
    COALESCE(s.cancelled, 0) = 1,
    COALESCE(s.diverted, 0) = 1,
    s.distance
FROM flight_staging s
JOIN airline a ON s.airline_code = a.airline_code
JOIN airport orig ON s.origin = orig.iata_code
JOIN airport dest ON s.dest = dest.iata_code;