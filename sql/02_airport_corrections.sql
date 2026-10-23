--adding information that was previously missing
--done to avoid conflictr within the database 
-- Ensure that all airports are represented in the database

INSERT INTO airport (iata_code, icao_code, name, city, country)
SELECT 'PBI', 'KPBI', 'Palm Beach International Airport', 'West Palm Beach', 'US'
WHERE NOT EXISTS (
    SELECT 1 FROM airport WHERE iata_code = 'PBI'
);

INSERT INTO airport (iata_code, icao_code, name, city, country)
SELECT 'ISN', 'KISN', 'Sloulin Field International Airport', 'Williston', 'US'
WHERE NOT EXISTS (
    SELECT 1 FROM airport WHERE iata_code = 'ISN'
);