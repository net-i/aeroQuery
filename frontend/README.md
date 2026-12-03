# AeroQuery frontend

Run from the repository root with your virtual environment active:

    python -m pip install -r requirements.txt
    python -m streamlit run frontend/app.py

Use the root `.env.example` to create a root `.env`. Set the Gemini API key and model, database host, port, name and restricted database credentials. A populated PostgreSQL database and the restricted role from `sql/07_readonly_role.sql` are required for live mode. Set the restricted role password separately. Do not commit `.env`.

Preview mode uses the Phase 2 report. Disable it to use the live database and Gemini assistant. The assistant calls `ask_agent_detailed` and stores responses in Streamlit session state. Each question is independent. Tables, optional charts and SQL evidence use returned rows. Weather observations and independent result verification are not implemented. The backend can report recorded weather delay causes and dataset provenance.

If upgrading an existing frontend, remove the old `frontend/db.py` and `frontend/.env.example`. The root backend versions remain authoritative. The frontend helper is now `frontend_db.py`.
