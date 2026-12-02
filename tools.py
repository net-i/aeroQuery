#database tools to be used by the gemini agent

from db import get_readonly_connection

# get database tables, colums and data types
def get_database_schema():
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

def get_database_relationships():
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

















if __name__ == "__main__":
    import json

    schema = get_database_schema()

    print(json.dumps(schema, indent=4))

            




