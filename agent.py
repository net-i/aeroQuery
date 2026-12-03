#gemini integration


import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

#import existing database tools

from tools import (
    get_database_schema,
    get_database_relationships,
    execute_readonly_sql,
    search_metadata,
    get_provenance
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
4. search_metadata:
   Retrieve column definitions, measurement units,
   and meanings of aviation terminology.

5. get_provenance:
   Retrieve dataset sources, processing history,
   historical coverage, record counts and limitations.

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
- Use search_metadata when column meanings, measurement
  units or aviation terminology require clarification.
- Use get_provenance when answering questions about data
  sources, historical coverage, sampling or limitations.
- Clearly distinguish sampled flight records from all
  aviation operations.
- Do not interpret scheduled flight times as actual times.
- Distinguish recorded weather-related delays from actual
  meteorological observations.
- Do not interpret delay record counts as unique flight
  counts without checking the associated flight IDs.
- Do not invent dataset sources or provenance information.
"""
##tools for agent
DATABASE_TOOLS=[
    get_database_schema,
    get_database_relationships,
    execute_readonly_sql,
    search_metadata,
    get_provenance
]

#detailed agent response w evidence

def ask_agent_detailed(question:str) -> dict:
    #store tool calls and queries for each individual question
    tool_calls = []
    queries = []

    #wrapper for database schema
    def tracked_schema() -> dict:
        """Retrieve database tables, columns and data types."""

        result = get_database_schema()
        tool_calls.append({
            "tool": "get_database_schema"
        })
        return result
    def tracked_relationships() -> list:
        """Retrieve primary and foreign key relationships."""

        result = get_database_relationships()

        tool_calls.append({
            "tool": "get_database_relationships"
        })

        return result
    #wrapper for sql execution
    def tracked_sql(query: str) -> dict:
        """Validate and execute a read-only PostgreSQL SELECT query."""
        result = execute_readonly_sql(query)

        tool_calls.append({
            "tool": "execute_readonly_sql",
            "success": result["success"]
        })
        #storing
        queries.append({
            "sql": query,
            **result
        })
        return result
    #wrapper for metadata
    def tracked_metadata(keyword: str) -> dict:
        """Search column definitions, terminology and measurement units."""
        result = search_metadata(keyword)

        tool_calls.append({
            "tool": "search_metadata",
            "keyword": keyword
        })

        return result

    #wrapper for provenance
    def tracked_provenance(table: str = "all") -> dict:
        """Retrieve dataset origins, processing history and limitations."""
        result = get_provenance(table)


        tool_calls.append({
            "tool": "get_provenance",
            "table": table,
            "success": result["success"]
        })
        return result
    #og names and configurationn
    tracked_schema.__name__ = "get_database_schema"
    tracked_relationships.__name__ = "get_database_relationships"
    tracked_sql.__name__ = "execute_readonly_sql"
    tracked_metadata.__name__ = "search_metadata"
    tracked_provenance.__name__ = "get_provenance"

    #register tracked versions of database tools
    tracked_tools = [
        tracked_schema,
        tracked_relationships,
        tracked_sql,
        tracked_metadata,
        tracked_provenance
    ]

    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        tools=tracked_tools,
        automatic_function_calling=types.AutomaticFunctionCallingConfig(
            disable=True
        )
    )
    functions = {tool.__name__: tool for tool in tracked_tools}
    contents = [types.Content(role="user", parts=[types.Part.from_text(text=question)])]
    answer = "The agent reached its tool-call limit without a final answer."

    for _ in range(15):
        response = client.models.generate_content(
            model=MODEL, contents=contents, config=config
        )
        if not response.candidates or not response.candidates[0].content:
            answer = "Gemini returned no usable response."
            break
        content = response.candidates[0].content
        calls = [p.function_call for p in content.parts or [] if p.function_call]
        if not calls:
            answer = response.text or "No response generated"
            break

        contents.append(content)
        parts = []
        for call in calls:
            try:
                result = functions[call.name](**(call.args or {}))
                if not isinstance(result, dict):
                    result = {"result": result}
            except Exception as exc:
                result = {"error": str(exc)}
            part = types.Part.from_function_response(name=call.name, response=result)
            if getattr(call, "id", None):
                part.function_response.id = call.id
            parts.append(part)
        contents.append(types.Content(role="user", parts=parts))

    #return structured response
    return {
        "question": question,
        "answer": answer,
        "model": MODEL,
        "tool_calls": tool_calls,
        "queries": queries
    }


#normal agent response (no meta)
def ask_agent(question: str) -> str:
    result = ask_agent_detailed(question)
    return result["answer"]

















##TESTING
if __name__ == "__main__":

    print("AeroQuery AI Agent")
    print(f"Model: {MODEL}")
    print("Type 'exit' to quit.")
    print("-" * 50)

    while True:

        question = input("\nQuestion: ").strip()

        if question.lower() == "exit":
            break

        if not question:
            continue

        try:
            answer = ask_agent(question)

            print("\nAeroQuery:", answer)

        except Exception as e:
            print("Agent error:", e)