#gemini integration


import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

#import existing database tools

from tools import (
    get_database_schema,
    get_database_relationships,
    execute_readonly_sql
)

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


#verifying exists

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing")

client = genai.Client(api_key=API_KEY)
SYSTEM_INSTRUCTION = """
You are AeroQuery, an AI-powered aviation analytics assistant.

Your purpose is to answer user questions using historical
aviation data stored in a PostgreSQL relational database.

You have access to three database tools:

1. get_database_schema:
   Discover available tables, columns, and data types.

2. get_database_relationships:
   Discover primary and foreign key relationships.

3. execute_readonly_sql:
   Execute validated read-only PostgreSQL queries.

Follow these rules:

- Inspect the database schema before generating SQL.
- Inspect table relationships when JOINs are required.
- Use PostgreSQL syntax.
- Only generate read-only SELECT queries.
- Never invent table names, column names, or database results.
- Use aggregation when answering statistical questions.
- Limit detailed record retrieval when possible.
- If a query fails, inspect the error and correct the query.
- Base your answers on actual database results.
- Inform the user when results are incomplete or truncated.
- Do not present historical records as real-time flight data.
- Explain results clearly and concisely.
"""
##tools for agent
DATABASE_TOOLS=[
    get_database_schema,
    get_database_relationships,
    execute_readonly_sql
]

##defining tools for agent

def ask_agent(question:str) -> str:
    #configuring gemini with instruction and tools
    config = types.GenerateContentConfig(
        system_instruction = SYSTEM_INSTRUCTION,
        tools=DATABASE_TOOLS,

        #limiting number of automatic function calling iterations (aka gemini determines which tools are necessary_for question)
        automatic_function_calling=types.AutomaticFunctionCallingConfig(
            maximum_remote_calls=10
        )
    )

    #send user question to gemini
    response = client.models.generate_content(
        model=MODEL,
        contents=question,
        config=config
    )

    return response.text or "No response generated"

#TESTING
if __name__ == "__main__":

    print("AeroQuery AI Agent")
    print("Model:", MODEL)
    print("Type 'exit' to quit.")
    print("-" * 50)

    while True:

        #retrieve user question
        question = input("\nQuestion: ").strip()

        #exit terminal application
        if question.lower() == "exit":
            break

        #reject empty questions
        if not question:
            continue

        try:

            #send question to agent
            answer = ask_agent(question)

            print("\nAeroQuery:", answer)

        except Exception as error:

            #prevent application from crashing
            print("Agent error:", error)