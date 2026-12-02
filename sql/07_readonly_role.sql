--restricted role for LLM

-- create the role only if it does not already exist
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_roles
        WHERE rolname = 'aeroquery_readonly'
    ) THEN
        CREATE ROLE aeroquery_readonly WITH LOGIN;
    END IF;
END
$$;

--role access to aeroquery database
GRANT CONNECT ON DATABASE aeroquery TO aeroquery_readonly;

--allow access to public schema
GRANT USAGE ON SCHEMA public TO aeroquery_readonly;

--allowing agent to read the 4 core tables

GRANT SELECT ON TABLE 
    public.airport,
    public.airline,
    public.flight,
    public.delay
TO aeroquery_readonly;

--Make transactions read-only by default
ALTER ROLE aeroquery_readonly
SET default_transaction_read_only = on;

--Prevent excessively long queries
ALTER ROLE aeroquery_readonly
SET statement_timeout = '5s';