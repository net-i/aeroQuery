STATS = """SELECT
    (SELECT COUNT(*) FROM flight) AS flights,
    (SELECT COUNT(*) FROM airport) AS airports,
    (SELECT COUNT(*) FROM airline) AS airlines,
    (SELECT COUNT(*) FROM delay) AS delays"""
AIRLINE = '''SELECT a.name AS airline, COUNT(*) AS total_flights,
ROUND(AVG(f.departure_delay),2) AS avg_departure_delay,
ROUND(AVG(f.arrival_delay),2) AS avg_arrival_delay
FROM flight f JOIN airline a ON f.airline_id = a.airline_id
WHERE NOT f.cancelled GROUP BY a.name
ORDER BY avg_arrival_delay DESC NULLS LAST'''
CAUSES = '''SELECT delay_type, COUNT(*) AS occurrences,
ROUND(SUM(delay_duration),2) AS total_delay_minutes,
ROUND(AVG(delay_duration),2) AS avg_delay_minutes
FROM delay GROUP BY delay_type ORDER BY occurrences DESC'''
TRAFFIC = '''SELECT a.iata_code AS airport, COUNT(*) AS departures
FROM flight f JOIN airport a ON f.origin_airport_id = a.airport_id
WHERE NOT f.cancelled GROUP BY a.iata_code ORDER BY departures DESC LIMIT 10'''
CANCEL = '''SELECT a.name AS airline, COUNT(*) AS scheduled_flights,
COUNT(*) FILTER (WHERE f.cancelled) AS cancellations,
ROUND(100.0 * COUNT(*) FILTER (WHERE f.cancelled) / COUNT(*),2) AS cancellation_pct
FROM flight f JOIN airline a ON f.airline_id = a.airline_id
GROUP BY a.name ORDER BY cancellation_pct DESC'''
TEMPLATES = {
    'Which airlines have the highest average arrival delay?': (AIRLINE,'airline','avg_arrival_delay'),
    'What are the most common delay causes?': (CAUSES,'delay_type','occurrences'),
    'Which airports have the most departures?': (TRAFFIC,'airport','departures'),
    'Which airlines have the highest cancellation rate?': (CANCEL,'airline','cancellation_pct'),
    'How many records are in the database?': (STATS,None,None),
}
SCHEMA = {
    'airport': 'airport_id (PK), iata_code, icao_code, name, city, country, latitude, longitude',
    'airline': 'airline_id (PK), airline_code, name',
    'flight': 'flight_id (PK), flight_date, flight_number, airline_id (FK), origin_airport_id (FK), destination_airport_id (FK), scheduled_departure, scheduled_arrival, departure_delay, arrival_delay, cancelled, diverted, distance_miles',
    'delay': 'delay_id (PK), flight_id (FK), delay_type, delay_duration',
}
