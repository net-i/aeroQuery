--the following has queries we can use to check functionality!

--AeroQuery: Aviation Analytics

--example 1: Which airlines experience the most delays?

SELECT
    a.name AS airline,
    COUNT(*) AS total_flights,
    ROUND(AVG(f.departure_delay), 2) AS avg_departure_delay,
    ROUND(AVG(f.arrival_delay), 2) AS avg_arrival_delay
FROM flight f
JOIN airline a
    ON f.airline_id = a.airline_id
WHERE f.cancelled = FALSE
GROUP BY a.name
ORDER BY avg_arrival_delay DESC NULLS LAST;

--example 2: what are the most common delay causes?
SELECT
    d.delay_type,
    COUNT(*) AS occurrences,
    ROUND(SUM(d.delay_duration), 2) AS total_delay_minutes,
    ROUND(AVG(d.delay_duration), 2) AS avg_delay_minutes
FROM delay d
GROUP BY d.delay_type
ORDER BY occurrences DESC;


--example 3: How many flights departed from each airport?
SELECT
   a.iata_code AS airport,
    COUNT(*) AS departures
FROM flight f
JOIN airport a
    ON f.origin_airport_id = a.airport_id
GROUP BY a.iata_code
ORDER BY departures DESC
LIMIT 10;