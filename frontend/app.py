import streamlit as st
import pandas as pd
import plotly.express as px
import sys
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / '.env')

from frontend_db import query
from queries import AIRLINE, CAUSES, SCHEMA, STATS, TEMPLATES, TRAFFIC

st.set_page_config(page_title='AeroQuery | Aviation Intelligence', page_icon='✈', layout='wide')
st.markdown("""<style>
.block-container {padding-top: 2rem; max-width: 1400px;}
[data-testid="stMetric"] {background: #f0f5fb; border: 1px solid #dce6f2; border-radius: 12px; padding: 18px; color:#14263e;}
[data-testid="stSidebar"] {background:#10243d;}
[data-testid="stSidebar"] * {color:#f0f5ff;}
[data-testid="stSidebar"] input {accent-color:#60a5fa;}
</style>""", unsafe_allow_html=True)
with st.sidebar:
    st.title('✈ AeroQuery')
    st.caption('AVIATION INTELLIGENCE / TEAM 9')
    page = st.radio('Workspace', [
        'Overview',
        'AI Assistant',
        'Flights',
        'Airports',
        'Airlines',
        'Delay Analysis',
        'Database Schema',
    ])
    st.divider()
    demo = st.toggle('Report preview mode', value=True)
    st.caption('Weather and persistent audit logs are not implemented.')
    st.caption('All live queries are read-only.')
st.title(page)
st.caption('AeroQuery / Aviation operations analytics')
if demo:
    st.info('Report preview: historical Phase 2 figures only. No live database query is executed.')
else:
    st.caption('Live PostgreSQL mode. Results describe the loaded dataset, not current flight conditions.')
REPORT = pd.DataFrame({'airline': [
    'Allegiant Air',
    'JetBlue Airways',
    'Envoy Air',
    'American Airlines Inc.',
    'Frontier Airlines Inc.',
], 'total_flights': [
    343,
    740,
    842,
    2433,
    406,
], 'avg_departure_delay': [
    16.51,
    17.84,
    10.36,
    12.15,
    11.39,
], 'avg_arrival_delay': [
    16.32,
    13.15,
    6.69,
    6.12,
    5.77,
]})

def fetch(sql, params=()):
    if demo:
        if sql == STATS:
            return pd.DataFrame([dict(flights=20000, airports=8693, airlines=18, delays=5593)])
        if sql == AIRLINE:
            return REPORT.copy()
        st.warning('This view requires the live database. Switch off report preview in the sidebar.')
        return None
    try:
        return query(sql, params)
    except Exception:
        st.error('Database query failed. Check the PostgreSQL server, credentials, permissions and schema.')
        return None

def show(df, x=None, y=None, sql=None):
    if df is None:
        return
    if df.empty:
        st.info('No matching records.')
        return
    if x and y:
        chart = df[[x, y]].copy()
        chart[y] = pd.to_numeric(chart[y], errors='coerce')
        st.plotly_chart(px.bar(
            chart,
            x=x,
            y=y,
            template='plotly_white',
            color_discrete_sequence=['#2879c7'],
        ), use_container_width=True)
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button(
        'Download CSV',
        df.to_csv(index=False),
        file_name='aeroquery_results.csv',
        mime='text/csv',
        key='download_' + str(sql),
    )
    if sql:
        with st.expander('View SQL and evidence'):
            st.code(sql, language='sql')
            st.write(f'Returned rows: {len(df)}')
            st.write('Source: Phase 2 report excerpt' if demo else 'Source: PostgreSQL read-only transaction')
            st.caption('Independent agent verification is not implemented.')

if page == 'Overview':
    stats = fetch(STATS)
    if stats is not None:
        for col, key in zip(st.columns(4), ['flights', 'airports', 'airlines', 'delays']):
            col.metric(key.title(), f'{stats.iloc[0][key]:,}')
    st.subheader('Airline arrival delays (minutes)')
    if demo:
        st.caption('Top five airlines from the Phase 2 report, page 9.')
    show(fetch(AIRLINE), 'airline', 'avg_arrival_delay', AIRLINE)
elif page == 'AI Assistant':
    st.subheader('Ask AeroQuery')
    if demo:
        st.caption('Report preview supports predefined questions only. Disable preview to use Gemini.')
    else:
        st.caption('Ask a question about the historical aviation dataset. Each question is processed independently.')
    if 'agent_history' not in st.session_state:
        st.session_state.agent_history = []
    if st.button('Clear conversation'):
        st.session_state.agent_history = []
    example = st.selectbox('Example questions', list(TEMPLATES))
    selected = st.button('Ask selected question')
    typed = st.chat_input('Ask about aviation operations')
    if selected or typed:
        q = typed if typed else example
        with st.spinner('Processing question...'):
            if demo:
                match = next(
                    (k for k in TEMPLATES if k.lower().rstrip('?') == q.strip().lower().rstrip('?')),
                    None,
                )
                result = {'answer': 'This question requires live mode.', 'queries': []}
                if match:
                    sql, x, y = TEMPLATES[match]
                    df = fetch(sql)
                    if df is not None:
                        result = {
                            'answer': 'Results from the Phase 2 report preview.',
                            'queries': [{
                                'success': True,
                                'sql': sql,
                                'columns': list(df.columns),
                                'rows': df.values.tolist(),
                                'row_count': len(df),
                            }],
                        }
            else:
                try:
                    from agent import ask_agent_detailed
                    result = ask_agent_detailed(q)
                except Exception:
                    result = {
                        'answer': 'The agent could not complete the request. Check Gemini configuration, backend dependencies and PostgreSQL connectivity.',
                        'queries': [],
                    }
            st.session_state.agent_history.append((q, result, demo))
    for i, (q, result, mode) in enumerate(st.session_state.agent_history):
        if mode != demo:
            continue
        with st.chat_message('user'):
            st.write(q)
        with st.chat_message('assistant'):
            st.write(result.get('answer', 'No response generated.'))
            if result.get('model'):
                st.caption(f"Model: {result['model']}")
            for j, evidence in enumerate(result.get('queries', [])):
                with st.expander(f'SQL and evidence {j + 1}', expanded=True):
                    st.code(evidence.get('sql', ''), language='sql')
                    if not evidence.get('success'):
                        st.warning('Query failed. No results to display.')
                        continue
                    df = pd.DataFrame(evidence.get('rows', []), columns=evidence.get('columns', []))
                    st.write(f"Returned rows: {evidence.get('row_count', len(df))}")
                    if evidence.get('execution_time_ms') is not None:
                        st.caption(f"Execution time: {evidence['execution_time_ms']} ms")
                    if evidence.get('truncated'):
                        st.warning('Results were truncated by the backend.')
                    st.dataframe(df, hide_index=True, use_container_width=True)
                    if not df.empty:
                        st.download_button('Download CSV', df.to_csv(index=False),
                                           f'query_{i}_{j}.csv', key=f'csv{i}_{j}')
                        if df.columns.is_unique and len(df.columns) > 1:
                            numeric = list(df.select_dtypes(include='number').columns)
                            if numeric:
                                y = st.selectbox('Chart value', numeric, key=f'y{i}_{j}')
                                x = st.selectbox('Chart category', [c for c in df.columns if c != y], key=f'x{i}_{j}')
                                st.plotly_chart(px.bar(df, x=x, y=y, template='plotly_white'),
                                                key=f'chart{i}_{j}', use_container_width=True)
            if result.get('tool_calls'):
                with st.expander('Agent tool history'):
                    st.json(result['tool_calls'])
            if not mode:
                st.caption('SQL validation is handled by the backend. Independent result verification is not implemented.')
elif page == 'Flights':
    c1, c2, c3 = st.columns(3)
    origin = c1.text_input('Origin IATA').strip().upper()
    dest = c2.text_input('Destination IATA').strip().upper()
    status = c3.selectbox('Status', ['All', 'Cancelled', 'Not cancelled', 'Diverted'])
    sql = """
        SELECT f.flight_id, f.flight_date, f.flight_number,
               a.name AS airline, o.iata_code AS origin,
               d.iata_code AS destination, f.departure_delay,
               f.arrival_delay, f.cancelled, f.diverted, f.distance_miles
        FROM flight f
        JOIN airline a ON a.airline_id = f.airline_id
        JOIN airport o ON o.airport_id = f.origin_airport_id
        JOIN airport d ON d.airport_id = f.destination_airport_id
        WHERE TRUE
    """
    params = []
    if origin:
        sql += ' AND o.iata_code=%s'
        params.append(origin)
    if dest:
        sql += ' AND d.iata_code=%s'
        params.append(dest)
    sql += {
        'All': '',
        'Cancelled': ' AND f.cancelled',
        'Not cancelled': ' AND NOT f.cancelled',
        'Diverted': ' AND f.diverted',
    }[status]
    sql += ' ORDER BY f.flight_date DESC,f.flight_id LIMIT 500'
    st.caption('Up to 500 matching records.')
    show(fetch(sql, params), sql=sql)
elif page == 'Airports':
    term = st.text_input('Search airport code, name or city').strip()
    sql = """
        SELECT airport_id, iata_code, icao_code, name, city,
               country, latitude, longitude
        FROM airport
        WHERE iata_code ILIKE %s OR name ILIKE %s OR city ILIKE %s
        ORDER BY iata_code
        LIMIT 500
    """
    show(fetch(sql, tuple(['%' + term + '%'] * 3)), sql=sql)
    st.subheader('Busiest origin airports (non-cancelled flights)')
    show(fetch(TRAFFIC), 'airport', 'departures', TRAFFIC)
elif page == 'Airlines':
    if not demo:
        show(fetch('SELECT airline_code,name FROM airline ORDER BY name'))
    else:
        st.caption('Top five airlines from the Phase 2 report.')
    show(fetch(AIRLINE), 'airline', 'avg_arrival_delay', AIRLINE)
elif page == 'Delay Analysis':
    st.subheader('Delay causes')
    show(fetch(CAUSES), 'delay_type', 'occurrences', CAUSES)
    st.subheader('Airline average arrival delay')
    show(fetch(AIRLINE), 'airline', 'avg_arrival_delay', AIRLINE)
elif page == 'Database Schema':
    st.caption('Schema documented in the repository SQL DDL.')
    for table, fields in SCHEMA.items():
        with st.expander(table, expanded=True):
            st.write(fields)
    st.graphviz_chart('digraph { rankdir=LR; airline -> flight [label="1:N"]; airport -> flight [label="origin 1:N"]; airport -> flight [label="destination 1:N"]; flight -> delay [label="1:N"]; }')
