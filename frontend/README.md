# AeroQuery frontend
Copy this frontend folder into your existing aeroQuery repository. No existing files need replacing.

From the repository root:

    python -m venv .venv
    # Windows PowerShell: .venv\Scripts\Activate.ps1
    # macOS/Linux: source .venv/bin/activate
    python -m pip install -r frontend/requirements.txt
    cd frontend
    python -m streamlit run app.py

Open http://localhost:8501. Preview mode starts by default and uses only Phase 2 report counts and five documented airline rows. All other results require PostgreSQL. For live mode, use your repository root .env with the DB_HOST, DB_PORT, DB_NAME, DB_USER and DB_PASSWORD keys (see .env.example). Prefer a dedicated SELECT-only database role, provisioned by your database administrator. The app additionally uses a read-only transaction and statement timeout. Disable report preview using the sidebar. No data import is performed by this frontend.

The assistant supports five predefined questions, not arbitrary Gemini requests. It intentionally does not execute user-generated SQL. SQL and chart evidence are displayed, but independent verification, weather, provenance and persistent audit logging are pending. The airport traffic query excludes cancelled flights, unlike the original demonstration query. Flight and airport browsing is limited to 500 rows. No live database or Gemini credentials were included in the supplied repository; runtime integration must be tested locally.
