##implementing backend connections

import os
import psycopg
from dotenv import load_dotenv


#load enviornment variables
load_dotenv()
def get_connection():
    return psycopg.connect(

        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        connect_timeout=5
    )
##restircted connection 
def get_readonly_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.environ["DB_READONLY_USER"],
        password=os.environ["DB_READONLY_PASSWORD"],
        connect_timeout=5
    )


#TESTING
if __name__ == "__main__":
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                #verify the connected database and user
                cur.execute(""" SELECT current_database(), current_user;""")

                result = cur.fetchone()

                print("Database connection successful!")
                print("Database:", result[0])
                print("User:", result[1])

                #verifying access to flight records
                cur.execute("SELECT COUNT(*) FROM flight;")

                flight_count = cur.fetchone()[0]

                print("Total flights:", flight_count)
    except psycopg.Error as error:
        print("Database connection failed:", error)