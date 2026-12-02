


import psycopg
import time

from db import get_readonly_connection
from sql_guard import validate_sql
from datetime import date, datetime, time as datetime_time
from decimal import Decimal
from metadata import DATA_PROVENANCE, search_metadata
# database tools to be used by the gemini agent

from db import get_readonly_connection

# get database tables, colums and data types
def get_database_schema() -> dict:
    """
    Retrieve the database tables, column names, data types,
    and nullability information.

    Use this tool to understand the database structure
    before generating SQL queries.
    """
    query = """
        SELECT
            table_name,
            column_name,
            data_type,
            is_nullable
        FROM information_schema.columns
        WHERE table_schema = 'public'
        AND table_name IN (
            'airport',
            'airline',
            'flight',
            'delay'
        )
        ORDER BY table_name, ordinal_position;
    """
#dictionary to store database structure
    schema = {}

#connect using restricted database cred
    with get_readonly_connection() as conn:
        with conn.cursor() as cur:
            #metadata query
            cur.execute(query)
            #retrieve all returned rows
            rows = cur.fetchall()

            #organize columns by their associated table
            for table, column, data_type, nullable in rows:

                if table not in schema:
                    schema[table] = []

                schema[table].append({
                    "column": column,
                    "data_type": data_type,
                    "nullable" : nullable
                })
        return schema

def get_database_relationships() -> list:
    """
    Retrieve primary and foreign key relationships
    between database tables.

    Use this tool to determine how tables should be
    joined when answering aviation-related questions.
    """
    #metadata
    query = """
        SELECT
            t.relname AS table_name,
            c.conname AS constraint_name,
            CASE c.contype
                WHEN 'p' THEN 'PRIMARY KEY'
                WHEN 'f' THEN 'FOREIGN KEY'
            END AS constraint_type,
            pg_get_constraintdef(c.oid) AS definition
        FROM pg_constraint c
        JOIN pg_class t
            ON c.conrelid = t.oid
        JOIN pg_namespace n
            ON t.relnamespace = n.oid
        WHERE n.nspname = 'public'
        AND t.relname IN (
            'airport',
            'airline',
            'flight',
            'delay'
        )
        AND c.contype IN ('p', 'f')
        ORDER BY t.relname, constraint_type;
    """
    #store 

    relationships=[]

    #connect using restricted ver

    with get_readonly_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query)

            rows = cur.fetchall()

            #convert ea constraint into dictionary
            for table, name, constraint_type, definition in rows:

                relationships.append({
                    "table": table,
                    "constraint_name": name,
                    "constraint_type": constraint_type,
                    "definition": definition
                })
    return relationships

#turning postgres into json compatible vals
def serialize_value(value):
    if isinstance(value,(date, datetime, datetime_time)):
        return value.isoformat();

    #convert decimal vals into numbers

    if isinstance(value, Decimal):
        return float(value)

    return value





##ACCEPTING SWL QUERY PREVENTING UNAUTHORIZED SQL EXE
#Overall protecting integrity and getting information


def execute_readonly_sql(query: str) -> dict:
    """
    Validate and execute a read-only PostgreSQL SELECT query.

    Args:
        query: A PostgreSQL SELECT statement using
               authorized database tables and functions.

    Returns:
        Query results containing columns, rows, row count,
        truncation status, and execution time, or an error.
    """
    #validate sql before connecting to db

    valid, message = validate_sql(query)

    if not valid:
        return{
            "success": False,
            "error": message
        }
    #measure exe time

    start_time = time.perf_counter()

    try:
        with get_readonly_connection() as conn:
            conn.read_only = True
            with conn.cursor() as cur:
                #limiting query time
                cur.execute("SET LOCAL statement_timeout = '5s';")
               
                #restricting 
                cur.execute("SET LOCAL search_path = pg_catalog, public;")

                #execute validated SQL
                cur.execute(query)

                columns = [column.name for column in cur.description]

                rows = cur.fetchmany(501)

                truncated = len(rows) > 500

                rows = rows[:500]

            execution_time = (time.perf_counter() - start_time) * 1000

            return {
                "success": True,
                "columns": columns,
                "rows": [
                [serialize_value(value) for value in row]
                for row in rows],
                "row_count": len(rows),
                "truncated": truncated,
                "execution_time_ms": round(execution_time, 2)
            }
    except psycopg.Error as error:
        return{
            "success": False,
            "error": str(error)
        }
        

def get_provenance(table: str = "all") -> dict:
    """
    Retrieve the origin, processing history, limitations,
    record counts and historical coverage of aviation data.

    Args:
        table: airport, airline, flight, delay, or all.

    Returns:
        Static dataset provenance and current database statistics.
    """
    table = table.strip().lower()
    #validate requested table
    if table != "all" and table not in DATA_PROVENANCE:
        return {

            "success": False,
            "error": "Unknown table.",
            "available_tables": list(DATA_PROVENANCE.keys())
        
        }


    #determine which tables to check

    selected_tables = (
        list(DATA_PROVENANCE.keys())
        if table == "all"
        else [table]
    )

    results = {}
    for table_name in selected_tables:
        #get static provenance
        provenance = DATA_PROVENANCE[table_name].copy()
        #retrieve current database record count
        count_result = execute_readonly_sql(
            f"SELECT COUNT(*) AS record_count FROM {table_name}"
        )


        if count_result["success"]:
            provenance["record_count"] = count_result["rows"][0][0]
        
        else:
            provenance["record_count"] = None
            provenance["count_error"] = count_result["error"]

        #retrieve actual historical context for flight rec
        if table_name == "flight":

            coverage_result = execute_readonly_sql(
                """
                SELECT
                    MIN(flight_date) AS earliest_date,
                    MAX(flight_date) AS latest_date
                FROM flight
                """
            )
            if coverage_result["success"]:
                dates = coverage_result["rows"][0]
                provenance["historical_coverage"] = {
                    "earliest_date": dates[0],
                    "latest_date": dates[1]
                }
            else:
                provenance["historical_coverage"] = None
                provenance["coverage_error"] = coverage_result["error"]


        results[table_name] = provenance

    return {
        "success": True,
        "provenance": results
    }










##TESTING
if __name__ == "__main__":
    import json

    test_queries = [

        #count all flights
        "SELECT COUNT(*) FROM flight;",

        #retrieve airport records
        "SELECT * FROM airport LIMIT 5;",

        #calculate average arrival delay by airline
        """
        SELECT a.name, AVG(f.arrival_delay) AS avg_delay
        FROM flight f
        JOIN airline a
            ON f.airline_id = a.airline_id
        GROUP BY a.name
        ORDER BY avg_delay DESC
        LIMIT 5;
        """,

        #unauthorized operation
        "DELETE FROM flight;",

        #unauthorized table
        "SELECT * FROM flight_staging;",

        #unauthorized table in JOIN
        "SELECT * FROM flight JOIN flight_staging ON TRUE;",

        #invalid column
        "SELECT nonexistent_column FROM flight;",

        #test result limit
        "SELECT * FROM flight LIMIT 600;"
    ]

    for query in test_queries:

        print("Query:", query.strip())

        result = execute_readonly_sql(query)

       #limit displayed records during testing
        preview = result.copy()

        if result["success"]:
            preview["rows"] = result["rows"][:3]

        print(json.dumps(preview, indent=4, default=str))
        print("-" * 50)
            




