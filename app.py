import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="✈️ Flights Analysis",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;600;700&display=swap');

*, html, body, [class*="css"] { font-family: 'Sora', sans-serif !important; }

.stApp { background-color: #0f1117; }

[data-testid="stSidebar"] {
    background-color: #161b27;
    border-right: 1px solid #2a3550;
}
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] div { color: #c9d8f0 !important; }

[data-testid="metric-container"] {
    background: #161b27;
    border: 1px solid #2a3550;
    border-radius: 12px;
    padding: 18px 20px;
}
[data-testid="metric-container"] label {
    color: #7ba7cc !important;
    font-size: 0.78rem !important;
    font-weight: 600 !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}
[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-size: 1.9rem !important;
    font-weight: 700 !important;
}
[data-testid="stMetricDelta"] { font-size: 0.82rem !important; }

h1 { color: #ffffff !important; font-weight: 700 !important; }
h2 { color: #dce8f5 !important; font-weight: 600 !important; }
h3 { color: #b8d0e8 !important; font-weight: 600 !important; }
p, li { color: #c9d8f0 !important; }

[data-baseweb="tab-list"] {
    background: #161b27 !important;
    border-radius: 10px;
    padding: 4px;
    border: 1px solid #2a3550;
    gap: 4px;
}
[data-baseweb="tab"] {
    color: #7ba7cc !important;
    border-radius: 7px !important;
    padding: 8px 18px !important;
    font-weight: 500 !important;
}
[aria-selected="true"] {
    background: #1e4d8c !important;
    color: #ffffff !important;
}

[data-testid="stRadio"] label { color: #c9d8f0 !important; }
[data-testid="stWidgetLabel"] p { color: #7ba7cc !important; font-weight: 500 !important; }
[data-testid="stAlert"] { background: #161b27 !important; border-color: #2a3550 !important; color: #c9d8f0 !important; }
[data-testid="stDataFrame"] { border-radius: 10px; border: 1px solid #2a3550; }
</style>
""", unsafe_allow_html=True)

# ── Plotly base layout ─────────────────────────────────────────────────────────
BASE = dict(
    paper_bgcolor="#0f1117",
    plot_bgcolor="#161b27",
    font=dict(family="Sora, sans-serif", color="#c9d8f0", size=12),
    title_font=dict(color="#ffffff", size=15, family="Sora, sans-serif"),
    legend=dict(bgcolor="#161b27", bordercolor="#2a3550", borderwidth=1,
                font=dict(color="#c9d8f0")),
    xaxis=dict(gridcolor="#1e2d45", linecolor="#2a3550",
               tickfont=dict(color="#c9d8f0"), title_font=dict(color="#b8d0e8")),
    yaxis=dict(gridcolor="#1e2d45", linecolor="#2a3550",
               tickfont=dict(color="#c9d8f0"), title_font=dict(color="#b8d0e8")),
    margin=dict(t=55, b=40, l=50, r=30),
)

BLUE   = "#4a9edd"
ORANGE = "#f0833a"
GREEN  = "#3ddc84"
RED    = "#e05c5c"
YELLOW = "#f5c842"
PURPLE = "#a070d0"
TEAL   = "#30c9b0"
SEQ    = [BLUE, ORANGE, GREEN, RED, YELLOW, PURPLE, TEAL,
          "#e87dba", "#7bc8f0", "#ffaa55"]

def layout(**kwargs):
    """Merge BASE, letting callers override xaxis/yaxis title without key conflict."""
    merged = {k: v for k, v in BASE.items()}
    for k, v in kwargs.items():
        if k in ('xaxis', 'yaxis') and isinstance(v, dict):
            merged[k] = {**BASE.get(k, {}), **v}
        else:
            merged[k] = v
    return merged

# ── Data loading ───────────────────────────────────────────────────────────────
@st.cache_data(show_spinner="Loading data…")
def load_csv(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)

    drop_cols = ['AIRLINE_DOT','TAXI_OUT','WHEELS_OFF','WHEELS_ON',
                 'TAXI_IN','DOT_CODE','FL_NUMBER']
    df.drop(columns=[c for c in drop_cols if c in df.columns], inplace=True)

    delay_cols = ['DELAY_DUE_CARRIER','DELAY_DUE_WEATHER','DELAY_DUE_NAS',
                  'DELAY_DUE_SECURITY','DELAY_DUE_LATE_AIRCRAFT']
    for c in delay_cols:
        if c in df.columns:
            df[c] = df[c].fillna(0)

    if 'CANCELLATION_CODE' in df.columns:
        df['CANCELLATION_CODE'] = df['CANCELLATION_CODE'].fillna('Not Cancelled')
    if 'CRS_ELAPSED_TIME' in df.columns:
        df.dropna(subset=['CRS_ELAPSED_TIME'], inplace=True)

    if 'FL_DATE' in df.columns:
        df['FL_DATE'] = pd.to_datetime(df['FL_DATE'], errors='coerce')
        df['YEAR']     = df['FL_DATE'].dt.year
        df['MONTH']    = df['FL_DATE'].dt.month
        df['DAY']      = df['FL_DATE'].dt.day
        df['DAY_NAME'] = df['FL_DATE'].dt.day_name()

    if 'DEP_DELAY' in df.columns:
        df['DELAY_more_15'] = (df['DEP_DELAY'] > 15).astype(int)

    return df


@st.cache_data(show_spinner=False)
def build_aggs(_df):
    active = _df[_df['CANCELLED'] == 0] if 'CANCELLED' in _df.columns else _df

    airline_agg = _df.groupby('AIRLINE').agg(
        Flights    =('FL_DATE', 'count'),
        Avg_Delay  =('DEP_DELAY', 'mean'),
        Cancel_Pct =('CANCELLED', 'mean'),
    ).reset_index()
    airline_agg['Cancel_Pct'] *= 100

    airport_agg = _df.groupby('ORIGIN').agg(
        Flights    =('FL_DATE', 'count'),
        Avg_Delay  =('DEP_DELAY', 'mean'),
        Cancel_Pct =('CANCELLED', 'mean'),
    ).reset_index()
    airport_agg['Cancel_Pct'] *= 100

    yearly = _df.groupby('YEAR').agg(
        Total_Flights=('FL_DATE', 'count'),
        Delay_Pct    =('DELAY_more_15', 'mean'),
        Cancel_Pct   =('CANCELLED', 'mean'),
        Avg_Delay    =('DEP_DELAY', 'mean'),
    ).reset_index()
    yearly['Delay_Pct']  *= 100
    yearly['Cancel_Pct'] *= 100

    monthly = _df.groupby('MONTH').agg(
        Flights  =('FL_DATE', 'count'),
        Delay_Pct=('DELAY_more_15', 'mean'),
    ).reset_index()
    monthly['Delay_Pct'] *= 100

    delay_cols = ['DELAY_DUE_CARRIER','DELAY_DUE_WEATHER','DELAY_DUE_NAS',
                  'DELAY_DUE_SECURITY','DELAY_DUE_LATE_AIRCRAFT']
    present = [c for c in delay_cols if c in active.columns]
    dm = active[present].mean().reset_index()
    dm.columns = ['Cause', 'Avg_Minutes']
    dm['Cause'] = dm['Cause'].str.replace('DELAY_DUE_', '').str.title()
    dm = dm.sort_values('Avg_Minutes', ascending=False)

    return airline_agg, airport_agg, yearly, monthly, dm


# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ✈️ Flights Analysis")
    st.markdown("---")

    uploaded_file = st.file_uploader("📂 Upload CSV file", type=["csv"])

    st.markdown("---")
    page = st.radio("", ["📊 Overview", "✈️ Airlines", "🏢 Airports",
                          "⏱ Delay Causes", "📅 Trends"],
                    label_visibility="collapsed")
    st.markdown("---")
    st.markdown("**Filters**")

# ── Load ───────────────────────────────────────────────────────────────────────
if uploaded_file is None:
    st.info("👈 Please upload your flights CSV file from the sidebar to get started.")
    st.stop()

try:
    import tempfile, os
    with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as tmp:
        tmp.write(uploaded_file.read())
        tmp_path = tmp.name
    df = load_csv(tmp_path)
    os.unlink(tmp_path)
except Exception as e:
    st.error(f"❌ Error loading file: {e}")
    st.stop()

active_df = df[df['CANCELLED'] == 0] if 'CANCELLED' in df.columns else df
airline_agg, airport_agg, yearly, monthly, delay_means = build_aggs(df)

with st.sidebar:
    all_airlines = sorted(df['AIRLINE'].dropna().unique().tolist()) if 'AIRLINE' in df.columns else []
    sel_airlines = st.multiselect("Filter Airlines", all_airlines, default=[])
    if sel_airlines:
        airline_agg = airline_agg[airline_agg['AIRLINE'].isin(sel_airlines)]

    if 'YEAR' in df.columns:
        years = sorted(df['YEAR'].dropna().astype(int).unique().tolist())
        sel_years = st.multiselect("Filter Years", years, default=[])
        if sel_years:
            yearly = yearly[yearly['YEAR'].isin(sel_years)]

    st.markdown("---")
    st.caption(f"📦 {len(df):,} flights loaded")


# ══════════════════════════════════════════════════════════════════════════════
# OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════
if page == "📊 Overview":
    st.title("✈️ U.S. Flights Analysis Dashboard")
    st.markdown("Exploring delay & cancellation patterns — 2019 to 2023.")
    st.markdown("---")

    avg_del  = active_df['DEP_DELAY'].mean() if 'DEP_DELAY' in active_df.columns else 0
    avg_can  = df['CANCELLED'].mean() * 100   if 'CANCELLED' in df.columns else 0
    delay_r  = df['DELAY_more_15'].mean() * 100 if 'DELAY_more_15' in df.columns else 0

    c1,c2,c3,c4,c5 = st.columns(5)
    c1.metric("Total Flights",     f"{len(df):,}")
    c2.metric("Airlines",          f"{df['AIRLINE'].nunique()}" if 'AIRLINE' in df.columns else "—")
    c3.metric("Airports",          f"{df['ORIGIN'].nunique()}"  if 'ORIGIN'  in df.columns else "—")
    c4.metric("Avg Delay",         f"{avg_del:.1f} min")
    c5.metric("Cancellation Rate", f"{avg_can:.2f}%")

    st.markdown("---")
    col1, col2 = st.columns([1.4, 1])

    with col1:
        st.markdown("### Flights per Year")
        fig = go.Figure(go.Bar(
            x=yearly['YEAR'].astype(str), y=yearly['Total_Flights'],
            marker=dict(color=SEQ[:len(yearly)],
                        line=dict(color='rgba(255,255,255,0.1)', width=1)),
            text=yearly['Total_Flights'].apply(lambda x: f"{x:,.0f}"),
            textposition='outside', textfont=dict(color='#ffffff', size=11),
            hovertemplate="<b>%{x}</b><br>Flights: %{y:,.0f}<extra></extra>",
        ))
        fig.update_layout(**BASE, height=340, title="Total Flights per Year")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("### Performance Split")
        on_time = max(0, 100 - delay_r - avg_can)
        fig = go.Figure(go.Pie(
            labels=["On Time", "Delayed >15 min", "Cancelled"],
            values=[on_time, delay_r, avg_can],
            hole=0.55,
            marker=dict(colors=[GREEN, YELLOW, RED],
                        line=dict(color='#0f1117', width=3)),
            textinfo='label+percent',
            textfont=dict(color='#ffffff', size=12),
        ))
        fig.update_layout(
            paper_bgcolor="#0f1117", plot_bgcolor="#0f1117",
            font=dict(color="#c9d8f0"), height=340,
            title=dict(text="Overall Performance", font=dict(color='#ffffff', size=15)),
            legend=dict(bgcolor="#161b27", bordercolor="#2a3550", borderwidth=1,
                        font=dict(color="#c9d8f0")),
            margin=dict(t=55,b=20,l=20,r=20),
            annotations=[dict(
                text=f"{on_time:.1f}%<br>On Time",
                x=0.5, y=0.5, font=dict(size=15, color='#ffffff'), showarrow=False,
            )],
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Delay & Cancellation Trend")
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(
        x=yearly['YEAR'].astype(str), y=yearly['Total_Flights'],
        name="Total Flights", opacity=0.25, marker=dict(color=BLUE),
    ), secondary_y=True)
    fig.add_trace(go.Scatter(
        x=yearly['YEAR'].astype(str), y=yearly['Delay_Pct'],
        name="Delay Rate %", mode="lines+markers",
        line=dict(color=YELLOW, width=3), marker=dict(size=10),
    ), secondary_y=False)
    fig.add_trace(go.Scatter(
        x=yearly['YEAR'].astype(str), y=yearly['Cancel_Pct'],
        name="Cancel Rate %", mode="lines+markers",
        line=dict(color=RED, width=3, dash='dash'), marker=dict(size=10),
    ), secondary_y=False)
    fig.update_layout(**BASE, height=360, title="Year-over-Year Trends")
    fig.update_yaxes(title_text="Rate (%)", secondary_y=False,
                     gridcolor="#1e2d45", tickfont=dict(color="#c9d8f0"),
                     title_font=dict(color="#b8d0e8"))
    fig.update_yaxes(title_text="Total Flights", secondary_y=True,
                     gridcolor="rgba(0,0,0,0)", tickfont=dict(color="#c9d8f0"),
                     title_font=dict(color="#b8d0e8"))
    st.plotly_chart(fig, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# AIRLINES
# ══════════════════════════════════════════════════════════════════════════════
elif page == "✈️ Airlines":
    st.title("✈️ Airline Performance")
    st.markdown("---")

    df_a = airline_agg.copy()
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("✅ Best Delay",         df_a.loc[df_a['Avg_Delay'].idxmin(),  'AIRLINE'])
    c2.metric("❌ Worst Delay",        df_a.loc[df_a['Avg_Delay'].idxmax(),  'AIRLINE'])
    c3.metric("✅ Best Cancellation",  df_a.loc[df_a['Cancel_Pct'].idxmin(), 'AIRLINE'])
    c4.metric("❌ Worst Cancellation", df_a.loc[df_a['Cancel_Pct'].idxmax(), 'AIRLINE'])
    st.markdown("---")

    tab1, tab2, tab3 = st.tabs(["📊 Avg Delay", "❌ Cancellation", "🔵 Scatter"])

    with tab1:
        s = df_a.sort_values('Avg_Delay')
        fig = go.Figure(go.Bar(
            x=s['Avg_Delay'], y=s['AIRLINE'], orientation='h',
            marker=dict(
                color=s['Avg_Delay'],
                colorscale=[[0,GREEN],[0.5,YELLOW],[1,RED]],
                showscale=True,
                colorbar=dict(
                    title=dict(text='min', font=dict(color='#c9d8f0')),
                    tickfont=dict(color='#c9d8f0'),
                ),
            ),
            text=s['Avg_Delay'].round(1).astype(str)+' min',
            textposition='outside', textfont=dict(color='#ffffff', size=11),
            hovertemplate="<b>%{y}</b><br>%{x:.1f} min<extra></extra>",
        ))
        fig.update_layout(**layout(height=520, title="Average Departure Delay by Airline",
                                   xaxis=dict(title='Minutes')))
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        s = df_a.sort_values('Cancel_Pct')
        fig = go.Figure(go.Bar(
            x=s['Cancel_Pct'], y=s['AIRLINE'], orientation='h',
            marker=dict(color=s['Cancel_Pct'],
                        colorscale=[[0,TEAL],[0.5,ORANGE],[1,RED]],
                        showscale=True,
                        colorbar=dict(
                            title=dict(text='%', font=dict(color='#c9d8f0')),
                            tickfont=dict(color='#c9d8f0'),
                        )),
            text=s['Cancel_Pct'].round(2).astype(str)+'%',
            textposition='outside', textfont=dict(color='#ffffff', size=11),
            hovertemplate="<b>%{y}</b><br>%{x:.2f}%<extra></extra>",
        ))
        fig.update_layout(**layout(height=520, title='Cancellation Rate by Airline',
                                   xaxis=dict(title='Cancel %')))
        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        fig = px.scatter(
            df_a, x='Avg_Delay', y='Cancel_Pct', text='AIRLINE',
            color='Avg_Delay',
            color_continuous_scale=[[0,GREEN],[0.5,YELLOW],[1,RED]],
            size='Flights', size_max=35,
            labels={'Avg_Delay':'Avg Delay (min)', 'Cancel_Pct':'Cancellation (%)'},
        )
        fig.update_traces(
            textposition='top center',
            textfont=dict(color='#ffffff', size=10),
            marker=dict(line=dict(color='#0f1117', width=1)),
        )
        fig.update_layout(**BASE, height=500,
                          title="Delay vs Cancellation — Bubble Size = # Flights")
        st.plotly_chart(fig, use_container_width=True)

    with st.expander("📋 Full Airlines Table"):
        st.dataframe(df_a.sort_values('Avg_Delay').reset_index(drop=True),
                     use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# AIRPORTS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🏢 Airports":
    st.title("🏢 Airport Performance")
    st.markdown("---")

    df_ap = airport_agg.copy()
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Total Airports", len(df_ap))
    c2.metric("Best (Delay)",   df_ap.loc[df_ap['Avg_Delay'].idxmin(), 'ORIGIN'])
    c3.metric("Worst (Delay)",  df_ap.loc[df_ap['Avg_Delay'].idxmax(), 'ORIGIN'])
    c4.metric("Avg Delay",      f"{df_ap['Avg_Delay'].mean():.1f} min")
    st.markdown("---")

    tab1, tab2 = st.tabs(["🔝 Top / Bottom", "🔵 Explorer"])

    with tab1:
        n = st.slider("How many airports?", 5, 30, 15)
        cl, cr = st.columns(2)
        with cl:
            st.markdown("#### 🟢 Lowest Avg Delay")
            best = df_ap.nsmallest(n, 'Avg_Delay')
            fig = go.Figure(go.Bar(
                x=best['ORIGIN'], y=best['Avg_Delay'],
                marker=dict(color=GREEN),
                text=best['Avg_Delay'].round(1), textposition='outside',
                textfont=dict(color='#ffffff'),
                hovertemplate="<b>%{x}</b><br>%{y:.1f} min<extra></extra>",
            ))
            fig.update_layout(**BASE, height=380, title=f"Best {n} Airports")
            st.plotly_chart(fig, use_container_width=True)

        with cr:
            st.markdown("#### 🔴 Highest Avg Delay")
            worst = df_ap.nlargest(n, 'Avg_Delay')
            fig = go.Figure(go.Bar(
                x=worst['ORIGIN'], y=worst['Avg_Delay'],
                marker=dict(color=RED),
                text=worst['Avg_Delay'].round(1), textposition='outside',
                textfont=dict(color='#ffffff'),
                hovertemplate="<b>%{x}</b><br>%{y:.1f} min<extra></extra>",
            ))
            fig.update_layout(**BASE, height=380, title=f"Worst {n} Airports")
            st.plotly_chart(fig, use_container_width=True)

    with tab2:
        mn = float(df_ap['Avg_Delay'].min())
        mx = float(df_ap['Avg_Delay'].max())
        rng = st.slider("Avg Delay range (min)", mn, mx, (mn, mx))
        filtered = df_ap[(df_ap['Avg_Delay'] >= rng[0]) & (df_ap['Avg_Delay'] <= rng[1])]
        st.caption(f"{len(filtered)} airports shown")
        fig = px.scatter(
            filtered, x='Avg_Delay', y='Cancel_Pct', text='ORIGIN',
            color='Avg_Delay',
            color_continuous_scale=[[0,GREEN],[0.5,YELLOW],[1,RED]],
            size='Flights', size_max=30,
            labels={'Avg_Delay':'Avg Delay (min)', 'Cancel_Pct':'Cancel %'},
        )
        fig.update_traces(textposition='top center',
                          textfont=dict(size=8, color='#ffffff'),
                          marker=dict(line=dict(color='#0f1117', width=1)))
        fig.update_layout(**BASE, height=560,
                          title="Airport: Avg Delay vs Cancellation Rate")
        st.plotly_chart(fig, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# DELAY CAUSES
# ══════════════════════════════════════════════════════════════════════════════
elif page == "⏱ Delay Causes":
    st.title("⏱ Delay Causes Analysis")
    st.markdown("---")

    dm = delay_means.copy()
    total_min  = dm['Avg_Minutes'].sum()
    main_cause = dm.iloc[0]['Cause'] if not dm.empty else "N/A"
    carrier_share = (dm[dm['Cause']=='Carrier']['Avg_Minutes'].sum()
                     / total_min * 100) if total_min else 0

    c1,c2,c3 = st.columns(3)
    c1.metric("#1 Cause",        main_cause)
    c2.metric("Total Avg Delay", f"{total_min:.1f} min")
    c3.metric("Carrier Share",   f"{carrier_share:.0f}%")
    st.markdown("---")

    cl, cr = st.columns([1.3, 1])

    with cl:
        fig = go.Figure(go.Bar(
            x=dm['Cause'], y=dm['Avg_Minutes'],
            marker=dict(color=SEQ[:len(dm)],
                        line=dict(color='rgba(255,255,255,0.12)', width=1)),
            text=dm['Avg_Minutes'].round(2).astype(str)+' min',
            textposition='outside', textfont=dict(color='#ffffff', size=12),
            hovertemplate="<b>%{x}</b><br>%{y:.2f} min<extra></extra>",
        ))
        fig.update_layout(**layout(height=420, title="Avg Delay Minutes by Cause",
                                   yaxis=dict(title="Minutes")))
        st.plotly_chart(fig, use_container_width=True)

    with cr:
        fig = go.Figure(go.Pie(
            labels=dm['Cause'], values=dm['Avg_Minutes'],
            hole=0.45,
            marker=dict(colors=SEQ[:len(dm)],
                        line=dict(color='#0f1117', width=3)),
            textinfo='label+percent',
            textfont=dict(color='#ffffff', size=12),
        ))
        fig.update_layout(
            paper_bgcolor="#0f1117", plot_bgcolor="#0f1117",
            font=dict(color="#c9d8f0"), height=420,
            title=dict(text="Share of Each Cause",
                       font=dict(color='#ffffff', size=15)),
            legend=dict(bgcolor="#161b27", bordercolor="#2a3550",
                        borderwidth=1, font=dict(color="#c9d8f0")),
            margin=dict(t=55,b=20,l=20,r=20),
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Breakdown")
    cols = st.columns(len(dm))
    for i, (_, row) in enumerate(dm.iterrows()):
        pct = row['Avg_Minutes'] / total_min * 100 if total_min else 0
        cols[i].markdown(f"""
        <div style='background:#161b27;border:1px solid #2a3550;border-radius:12px;
                    padding:18px;text-align:center;'>
            <div style='color:#7ba7cc;font-size:0.72rem;font-weight:700;
                        text-transform:uppercase;letter-spacing:0.08em;margin-bottom:8px;'>
                {row['Cause']}
            </div>
            <div style='color:#ffffff;font-size:1.6rem;font-weight:700;'>
                {row['Avg_Minutes']:.1f}
            </div>
            <div style='color:#c9d8f0;font-size:0.8rem;'>min avg</div>
            <div style='color:{YELLOW};font-size:1rem;font-weight:700;margin-top:6px;'>
                {pct:.1f}%
            </div>
        </div>
        """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# TRENDS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📅 Trends":
    st.title("📅 Trends Over Time")
    st.markdown("---")

    st.markdown("### Monthly Flight Volume & Delay Rate")
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(
        x=monthly['MONTH'].astype(str), y=monthly['Flights'],
        name="Flights", opacity=0.35, marker=dict(color=BLUE),
        hovertemplate="Month %{x}<br>Flights: %{y:,.0f}<extra></extra>",
    ), secondary_y=True)
    fig.add_trace(go.Scatter(
        x=monthly['MONTH'].astype(str), y=monthly['Delay_Pct'],
        name="Delay Rate %", mode="lines+markers",
        line=dict(color=YELLOW, width=3), marker=dict(size=10),
        hovertemplate="Month %{x}<br>Delay: %{y:.2f}%<extra></extra>",
    ), secondary_y=False)
    fig.update_layout(**BASE, height=380, title="Delay Rate by Month")
    fig.update_yaxes(title_text="Delay Rate (%)", secondary_y=False,
                     gridcolor="#1e2d45", tickfont=dict(color="#c9d8f0"),
                     title_font=dict(color="#b8d0e8"))
    fig.update_yaxes(title_text="Total Flights", secondary_y=True,
                     gridcolor="rgba(0,0,0,0)", tickfont=dict(color="#c9d8f0"),
                     title_font=dict(color="#b8d0e8"))
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.markdown("### Year-over-Year Summary")
    col1, col2 = st.columns(2)

    with col1:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=yearly['YEAR'].astype(str), y=yearly['Delay_Pct'],
            name="Delay %", mode="lines+markers",
            line=dict(color=YELLOW, width=3), marker=dict(size=10),
        ))
        fig.add_trace(go.Scatter(
            x=yearly['YEAR'].astype(str), y=yearly['Cancel_Pct'],
            name="Cancel %", mode="lines+markers",
            line=dict(color=RED, width=3, dash='dash'), marker=dict(size=10),
        ))
        fig.update_layout(**layout(height=340, title="Delay & Cancel Rates by Year",
                                   yaxis=dict(title="Rate (%)")))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = go.Figure(go.Bar(
            x=yearly['YEAR'].astype(str), y=yearly['Avg_Delay'],
            marker=dict(color=SEQ[:len(yearly)],
                        line=dict(color='rgba(255,255,255,0.1)', width=1)),
            text=yearly['Avg_Delay'].round(1).astype(str)+' min',
            textposition='outside', textfont=dict(color='#ffffff', size=11),
            hovertemplate="<b>%{x}</b><br>Avg Delay: %{y:.1f} min<extra></extra>",
        ))
        fig.update_layout(**layout(height=340, title="Average Delay per Year",
                                   yaxis=dict(title="Minutes")))
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Summary Table")
    disp = yearly.copy()
    disp['YEAR']          = disp['YEAR'].astype(int)
    disp['Total_Flights'] = disp['Total_Flights'].apply(lambda x: f"{int(x):,}")
    disp['Delay_Pct']     = disp['Delay_Pct'].apply(lambda x: f"{x:.2f}%")
    disp['Cancel_Pct']    = disp['Cancel_Pct'].apply(lambda x: f"{x:.2f}%")
    disp['Avg_Delay']     = disp['Avg_Delay'].apply(lambda x: f"{x:.1f} min")
    disp.columns          = ["Year","Total Flights","Delay Rate","Cancel Rate","Avg Delay"]
    st.dataframe(disp, use_container_width=True, hide_index=True)

    st.info("📌 **2020 note:** The sharp drop in flights and delay rates reflects COVID-19's impact on U.S. aviation.")
