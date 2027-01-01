from pathlib import Path
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
import streamlit.components.v1 as components

# --- Page Config & Theme ---
st.set_page_config(
    page_title="Lagos Climate Explorer",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Deep navy scientific styling matching the SOW
st.markdown(
    """
    <style>
    .stApp { background-color: #0B1220; color: #E2E8F0; }
    [data-testid="stAppViewContainer"], [data-testid="stMain"] { overflow-anchor: none !important; }
    section[data-testid="stSidebar"] { background-color: #0F172A; border-right: 1px solid #1E293B; }
    div[data-testid="stMetric"] {
        background-color: #111C2E;
        border: 1px solid #1E293B;
        border-radius: 10px;
        padding: 14px 18px;
    }
    div[data-testid="stMetricLabel"] {
        color: #94A3B8;
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: unset !important;
        line-height: 1.2 !important;
    }
    div[data-testid="stMetricDelta"] {
        font-size: 0.72rem !important;
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: unset !important;
        line-height: 1.2 !important;
    }
    div[data-testid="stMetricDelta"] > div {
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: unset !important;
    }
    div[data-testid="stMetricValue"] {
        color: #F8FAFC;
        font-weight: 700;
        font-size: clamp(1.1rem, 1.5vw, 1.6rem) !important;
        line-height: 1.25 !important;
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: unset !important;
    }
    @media (max-width: 768px) {
        /* Reduce wasted side padding on phones */
        .block-container {
            padding-left: 1rem !important;
            padding-right: 1rem !important;
            padding-top: 2.5rem !important;
        }
        /* Stack st.columns cleanly instead of squishing them */
        div[data-testid="stHorizontalBlock"] {
            flex-wrap: wrap !important;
            gap: 0.75rem !important;
        }
        div[data-testid="column"] {
            min-width: 46% !important;
            flex: 1 1 46% !important;
        }
        /* Slightly tighter KPI card padding and text on small screens */
        div[data-testid="stMetric"] {
            padding: 10px 12px !important;
        }
        div[data-testid="stMetricValue"] {
            font-size: 1.25rem !important;
        }
        /* Only selected charts: keep them wide and swipe sideways */
        div[class*="st-key-wide_"] {
            overflow-x: auto !important;
        }
        div[class*="st-key-wide_"] div[data-testid="stElementContainer"] {
            min-width: 900px !important;
        }
    }
</style>
    """,
    unsafe_allow_html=True,
)

# Sharper chart downloads (exports at 3600px wide with descriptive filename)
CHART_FILENAMES = {
    "fig_trend": "lagos_temperature_trends",
    "fig_month": "lagos_monthly_climate_profile",
    "fig_hum": "lagos_humidity_through_time",
    "fig_dtr": "lagos_daily_temperature_range",
    "fig_custom": "lagos_custom_time_series",
    "fig_roll": "lagos_30day_rolling_mean_trends",
    "fig_cum": "lagos_cumulative_anomaly",
    "fig_anom": "lagos_annual_anomaly_bars",
    "fig_hi": "lagos_heat_index_vs_tmax",
    "fig_hi_days": "lagos_days_above_heat_index_thresholds",
    "fig_hi_heat": "lagos_seasonal_heat_intensity",
    "fig_hi_driver": "lagos_monthly_heat_drivers",
    "fig_hi_trend": "lagos_extreme_heat_over_time",
    "fig_cg": "lagos_daytime_vs_nighttime_cooling_gaps",
    "fig_ap": "lagos_apparent_temp_vs_heat_index",
    "fig_cm": "lagos_cooling_degree_days_muggy_days",
    "fig_s10": "lagos_typical_seasonal_cycle",
    "fig_s11": "lagos_monthly_distribution",
    "fig_s12": "lagos_shifting_seasons",
    "fig_s_an": "lagos_monthly_anomalies_heatmap",
    "fig_rf": "lagos_seasonal_rainfall_totals",
    "fig_d13": "lagos_variable_distribution",
    "fig_d14": "lagos_variable_relationships",
    "fig_corr": "lagos_correlation_matrix",
    "fig_cal": "lagos_daily_weather_calendar",
}


def chart_config(fig_name: str) -> dict:
    return {
        "toImageButtonOptions": {
            "format": "png",
            "filename": CHART_FILENAMES.get(fig_name, "lagos_climate_chart"),
            "width": 1200,
            "scale": 3,
        }
    }

# --- Load Real Processed Data ---
PROJECT_ROOT = Path(__file__).resolve().parent
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "lagos_daily.parquet"


@st.cache_data(ttl=3600)
def load_data() -> pd.DataFrame:
    df = pd.read_parquet(DATA_PATH)
    df["date"] = pd.to_datetime(df["date"])
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    return df


if not DATA_PATH.exists():
    st.error(f"Dataset not found at `{DATA_PATH}`. Run `python src\\data_loader.py` first.")
    st.stop()

df = load_data()

# --- Sidebar ---
with st.sidebar:
    st.markdown("### 🌤️ LAGOS CLIMATE")
    st.caption("LIVE CLIMATE ARCHIVE")
    st.divider()

    page = st.radio(
        "NAVIGATION",
        ["Overview", "Explore", "Calendar", "Data Explorer", "About"],
        index=0,
    )

    st.divider()
    st.markdown("**LOCATION**")
    st.caption("Lagos, Nigeria\n\n6.5244° N · 3.3792° E")

    st.divider()
    st.success("**LIVE ARCHIVE DATA**\n\nOpen-Meteo ERA5 + Forecast API (1950–present).", icon="✅")
    st.caption("v0.2 · Local Build")

# Close sidebar on mobile & scroll to top on page change
if st.session_state.get("last_page", page) != page:
    st.session_state["nav_count"] = st.session_state.get("nav_count", 0) + 1
    components.html(
        f"""
        <script>
        // run {st.session_state["nav_count"]}
        setTimeout(() => {{
            const doc = window.parent.document;

            // Reset scroll position across all possible Streamlit containers
            [
                '[data-testid="stMain"]',
                '[data-testid="stAppViewContainer"]',
                'section.main',
                'html',
                'body',
            ].forEach((sel) => {{
                const el = doc.querySelector(sel);
                if (el) el.scrollTo({{ top: 0, behavior: 'instant' }});
            }});
            window.parent.scrollTo({{ top: 0, behavior: 'instant' }});

            // Close sidebar on narrow screens (phones)
            if (window.parent.innerWidth <= 768) {{
                const btn = doc.querySelector('[data-testid="stSidebarCollapseButton"] button');
                if (btn) btn.click();
            }}
        }}, 300);
        </script>
        """,
        height=0,
    )
st.session_state["last_page"] = page

# --- Page Routing ---
if page == "Overview":
    st.title("Climate Overview")
    st.caption("Explore historical temperature, humidity, and rainfall patterns in Lagos, Nigeria since 1950.")

    # Date Filters: Presets + Year Slider + Synced Calendar Pickers
    min_date = df["date"].min().date()
    max_date = df["date"].max().date()
    min_year = int(df["year"].min())
    max_year = int(df["year"].max())
    default_start = pd.Timestamp("2000-01-01").date()

    # Initialize session state
    if "start_date" not in st.session_state:
        st.session_state.start_date = default_start
    if "end_date" not in st.session_state:
        st.session_state.end_date = max_date
    if "year_range" not in st.session_state:
        st.session_state.year_range = (default_start.year, max_year)

    def set_dates(s_date, e_date):
        st.session_state.start_date = s_date
        st.session_state.end_date = e_date
        st.session_state.year_range = (s_date.year, e_date.year)

    def sync_from_slider():
        sy, ey = st.session_state.year_range
        s_date = max(min_date, pd.Timestamp(f"{sy}-01-01").date())
        e_date = min(max_date, pd.Timestamp(f"{ey}-12-31").date())
        st.session_state.start_date = s_date
        st.session_state.end_date = e_date

    def sync_from_calendar():
        s_date = st.session_state.start_date
        e_date = st.session_state.end_date
        if s_date > e_date:
            s_date = e_date
            st.session_state.start_date = s_date
        st.session_state.year_range = (s_date.year, e_date.year)

    # Top row: only Full Archive & Reset
    b1, b2, _ = st.columns([1.2, 0.8, 3])
    with b1:
        st.button(
            f"Full Archive ({min_year}–{max_year})",
            use_container_width=True,
            on_click=set_dates,
            args=(min_date, max_date),
        )
    with b2:
        st.button(
            "↺ Reset",
            use_container_width=True,
            on_click=set_dates,
            args=(default_start, max_date),
        )

    # Continuous year slider
    st.slider(
        "YEAR RANGE",
        min_value=min_year,
        max_value=max_year,
        key="year_range",
        on_change=sync_from_slider,
    )

    # Exact calendar pickers
    c1, c2, c3 = st.columns([1, 1, 2])
    with c1:
        st.date_input(
            "START DATE",
            min_value=min_date,
            max_value=max_date,
            key="start_date",
            on_change=sync_from_calendar,
        )
    with c2:
        st.date_input(
            "END DATE",
            min_value=min_date,
            max_value=max_date,
            key="end_date",
            on_change=sync_from_calendar,
        )

    filtered = df[
        (df["date"].dt.date >= st.session_state.start_date)
        & (df["date"].dt.date <= st.session_state.end_date)
    ].copy()

    with c3:
        st.write("")
        st.caption(
            f"Showing **{st.session_state.start_date}** to **{st.session_state.end_date}** "
            f"({len(filtered):,} daily observations)."
        )

    # KPI Row (with delta vs full 1950–2026 archive average)
    ref_temp = df["temperature_2m_mean"].mean()
    ref_tmax = df["temperature_2m_max"].mean()
    ref_tmin = df["temperature_2m_min"].mean()
    ref_rh = df["relative_humidity_2m_mean"].mean()

    cur_temp = filtered["temperature_2m_mean"].mean()
    cur_tmax = filtered["temperature_2m_max"].mean()
    cur_tmin = filtered["temperature_2m_min"].mean()
    cur_rh = filtered["relative_humidity_2m_mean"].mean()

    k1, k2, k3, k4 = st.columns(4)
    k1.metric(
        "Mean Temperature",
        f"{cur_temp:.1f} °C",
        f"{cur_temp - ref_temp:+.2f} °C vs {min_year}–{max_year} avg",
        delta_color="inverse",
        help="Average daily mean temperature across your selected date range, compared to the full 1950–2026 archive baseline.",
    )
    k2.metric(
        "Mean Daily Maximum",
        f"{cur_tmax:.1f} °C",
        f"{cur_tmax - ref_tmax:+.2f} °C vs {min_year}–{max_year} avg",
        delta_color="inverse",
        help="Average daytime peak temperature across your selected date range, compared to the full 1950–2026 archive baseline.",
    )
    k3.metric(
        "Mean Daily Minimum",
        f"{cur_tmin:.1f} °C",
        f"{cur_tmin - ref_tmin:+.2f} °C vs {min_year}–{max_year} avg",
        delta_color="inverse",
        help="Average nighttime low temperature across your selected date range, compared to the full 1950–2026 archive baseline.",
    )
    k4.metric(
        "Mean Humidity",
        f"{cur_rh:.1f} %",
        f"{cur_rh - ref_rh:+.1f} % vs {min_year}–{max_year} avg",
        delta_color="off",
        help="Average daily relative humidity across your selected date range. Higher values feel stickier/heavier; lower values are drier.",
    )

    st.write("")

    # Main Charts Row
    c_left, c_right = st.columns([1.45, 1])

    with c_left:
        st.subheader(
    "Temperature trends",
    help="Tracks how daily highs (orange) and lows (blue) change over time. Switch the aggregation dropdown to smooth out daily noise or inspect year-to-year shifts.",
)
        agg = st.selectbox(
            "Chart aggregation",
            ["Monthly mean", "Weekly mean", "Annual mean", "Daily"],
            index=0,
        )

        if agg == "Daily":
            plot_df = filtered[["date", "temperature_2m_max", "temperature_2m_min"]].copy()
            max_label, min_label = "Daily maximum", "Daily minimum"
        elif agg == "Weekly mean":
            plot_df = (
                filtered.set_index("date")[["temperature_2m_max", "temperature_2m_min"]]
                .resample("W")
                .mean()
                .reset_index()
            )
            max_label, min_label = "Weekly mean max", "Weekly mean min"
        elif agg == "Monthly mean":
            plot_df = (
                filtered.set_index("date")[["temperature_2m_max", "temperature_2m_min"]]
                .resample("ME")
                .mean()
                .reset_index()
            )
            max_label, min_label = "Monthly mean max", "Monthly mean min"
        else:
            plot_df = (
                filtered.set_index("date")[["temperature_2m_max", "temperature_2m_min"]]
                .resample("YE")
                .mean()
                .reset_index()
            )
            max_label, min_label = "Annual mean max", "Annual mean min"

        fig_trend = go.Figure()
        fig_trend.add_trace(
            go.Scatter(
                x=plot_df["date"],
                y=plot_df["temperature_2m_max"],
                name=max_label,
                line=dict(color="#F97316", width=2),
                hovertemplate="%{x|%Y-%m-%d}<br>%{y:.1f} °C<extra>" + max_label + "</extra>",
            )
        )
        fig_trend.add_trace(
            go.Scatter(
                x=plot_df["date"],
                y=plot_df["temperature_2m_min"],
                name=min_label,
                line=dict(color="#38BDF8", width=2),
                hovertemplate="%{x|%Y-%m-%d}<br>%{y:.1f} °C<extra>" + min_label + "</extra>",
            )
        )
        fig_trend.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=30, b=20),
            yaxis_title="Temperature (°C)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            height=360,
        )
        st.plotly_chart(fig_trend, use_container_width=True, config=chart_config("fig_trend"))

    with c_right:
        st.subheader(
            "Monthly climate profile",
            help=(
                "Shows Lagos's typical seasonal cycle across your selected date range. "
                "All Januarys are averaged together, all Februarys together, and so on. "
                "Orange = typical daily high; Blue = typical daily low. "
                "The gap between the two bars shows the average day-to-night temperature swing."
            ),
        )
        st.caption("Average max & min temperature by calendar month (°C)")

        monthly_profile = (
            filtered.groupby("month")[["temperature_2m_max", "temperature_2m_min"]]
            .mean()
            .reindex(range(1, 13))
        )
        month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

        fig_month = go.Figure()
        fig_month.add_trace(
            go.Bar(
                x=month_labels,
                y=monthly_profile["temperature_2m_max"],
                name="Maximum",
                marker_color="#F97316",
                hovertemplate="%{x}<br>%{y:.1f} °C<extra>Average Max</extra>",
            )
        )
        fig_month.add_trace(
            go.Bar(
                x=month_labels,
                y=monthly_profile["temperature_2m_min"],
                name="Minimum",
                marker_color="#38BDF8",
                hovertemplate="%{x}<br>%{y:.1f} °C<extra>Average Min</extra>",
            )
        )
        fig_month.update_layout(
            barmode="group",
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=30, b=20),
            yaxis_title="Temperature (°C)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            height=360,
        )
        st.plotly_chart(fig_month, use_container_width=True, config=chart_config("fig_month"))

    # Secondary Row: Humidity & DTR
    c_bot1, c_bot2 = st.columns(2)
    with c_bot1:
        st.subheader(
    "Humidity through time",
    help="Monthly average relative humidity (%). Higher values mean heavier, stickier air (typical of the rainy season); lower values indicate drier Harmattan or dry-season air.",
)
        hum_df = (
            filtered.set_index("date")[["relative_humidity_2m_mean"]]
            .resample("ME")
            .mean()
            .reset_index()
        )
        fig_hum = go.Figure(
            go.Scatter(
                x=hum_df["date"],
                y=hum_df["relative_humidity_2m_mean"],
                name="Mean RH (%)",
                line=dict(color="#14B8A6", width=2),
                hovertemplate="%{x|%Y-%m-%d}<br>%{y:.1f} %<extra>Mean RH</extra>",
            )
        )
        fig_hum.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=20, b=20),
            yaxis_title="Relative Humidity (%)",
            height=280,
        )
        st.plotly_chart(fig_hum, use_container_width=True, config=chart_config("fig_hum"))

    with c_bot2:
        st.subheader(
    "Daily temperature range (DTR)",
    help="The monthly average difference between the daytime high and nighttime low (Max − Min). Wider swings happen in drier, clearer months; narrower swings happen when clouds and humidity trap heat at night.",
)
        dtr_df = filtered.set_index("date")[["dtr_c"]].resample("ME").mean().reset_index()
        fig_dtr = go.Figure(
            go.Scatter(
                x=dtr_df["date"],
                y=dtr_df["dtr_c"],
                name="Mean DTR (°C)",
                line=dict(color="#F59E0B", width=2),
                hovertemplate="%{x|%Y-%m-%d}<br>%{y:.1f} °C<extra>Mean DTR</extra>",
            )
        )
        fig_dtr.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=20, b=20),
            yaxis_title="Max - Min (°C)",
            height=280,
        )
        st.plotly_chart(fig_dtr, use_container_width=True, config=chart_config("fig_dtr"))

elif page == "Explore":
    st.title("Climate Explorer")
    st.caption(
    "Investigate historical patterns, heat stress, seasonality, and variable relationships "
    "in Lagos since 1950."
)

    explore_tab = st.radio(
        "Section",
        [
            "Trends & Anomalies",
            "Heat Stress & Comfort",
            "Seasonal Patterns",
            "Distributions & Relationships",
        ],
        horizontal=True,
        label_visibility="collapsed",
        key="explore_active_tab",
    )
    st.divider()
    # (Friendly label, unit, aggregation method)
    VAR_META = {
        "temperature_2m_max": ("Daily Max Temperature", "°C", "mean"),
        "temperature_2m_min": ("Daily Min Temperature", "°C", "mean"),
        "temperature_2m_mean": ("Daily Mean Temperature", "°C", "mean"),
        "relative_humidity_2m_max": ("Max Relative Humidity", "%", "mean"),
        "relative_humidity_2m_min": ("Min Relative Humidity", "%", "mean"),
        "relative_humidity_2m_mean": ("Mean Relative Humidity", "%", "mean"),
        "apparent_temperature_max": ("Apparent Temp Max", "°C", "mean"),
        "apparent_temperature_min": ("Apparent Temp Min", "°C", "mean"),
        "apparent_temperature_mean": ("Apparent Temp Mean", "°C", "mean"),
        "dew_point_2m_mean": ("Mean Dew Point", "°C", "mean"),
        "precipitation_sum": ("Precipitation", "mm", "sum"),
        "precipitation_hours": ("Precipitation Hours", "hrs", "sum"),
        "wind_speed_10m_max": ("Max Wind Speed", "km/h", "mean"),
        "shortwave_radiation_sum": ("Solar Radiation", "MJ/m²", "mean"),
        "dtr_c": ("Daily Temperature Range (DTR)", "°C", "mean"),
    }
    if "heat_index_c" in df.columns:
            VAR_META["heat_index_c"] = ("Rothfusz Heat Index (Tmax + RHmin)", "°C", "mean")
    if explore_tab == "Trends & Anomalies":
        st.subheader(
            "Custom Variable Time Series",
            help="Plot 1 or 2 variables since 1950. If two variables have different units, the second automatically uses a right-hand Y-axis.",
        )

        var_keys = list(VAR_META.keys())

        # Row 1: Primary & Optional Secondary variable
        c1, c2 = st.columns(2)
        with c1:
            var1 = st.selectbox(
                "Primary variable (left axis)",
                options=var_keys,
                format_func=lambda k: f"{VAR_META[k][0]} ({VAR_META[k][1]})",
                index=0,
                key="explore_ts_var1",
            )
        with c2:
            var2_options = ["None"] + [k for k in var_keys if k != var1]
            var2 = st.selectbox(
                "Secondary variable (optional)",
                options=var2_options,
                format_func=lambda k: "None" if k == "None" else f"{VAR_META[k][0]} ({VAR_META[k][1]})",
                index=0,
                key="explore_ts_var2",
            )

        # Row 2: Aggregation, Chart type, Year range
        c3, c4, c5 = st.columns([1.2, 1, 1.8])
        with c3:
            sel_agg = st.selectbox(
                "Aggregation",
                ["Daily", "Weekly", "Monthly", "Annual"],
                index=2,
                key="explore_ts_agg",
            )
        with c4:
            sel_type = st.radio(
                "Chart type",
                ["Line", "Bar"],
                horizontal=True,
                key="explore_ts_type",
            )
        with c5:
            ts_years = st.slider(
                "Year range",
                min_value=int(df["year"].min()),
                max_value=int(df["year"].max()),
                value=(2000, int(df["year"].max())),
                key="explore_ts_years",
            )

        # Prepare filtered data
        cols_to_pull = ["date", var1] + ([var2] if var2 != "None" else [])
        ts_df = df[(df["year"] >= ts_years[0]) & (df["year"] <= ts_years[1])][cols_to_pull].copy()

        freq_map = {"Weekly": "W", "Monthly": "ME", "Annual": "YE"}
        if sel_agg in freq_map:
            agg_dict = {var1: VAR_META[var1][2]}
            if var2 != "None":
                agg_dict[var2] = VAR_META[var2][2]
            ts_df = ts_df.set_index("date").resample(freq_map[sel_agg]).agg(agg_dict).reset_index()

        # Check whether we need a right-hand Y-axis
        label1, unit1, _ = VAR_META[var1]
        use_secondary_y = var2 != "None" and VAR_META[var2][1] != unit1

        fig_custom = make_subplots(specs=[[{"secondary_y": use_secondary_y}]])

        # Primary trace (orange)
        tpl1 = f"%{{x|%Y-%m-%d}}<br>%{{y:.1f}} {unit1}<extra>{sel_agg} {label1}</extra>"
        if sel_type == "Line":
            fig_custom.add_trace(
                go.Scatter(
                    x=ts_df["date"],
                    y=ts_df[var1],
                    name=f"{label1} ({unit1})",
                    line=dict(color="#F97316", width=2),
                    hovertemplate=tpl1,
                ),
                secondary_y=False,
            )
        else:
            fig_custom.add_trace(
                go.Bar(
                    x=ts_df["date"],
                    y=ts_df[var1],
                    name=f"{label1} ({unit1})",
                    marker_color="#F97316",
                    hovertemplate=tpl1,
                ),
                secondary_y=False,
            )

        # Optional secondary trace (blue) — always drawn as a Line when primary is a Bar to avoid overlap
        if var2 != "None":
            label2, unit2, _ = VAR_META[var2]
            tpl2 = f"%{{x|%Y-%m-%d}}<br>%{{y:.1f}} {unit2}<extra>{sel_agg} {label2}</extra>"
            fig_custom.add_trace(
                go.Scatter(
                    x=ts_df["date"],
                    y=ts_df[var2],
                    name=f"{label2} ({unit2})",
                    line=dict(color="#38BDF8", width=2),
                    hovertemplate=tpl2,
                ),
                secondary_y=use_secondary_y,
            )

        fig_custom.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=30, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            hovermode="x unified",
            height=420,
        )
        fig_custom.update_yaxes(
            title_text=f"{label1} ({unit1})" if use_secondary_y or var2 == "None" else f"Value ({unit1})",
            secondary_y=False,
        )
        if use_secondary_y:
            fig_custom.update_yaxes(
                title_text=f"{VAR_META[var2][0]} ({VAR_META[var2][1]})",
                secondary_y=True,
                showgrid=False,
            )

        st.plotly_chart(fig_custom, use_container_width=True, config=chart_config("fig_custom"))

        st.divider()
        st.subheader(
            "30-Day Rolling Mean & Linear Trends",
            help="Smooths daily noise with a 30-day rolling average and fits a linear trend line to measure long-term change in temperature and humidity.",
        )

        panels = {
            "Daily Max Temperature (Tmax)": ("temperature_2m_max", "°C", "#F97316"),
            "Daily Min Temperature (Tmin)": ("temperature_2m_min", "°C", "#FB923C"),
            "Max Relative Humidity (RHmax)": ("relative_humidity_2m_max", "%", "#38BDF8"),
            "Min Relative Humidity (RHmin)": ("relative_humidity_2m_min", "%", "#0EA5E9"),
        }

        rc1, rc2 = st.columns([1.2, 2.0])
        with rc1:
            selected_panel = st.selectbox(
                "Variable",
                list(panels.keys()),
                index=0,
                key="explore_roll_var",
            )
        with rc2:
            roll_years = st.slider(
                "Year range",
                min_value=int(df["year"].min()),
                max_value=int(df["year"].max()),
                value=(2000, int(df["year"].max())),
                key="explore_roll_years",
            )

        roll_df = (
            df[(df["year"] >= roll_years[0]) & (df["year"] <= roll_years[1])]
            .sort_values("date")
            .copy()
        )

        col, unit, color = panels[selected_panel]
        x_days = (roll_df["date"] - roll_df["date"].iloc[0]).dt.days.to_numpy(dtype=float)
        span_years = max(x_days[-1] / 365.25, 0.01)

        y_roll = roll_df[col].rolling(window=30, min_periods=1).mean()
        mask = y_roll.notna()
        slope, intercept = np.polyfit(x_days[mask], y_roll[mask], 1)
        y_trend = slope * x_days + intercept

        total_change = y_trend[-1] - y_trend[0]
        per_decade = (total_change / span_years) * 10.0
        sign = "+" if total_change >= 0 else ""

        fig_roll = go.Figure()
        fig_roll.add_trace(
            go.Scatter(
                x=roll_df["date"],
                y=y_roll,
                name="30-day rolling mean",
                line=dict(color=color, width=2),
                hovertemplate=f"%{{x|%Y-%m-%d}}<br>%{{y:.1f}} {unit}<extra>30-day mean</extra>",
            )
        )
        fig_roll.add_trace(
            go.Scatter(
                x=roll_df["date"],
                y=y_trend,
                name="Linear trend",
                line=dict(color="#F8FAFC", width=2, dash="dash"),
                hovertemplate=f"%{{x|%Y-%m-%d}}<br>%{{y:.2f}} {unit}<br>Total: {sign}{total_change:.2f} {unit} ({sign}{per_decade:.2f}/decade)<extra>Linear trend</extra>",
            )
        )

        fig_roll.update_layout(
         template="plotly_dark",
         paper_bgcolor="#111C2E",
         plot_bgcolor="#111C2E",
         yaxis_title=unit,
         margin=dict(l=20, r=20, t=30, b=20),
         legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
         height=420,
     )
        st.plotly_chart(fig_roll, use_container_width=True, config=chart_config("fig_roll"))
        st.divider()
        st.subheader(
            "Cumulative Anomaly",
            help="Running total of daily departures from the selected baseline's calendar-day average (day-of-year). Rising lines indicate persistent warmer/wetter/more humid conditions than normal; falling lines indicate the opposite.",
        )


        BASELINES = {
            "1991–2020 (WMO Standard)": (1991, 2020),
            "1961–1990 (Historical Normal)": (1961, 1990),
            "1950–2000 (Late 20th Century)": (1950, 2000),
            "Full Archive (1950–latest)": (int(df["year"].min()), int(df["year"].max())),
        }

        c_cum1, c_cum2, c_cum3 = st.columns([1.6, 1.4, 1.6])
        with c_cum1:
            cum_var = st.selectbox(
                "Variable",
                options=list(VAR_META.keys()),
                format_func=lambda k: f"{VAR_META[k][0]} ({VAR_META[k][1]})",
                index=0,
                key="explore_cum_var",
            )
        with c_cum2:
            cum_base_label = st.selectbox(
                "Baseline period",
                options=list(BASELINES.keys()),
                index=0,
                key="explore_cum_base",
            )
        with c_cum3:
            cum_years = st.slider(
                "Display range",
                min_value=int(df["year"].min()),
                max_value=int(df["year"].max()),
                value=(2000, int(df["year"].max())),
                key="explore_cum_years",
            )

        b_start, b_end = BASELINES[cum_base_label]
        cum_label, cum_unit, _ = VAR_META[cum_var]
        cum_unit_days = "pp-days" if cum_unit == "%" else f"{cum_unit}-days"

        # Compute day-of-year climatology from the baseline period
        base_df = df[(df["year"] >= b_start) & (df["year"] <= b_end)].copy()
        base_df["doy"] = base_df["date"].dt.dayofyear
        doy_mean = base_df.groupby("doy")[cum_var].mean()

        # Calculate daily anomaly and cumulative sum over the selected display range
        cum_df = (
            df[(df["year"] >= cum_years[0]) & (df["year"] <= cum_years[1])]
            .sort_values("date")
            .copy()
        )
        cum_df["doy"] = cum_df["date"].dt.dayofyear
        cum_df["anomaly"] = cum_df[cum_var] - cum_df["doy"].map(doy_mean)
        cum_df["cum_anomaly"] = cum_df["anomaly"].cumsum()

        final_val = cum_df["cum_anomaly"].iloc[-1] if not cum_df.empty else 0.0
        line_color = "#F97316" if final_val >= 0 else "#38BDF8"

        fig_cum = go.Figure()
        fig_cum.add_hline(y=0, line_dash="dash", line_color="#64748B", line_width=1)
        fig_cum.add_trace(
            go.Scatter(
                x=cum_df["date"],
                y=cum_df["cum_anomaly"],
                name=f"Cumulative Anomaly ({cum_unit_days})",
                line=dict(color=line_color, width=2.2),
                fill="tozeroy",
                fillcolor="rgba(249, 115, 22, 0.12)" if final_val >= 0 else "rgba(56, 189, 248, 0.12)",
                hovertemplate=(
                    f"%{{x|%Y-%m-%d}}<br>"
                    f"Cumulative: %{{y:+,.1f}} {cum_unit_days}"
                    f"<extra>{cum_label} vs. {b_start}–{b_end}</extra>"
                ),
            )
        )

        fig_cum.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=30, b=20),
            yaxis_title=f"Cumulative Departure ({cum_unit_days})",
            showlegend=False,
            height=400,
        )
        st.plotly_chart(fig_cum, use_container_width=True, config=chart_config("fig_cum"))

        st.divider()
        st.subheader(
            "Annual Anomaly Bars",
            help="Year-by-year departure from the selected baseline average. Orange bars are above normal; blue bars are below normal.",
        )

        
        c_an1, c_an2, c_an3 = st.columns([1.6, 1.4, 1.6])
        with c_an1:
            anom_var = st.selectbox(
                "Variable",
                options=list(VAR_META.keys()),
                format_func=lambda k: f"{VAR_META[k][0]} ({VAR_META[k][1]})",
                index=2,  # temperature_2m_mean
                key="explore_anom_var",
            )
        with c_an2:
            anom_base_label = st.selectbox(
                "Baseline period",
                options=list(BASELINES.keys()),
                index=0,  # 1991–2020
                key="explore_anom_base",
            )
        with c_an3:
            anom_years = st.slider(
                "Year range",
                min_value=int(df["year"].min()),
                max_value=int(df["year"].max()),
                value=(2000, int(df["year"].max())),
                key="explore_anom_years",
            )

        ab_start, ab_end = BASELINES[anom_base_label]
        anom_label, anom_unit, anom_agg = VAR_META[anom_var]

        # Aggregate each year first (mean for temp/humidity, sum for precipitation)
        annual_all = df.groupby("year")[anom_var].agg(anom_agg).reset_index()

        # Baseline average across the chosen baseline years
        base_avg = annual_all[
            (annual_all["year"] >= ab_start) & (annual_all["year"] <= ab_end)
        ][anom_var].mean()

        anom_df = annual_all[
            (annual_all["year"] >= anom_years[0]) & (annual_all["year"] <= anom_years[1])
        ].copy()
        anom_df["anomaly"] = anom_df[anom_var] - base_avg
        anom_df["color"] = np.where(anom_df["anomaly"] >= 0, "#F97316", "#38BDF8")

        fig_anom = go.Figure()
        fig_anom.add_hline(y=0, line_color="#94A3B8", line_width=1)
        fig_anom.add_trace(
            go.Bar(
                x=anom_df["year"],
                y=anom_df["anomaly"],
                marker_color=anom_df["color"],
                hovertemplate=(
                    "Year %{x}<br>"
                    f"Departure: %{{y:+.2f}} {anom_unit}<br>"
                    f"Value: %{{customdata:.1f}} {anom_unit}"
                    f"<extra>{anom_label} vs. {ab_start}–{ab_end}</extra>"
                ),
                customdata=anom_df[anom_var],
            )
        )

        fig_anom.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=30, b=20),
            yaxis_title=f"Departure from {ab_start}–{ab_end} ({anom_unit})",
            xaxis_title="Year",
            showlegend=False,
            height=400,
        )
        st.plotly_chart(fig_anom, use_container_width=True, config=chart_config("fig_anom"))
        

    elif explore_tab == "Heat Stress & Comfort":
        st.subheader(
            "Rothfusz Heat Index vs. Actual Temperature (Tmax)",
            help="Compares daily peak air temperature (Tmax) with the NOAA Rothfusz Heat Index calculated from Tmax and minimum relative humidity (RHmin). The shaded gap shows how much hotter humidity makes the air feel.",
        )

        # Compute Rothfusz Heat Index (°C) if not already in df
        if "heat_index_c" not in df.columns:
            t_f = df["temperature_2m_max"] * 9.0 / 5.0 + 32.0
            rh = df["relative_humidity_2m_min"].clip(0, 100)

            hi_simple = 0.5 * (t_f + 61.0 + ((t_f - 68.0) * 1.2) + (rh * 0.094))
            hi_reg = (
                -42.379
                + 2.04901523 * t_f
                + 10.14333127 * rh
                - 0.22475541 * t_f * rh
                - 0.00683783 * t_f**2
                - 0.05481717 * rh**2
                + 0.00122874 * t_f**2 * rh
                + 0.00085282 * t_f * rh**2
                - 0.00000199 * t_f**2 * rh**2
            )

            # Apply NOAA low/high humidity adjustments
            low_adj = ((13.0 - rh) / 4.0) * np.sqrt((17.0 - (t_f - 95.0).abs()).clip(0) / 17.0)
            hi_reg = np.where((rh < 13.0) & (t_f >= 80.0) & (t_f <= 112.0), hi_reg - low_adj, hi_reg)

            high_adj = ((rh - 85.0) / 10.0) * ((87.0 - t_f) / 5.0)
            hi_reg = np.where((rh > 85.0) & (t_f >= 80.0) & (t_f <= 87.0), hi_reg + high_adj, hi_reg)

            # Use regression when simple average >= 80°F, else use simple average
            hi_f = np.where((hi_simple + t_f) / 2.0 >= 80.0, hi_reg, hi_simple)
            df["heat_index_c"] = (hi_f - 32.0) * 5.0 / 9.0

        c_hi1, c_hi2 = st.columns([1.2, 2.2])
        with c_hi1:
            hi_agg = st.selectbox(
                "Aggregation",
                ["Daily", "Weekly", "Monthly", "Annual"],
                index=2,
                key="explore_hi_agg",
            )
        with c_hi2:
            hi_years = st.slider(
                "Year range",
                min_value=int(df["year"].min()),
                max_value=int(df["year"].max()),
                value=(2000, int(df["year"].max())),
                key="explore_hi_years",
            )

        hi_df = df[(df["year"] >= hi_years[0]) & (df["year"] <= hi_years[1])][
            ["date", "temperature_2m_max", "heat_index_c"]
        ].copy()

        hi_freq_map = {"Weekly": "W", "Monthly": "ME", "Annual": "YE"}
        if hi_agg in hi_freq_map:
            hi_df = hi_df.set_index("date").resample(hi_freq_map[hi_agg]).mean().reset_index()

        hi_df["penalty"] = hi_df["heat_index_c"] - hi_df["temperature_2m_max"]

        fig_hi = go.Figure()

        # Subtle NOAA threshold reference lines
        fig_hi.add_hline(y=26.7, line_dash="dot", line_color="#64748B", line_width=1, annotation_text="Caution (26.7°C)", annotation_position="top left", annotation_font_color="#94A3B8")
        fig_hi.add_hline(y=32.2, line_dash="dot", line_color="#F59E0B", line_width=1, annotation_text="Extreme Caution (32.2°C)", annotation_position="top left", annotation_font_color="#F59E0B")
        fig_hi.add_hline(y=39.4, line_dash="dot", line_color="#EF4444", line_width=1, annotation_text="Danger (39.4°C)", annotation_position="top left", annotation_font_color="#EF4444")

        # Tmax (blue)
        fig_hi.add_trace(
            go.Scatter(
                x=hi_df["date"],
                y=hi_df["temperature_2m_max"],
                name="Air Temp (Tmax)",
                line=dict(color="#38BDF8", width=2),
                hovertemplate="%{x|%Y-%m-%d}<br>Tmax: %{y:.1f} °C<extra></extra>",
            )
        )

        # Heat Index (orange) filled down to Tmax to show the humidity penalty
        fig_hi.add_trace(
            go.Scatter(
                x=hi_df["date"],
                y=hi_df["heat_index_c"],
                name="Heat Index (Rothfusz)",
                line=dict(color="#F97316", width=2.2),
                fill="tonexty",
                fillcolor="rgba(249, 115, 22, 0.16)",
                customdata=hi_df["penalty"],
                hovertemplate="%{x|%Y-%m-%d}<br>Heat Index: %{y:.1f} °C<br>Humidity penalty: +%{customdata:.1f} °C<extra></extra>",
            )
        )
        y_max = max(41.5, float(hi_df["heat_index_c"].max()) + 1.5)
        fig_hi.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=30, b=20),
            yaxis_title="Temperature (°C)",
            yaxis_range=[None, y_max],
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            hovermode="x unified",
            height=430,
        )
        st.plotly_chart(fig_hi, use_container_width=True, config=chart_config("fig_hi"))

        st.divider()
        st.subheader(
            "Days per Year Above NOAA Heat Index Thresholds",
            help="Counts how many days each year the daily peak Rothfusz Heat Index reached Caution (≥ 26.7°C), Extreme Caution (≥ 32.2°C), or Danger (≥ 39.4°C)."
        )

        # Independent controls for Chart #6
        hi6_col1, hi6_col2 = st.columns([1, 2])
        with hi6_col1:
            hi6_mode = st.selectbox(
                "View Mode",
                ["Cumulative (days ≥ threshold)", "Exclusive Bands (stacked)"],
                key="hi6_mode",
            )
        with hi6_col2:
            hi6_years = st.slider(
                "Year Range",
                min_value=int(df["date"].dt.year.min()),
                max_value=int(df["date"].dt.year.max()),
                value=(2000, int(df["date"].dt.year.max())),
                key="hi6_years",
            )

        # Filter to selected years
        hi6_src = df[
            (df["date"].dt.year >= hi6_years[0]) & (df["date"].dt.year <= hi6_years[1])
        ].copy()
        hi6_src["year"] = hi6_src["date"].dt.year

        # Count days per year using NOAA/NWS thresholds
        hi6_yearly = (
            hi6_src.groupby("year")["heat_index_c"]
            .agg(
                caution_plus=lambda s: (s >= 26.7).sum(),
                extreme_plus=lambda s: (s >= 32.2).sum(),
                danger_plus=lambda s: (s >= 39.4).sum(),
                band_normal=lambda s: (s < 26.7).sum(),
                band_caution=lambda s: ((s >= 26.7) & (s < 32.2)).sum(),
                band_extreme=lambda s: ((s >= 32.2) & (s < 39.4)).sum(),
                band_danger=lambda s: (s >= 39.4).sum(),
            )
            .reset_index()
        )

        fig_hi_days = go.Figure()

        if hi6_mode == "Cumulative (days ≥ threshold)":
            fig_hi_days.add_trace(
                go.Scatter(
                    x=hi6_yearly["year"],
                    y=hi6_yearly["caution_plus"],
                    name="Caution+ (≥ 26.7°C)",
                    mode="lines+markers",
                    line=dict(color="#38BDF8", width=2),
                    marker=dict(size=5),
                    hovertemplate="%{x}: <b>%{y}</b> days ≥ 26.7°C<extra></extra>",
                )
            )
            fig_hi_days.add_trace(
                go.Scatter(
                    x=hi6_yearly["year"],
                    y=hi6_yearly["extreme_plus"],
                    name="Extreme Caution+ (≥ 32.2°C)",
                    mode="lines+markers",
                    line=dict(color="#F97316", width=2.2),
                    marker=dict(size=5),
                    hovertemplate="%{x}: <b>%{y}</b> days ≥ 32.2°C<extra></extra>",
                )
            )
            fig_hi_days.add_trace(
                go.Bar(
                    x=hi6_yearly["year"],
                    y=hi6_yearly["danger_plus"],
                    name="Danger (≥ 39.4°C)",
                    marker_color="#EF4444",
                    opacity=0.85,
                    hovertemplate="%{x}: <b>%{y}</b> days ≥ 39.4°C<extra></extra>",
                )
            )
            hi6_barmode = "overlay"
        else:
            fig_hi_days.add_trace(
                go.Bar(
                    x=hi6_yearly["year"],
                    y=hi6_yearly["band_normal"],
                    name="Below Caution (< 26.7°C)",
                    marker_color="#38BDF8",
                    hovertemplate="%{x}: <b>%{y}</b> days (< 26.7°C)<extra></extra>",
                )
            )
            fig_hi_days.add_trace(
                go.Bar(
                    x=hi6_yearly["year"],
                    y=hi6_yearly["band_caution"],
                    name="Caution (26.7–32.2°C)",
                    marker_color="#FBBF24",
                    hovertemplate="%{x}: <b>%{y}</b> days (26.7–32.2°C)<extra></extra>",
                )
            )
            fig_hi_days.add_trace(
                go.Bar(
                    x=hi6_yearly["year"],
                    y=hi6_yearly["band_extreme"],
                    name="Extreme Caution (32.2–39.4°C)",
                    marker_color="#F97316",
                    hovertemplate="%{x}: <b>%{y}</b> days (32.2–39.4°C)<extra></extra>",
                )
            )
            fig_hi_days.add_trace(
                go.Bar(
                    x=hi6_yearly["year"],
                    y=hi6_yearly["band_danger"],
                    name="Danger (≥ 39.4°C)",
                    marker_color="#EF4444",
                    hovertemplate="%{x}: <b>%{y}</b> days (≥ 39.4°C)<extra></extra>",
                )
            )
            hi6_barmode = "stack"

        fig_hi_days.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=30, b=20),
            yaxis_title="Days per Year",
            barmode=hi6_barmode,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            hovermode="x unified",
            height=430,
        )
        st.plotly_chart(fig_hi_days, use_container_width=True, config=chart_config("fig_hi_days"))

        st.divider()
        st.subheader(
            "Seasonal Heat Intensity",
            help="Each square shows the selected monthly heat stress metric. Cooler months appear blue; hotter months appear orange to red."
        )

        hi7_col1, hi7_col2 = st.columns([1, 2])
        with hi7_col1:
            hi7_metric = st.selectbox(
                "Heatmap Metric",
                [
                    "Mean Heat Index (°C)",
                    "Mean Humidity Penalty (°C)",
                    "Max Daily Heat Index (°C)",
                    "Days ≥ 32.2°C (Extreme Caution+)",
                ],
                key="hi7_metric",
            )
        with hi7_col2:
            hi7_years = st.slider(
                "Year Range",
                min_value=int(df["date"].dt.year.min()),
                max_value=int(df["date"].dt.year.max()),
                value=(2000, int(df["date"].dt.year.max())),
                key="hi7_years",
            )

        hi7_src = df[
            (df["date"].dt.year >= hi7_years[0]) & (df["date"].dt.year <= hi7_years[1])
        ].copy()
        hi7_src["year"] = hi7_src["date"].dt.year
        hi7_src["month"] = hi7_src["date"].dt.month
        hi7_src["penalty"] = hi7_src["heat_index_c"] - hi7_src["temperature_2m_max"]

        if hi7_metric == "Mean Heat Index (°C)":
            hi7_agg = hi7_src.groupby(["year", "month"])["heat_index_c"].mean().unstack("month")
            hi7_unit = "°C"
            hi7_fmt = ".1f"
        elif hi7_metric == "Mean Humidity Penalty (°C)":
            hi7_agg = hi7_src.groupby(["year", "month"])["penalty"].mean().unstack("month")
            hi7_unit = "°C"
            hi7_fmt = ".1f"
        elif hi7_metric == "Max Daily Heat Index (°C)":
            hi7_agg = hi7_src.groupby(["year", "month"])["heat_index_c"].max().unstack("month")
            hi7_unit = "°C"
            hi7_fmt = ".1f"
        else:
            hi7_agg = (
                hi7_src.groupby(["year", "month"])["heat_index_c"]
                .apply(lambda s: (s >= 32.2).sum())
                .unstack("month")
            )
            hi7_unit = " days"
            hi7_fmt = ".0f"

        month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        hi7_agg = hi7_agg.reindex(columns=range(1, 13))

        fig_hi_heat = go.Figure(
            data=go.Heatmap(
                z=hi7_agg.values,
                x=month_labels,
                y=hi7_agg.index.astype(str),
                colorscale=[
                    [0.0, "#1E3A8A"],
                    [0.35, "#38BDF8"],
                    [0.65, "#FBBF24"],
                    [0.85, "#F97316"],
                    [1.0, "#EF4444"],
                ],
                colorbar=dict(title=hi7_unit.strip()),
                hovertemplate=(
                    "Year: %{y}<br>Month: %{x}<br>"
                    f"{hi7_metric}: <b>%{{z:{hi7_fmt}}}{hi7_unit}</b><extra></extra>"
                ),
            )
        )

        fig_hi_heat.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=30, b=20),
            xaxis_title="Month",
            yaxis_title="Year",
            yaxis=dict(autorange="reversed"),
            height=480,
        )
        st.plotly_chart(fig_hi_heat, use_container_width=True, config=chart_config("fig_hi_heat"))

        st.divider()
        st.subheader(
            "What Drives Each Month's Heat",
            help="Breaks the average monthly Rothfusz Heat Index into actual air temperature (Tmax) plus the extra feels-like heat added by humidity (Humidity Penalty)."
        )

        hi8_col1, hi8_col2 = st.columns([1, 2])
        with hi8_col1:
            hi8_view = st.selectbox(
                "View",
                ["Tmax + Humidity Penalty", "Humidity Penalty Only"],
                key="hi8_view",
            )
        with hi8_col2:
            hi8_years = st.slider(
                "Year Range",
                min_value=int(df["date"].dt.year.min()),
                max_value=int(df["date"].dt.year.max()),
                value=(2000, int(df["date"].dt.year.max())),
                key="hi8_years",
            )

        hi8_src = df[
            (df["date"].dt.year >= hi8_years[0]) & (df["date"].dt.year <= hi8_years[1])
        ].copy()
        hi8_src["month"] = hi8_src["date"].dt.month
        hi8_src["penalty"] = hi8_src["heat_index_c"] - hi8_src["temperature_2m_max"]

        hi8_monthly = (
            hi8_src.groupby("month")[["temperature_2m_max", "heat_index_c", "penalty"]]
            .mean()
            .reindex(range(1, 13))
        )
        month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

        fig_hi_driver = go.Figure()

        if hi8_view == "Tmax + Humidity Penalty":
            fig_hi_driver.add_trace(
                go.Bar(
                    x=month_labels,
                    y=hi8_monthly["temperature_2m_max"],
                    name="Air Temp (Tmax)",
                    marker_color="#38BDF8",
                    hovertemplate="%{x}<br>Avg Tmax: <b>%{y:.1f} °C</b><extra></extra>",
                )
            )
            fig_hi_driver.add_trace(
                go.Bar(
                    x=month_labels,
                    y=hi8_monthly["penalty"],
                    name="Humidity Penalty",
                    marker_color="#F97316",
                    customdata=hi8_monthly["heat_index_c"],
                    hovertemplate=(
                        "%{x}<br>Humidity Penalty: <b>+%{y:.1f} °C</b>"
                        "<br>Total Heat Index: <b>%{customdata:.1f} °C</b><extra></extra>"
                    ),
                )
            )
            hi8_yaxis = "Temperature (°C)"
            hi8_barmode = "stack"
        else:
            fig_hi_driver.add_trace(
                go.Bar(
                    x=month_labels,
                    y=hi8_monthly["penalty"],
                    name="Humidity Penalty",
                    marker_color="#F97316",
                    hovertemplate="%{x}<br>Avg Humidity Penalty: <b>+%{y:.1f} °C</b><extra></extra>",
                )
            )
            hi8_yaxis = "Extra Heat from Humidity (°C)"
            hi8_barmode = "group"

        fig_hi_driver.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=30, b=20),
            xaxis_title="Month",
            yaxis_title=hi8_yaxis,
            barmode=hi8_barmode,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            hovermode="x unified",
            height=430,
        )
        st.plotly_chart(fig_hi_driver, use_container_width=True, config=chart_config("fig_hi_driver"))

        st.divider()
        st.subheader(
            "Extreme Heat Over Time",
            help="Tracks each year's hottest single day (Peak Heat Index) and average daily peak (Mean Heat Index), with an optional linear trend line."
        )

        hi9_col1, hi9_col2 = st.columns([1, 2])
        with hi9_col1:
            hi9_metric = st.selectbox(
                "Metric",
                ["Annual Peak Heat Index (°C)", "Annual Mean Heat Index (°C)", "Annual Mean Humidity Penalty (°C)"],
                key="hi9_metric",
            )
            hi9_trend = st.checkbox("Show trend line", value=True, key="hi9_trend")
        with hi9_col2:
            hi9_years = st.slider(
                "Year Range",
                min_value=int(df["date"].dt.year.min()),
                max_value=int(df["date"].dt.year.max()),
                value=(2000, int(df["date"].dt.year.max())),
                key="hi9_years",
            )

        hi9_src = df[
            (df["date"].dt.year >= hi9_years[0]) & (df["date"].dt.year <= hi9_years[1])
        ].copy()
        hi9_src["year"] = hi9_src["date"].dt.year
        hi9_src["penalty"] = hi9_src["heat_index_c"] - hi9_src["temperature_2m_max"]

        if hi9_metric == "Annual Peak Heat Index (°C)":
            hi9_yearly = hi9_src.groupby("year")["heat_index_c"].max().reset_index(name="val")
            hi9_color = "#F97316"
            hi9_label = "Peak Heat Index"
        elif hi9_metric == "Annual Mean Heat Index (°C)":
            hi9_yearly = hi9_src.groupby("year")["heat_index_c"].mean().reset_index(name="val")
            hi9_color = "#38BDF8"
            hi9_label = "Mean Heat Index"
        else:
            hi9_yearly = hi9_src.groupby("year")["penalty"].mean().reset_index(name="val")
            hi9_color = "#FBBF24"
            hi9_label = "Mean Humidity Penalty"

        fig_hi_trend = go.Figure()
        fig_hi_trend.add_trace(
            go.Scatter(
                x=hi9_yearly["year"],
                y=hi9_yearly["val"],
                name=hi9_label,
                mode="lines+markers",
                line=dict(color=hi9_color, width=2.2),
                marker=dict(size=5),
                hovertemplate="%{x}: <b>%{y:.1f} °C</b><extra></extra>",
            )
        )

        if hi9_trend and len(hi9_yearly) >= 2:
            slope, intercept = np.polyfit(hi9_yearly["year"], hi9_yearly["val"], 1)
            trend_vals = slope * hi9_yearly["year"] + intercept
            decade_rate = slope * 10
            fig_hi_trend.add_trace(
                go.Scatter(
                    x=hi9_yearly["year"],
                    y=trend_vals,
                    name=f"Trend ({decade_rate:+.2f} °C/decade)",
                    mode="lines",
                    line=dict(color="#E2E8F0", width=1.8, dash="dash"),
                    hovertemplate="%{x} trend: <b>%{y:.1f} °C</b><extra></extra>",
                )
            )

        fig_hi_trend.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=30, b=20),
            xaxis_title="Year",
            yaxis_title="Temperature (°C)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            hovermode="x unified",
            height=430,
        )
        st.plotly_chart(fig_hi_trend, use_container_width=True, config=chart_config("fig_hi_trend"))

        st.divider()
        st.subheader(
            "Daytime vs. Nighttime Cooling Gaps",
            help="Measures sensible (ΔT = Tskin − Tair) and latent (Δe = esat(Tskin) − eair via Tetens formula) cooling potential. Assumes skin temperature of 35°C by day (Tmax/RHmin) and 34°C at night (Tmin/RHmax). Lower gaps mean the body struggles to shed heat.",
        )

        cg_c1, cg_c2, cg_c3 = st.columns([1.2, 1.0, 1.8])
        with cg_c1:
            cg_mode = st.selectbox(
                "Cooling Metric",
                ["Sensible Gap (ΔT, °C)", "Latent Gap (Δe, hPa)"],
                index=0,
                key="cg_mode",
            )
        with cg_c2:
            cg_agg = st.radio(
                "Resolution",
                ["Daily", "Weekly", "Monthly"],
                index=2,
                horizontal=True,
                key="cg_agg",
            )
        with cg_c3:
            cg_years = st.slider(
                "Year Range",
                min_value=int(df["year"].min()),
                max_value=int(df["year"].max()),
                value=(2000, int(df["year"].max())),
                key="cg_years",
            )

        def _tetens_es(t_c):
            return 6.1078 * np.exp((17.27 * t_c) / (t_c + 237.3))

        cg_src = df[
            (df["year"] >= cg_years[0]) & (df["year"] <= cg_years[1])
        ][["date", "temperature_2m_max", "temperature_2m_min", "relative_humidity_2m_min", "relative_humidity_2m_max"]].copy()

        # Sensible cooling potential (skin assumed 35°C day, 34°C night)
        cg_src["day_dT"] = 35.0 - cg_src["temperature_2m_max"]
        cg_src["night_dT"] = 34.0 - cg_src["temperature_2m_min"]

        # Latent cooling potential (vapor pressure gradient in hPa via Tetens)
        e_air_day = (cg_src["relative_humidity_2m_min"].clip(0, 100) / 100.0) * _tetens_es(cg_src["temperature_2m_max"])
        e_air_night = (cg_src["relative_humidity_2m_max"].clip(0, 100) / 100.0) * _tetens_es(cg_src["temperature_2m_min"])
        cg_src["day_de"] = _tetens_es(35.0) - e_air_day
        cg_src["night_de"] = _tetens_es(34.0) - e_air_night

        if cg_agg == "Weekly":
            cg_plot = cg_src.set_index("date")[["day_dT", "night_dT", "day_de", "night_de"]].resample("W").mean().reset_index()
        elif cg_agg == "Monthly":
            cg_plot = cg_src.set_index("date")[["day_dT", "night_dT", "day_de", "night_de"]].resample("ME").mean().reset_index()
        else:
            cg_plot = cg_src

        if cg_mode == "Sensible Gap (ΔT, °C)":
            y_day, y_night = "day_dT", "night_dT"
            cg_unit = "°C"
            cg_ytitle = "Sensible Cooling Gap ΔT (°C)"
        else:
            y_day, y_night = "day_de", "night_de"
            cg_unit = "hPa"
            cg_ytitle = "Latent Cooling Gap Δe (hPa)"

        fig_cg = go.Figure()
        fig_cg.add_hline(y=0, line_dash="dash", line_color="#EF4444", line_width=1)
        fig_cg.add_trace(
            go.Scatter(
                x=cg_plot["date"],
                y=cg_plot[y_day],
                name="Daytime (Tskin 35°C)",
                line=dict(color="#F97316", width=2),
                hovertemplate=f"%{{x|%Y-%m-%d}}<br>Day: <b>%{{y:.2f}} {cg_unit}</b><extra></extra>",
            )
        )
        fig_cg.add_trace(
            go.Scatter(
                x=cg_plot["date"],
                y=cg_plot[y_night],
                name="Nighttime (Tskin 34°C)",
                line=dict(color="#38BDF8", width=2),
                hovertemplate=f"%{{x|%Y-%m-%d}}<br>Night: <b>%{{y:.2f}} {cg_unit}</b><extra></extra>",
            )
        )

        fig_cg.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=30, b=20),
            yaxis_title=cg_ytitle,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            hovermode="x unified",
            height=430,
        )
        st.plotly_chart(fig_cg, use_container_width=True, config=chart_config("fig_cg"))

        st.divider()
        st.subheader(
            "Apparent Temperature vs. Rothfusz Heat Index",
            help="Compares Open-Meteo's daily Apparent Temperature Max (which includes wind speed and solar radiation) against the NWS Rothfusz Heat Index (temperature + humidity only). The shaded gap highlights how much wind cooling or sun/radiation shifts the feels-like temperature.",
        )

        ap_c1, ap_c2 = st.columns([1.0, 2.0])
        with ap_c1:
            ap_agg = st.radio(
                "Resolution",
                ["Daily", "Weekly", "Monthly"],
                index=2,
                horizontal=True,
                key="ap_agg",
            )
        with ap_c2:
            ap_years = st.slider(
                "Year Range",
                min_value=int(df["year"].min()),
                max_value=int(df["year"].max()),
                value=(2000, int(df["year"].max())),
                key="ap_years",
            )

        ap_src = df[
            (df["year"] >= ap_years[0]) & (df["year"] <= ap_years[1])
        ][["date", "apparent_temperature_max", "heat_index_c"]].copy()

        if ap_agg == "Weekly":
            ap_plot = ap_src.set_index("date").resample("W").mean().reset_index()
        elif ap_agg == "Monthly":
            ap_plot = ap_src.set_index("date").resample("ME").mean().reset_index()
        else:
            ap_plot = ap_src

        ap_plot["diff"] = ap_plot["apparent_temperature_max"] - ap_plot["heat_index_c"]

        fig_ap = go.Figure()
        fig_ap.add_trace(
            go.Scatter(
                x=ap_plot["date"],
                y=ap_plot["heat_index_c"],
                name="Rothfusz Heat Index (Temp + RH)",
                line=dict(color="#F97316", width=2.2),
                hovertemplate="%{x|%Y-%m-%d}<br>Rothfusz HI: <b>%{y:.1f} °C</b><extra></extra>",
            )
        )
        fig_ap.add_trace(
            go.Scatter(
                x=ap_plot["date"],
                y=ap_plot["apparent_temperature_max"],
                name="Apparent Temp Max (incl. Wind/Sun)",
                line=dict(color="#38BDF8", width=2.0),
                fill="tonexty",
                fillcolor="rgba(56, 189, 248, 0.14)",
                customdata=ap_plot["diff"],
                hovertemplate=(
                    "%{x|%Y-%m-%d}<br>"
                    "Apparent Temp Max: <b>%{y:.1f} °C</b><br>"
                    "Diff (AT − HI): <b>%{customdata:+.1f} °C</b><extra></extra>"
                ),
            )
        )

        fig_ap.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=30, b=20),
            yaxis_title="Feels-Like Temperature (°C)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            hovermode="x unified",
            height=430,
        )
        st.plotly_chart(fig_ap, use_container_width=True, config=chart_config("fig_ap"))

        st.divider()
        st.subheader(
            "Cooling Degree Days & Muggy Days",
            help="Tracks annual cumulative cooling demand (Cooling Degree Days = sum of max(0, Tmean − Base Temp)) alongside the number of days per year where mean dew point crosses key humidity comfort thresholds.",
        )

        cm_c1, cm_c2, cm_c3 = st.columns([1.2, 1.2, 1.6])
        with cm_c1:
            cm_mode = st.selectbox(
                "Metric",
                ["Cooling Degree Days (CDD)", "Muggy Days (Dew Point)"],
                index=0,
                key="cm_mode",
            )
        with cm_c2:
            if cm_mode == "Cooling Degree Days (CDD)":
                cdd_base = st.selectbox(
                    "Base Temperature (°C)",
                    options=[18.0, 20.0, 22.0, 24.0],
                    index=0,
                    key="cdd_base",
                )
            else:
                muggy_thresh = st.selectbox(
                    "Dew Point Threshold",
                    options=[
                        "Sticky (≥ 20°C)",
                        "Muggy (≥ 22°C)",
                        "Oppressive (≥ 24°C)",
                    ],
                    index=1,
                    key="muggy_thresh",
                )
        with cm_c3:
            cm_years = st.slider(
                "Year Range",
                min_value=int(df["year"].min()),
                max_value=int(df["year"].max()),
                value=(2000, int(df["year"].max())),
                key="cm_years",
            )

        cm_src = df[
            (df["year"] >= cm_years[0]) & (df["year"] <= cm_years[1])
        ][["year", "temperature_2m_mean", "dew_point_2m_mean"]].copy()

        fig_cm = go.Figure()

        if cm_mode == "Cooling Degree Days (CDD)":
            cm_src["cdd"] = (cm_src["temperature_2m_mean"] - cdd_base).clip(lower=0.0)
            cm_yearly = cm_src.groupby("year")["cdd"].sum().reset_index(name="val")

            fig_cm.add_trace(
                go.Bar(
                    x=cm_yearly["year"],
                    y=cm_yearly["val"],
                    name=f"CDD (Base {cdd_base:.0f}°C)",
                    marker_color="#F97316",
                    hovertemplate="%{x}: <b>%{y:,.0f} °C-days</b><extra></extra>",
                )
            )
            cm_ytitle = f"Annual CDD (Base {cdd_base:.0f}°C, °C-days)"
        else:
            thresh_map = {
                "Sticky (≥ 20°C)": (20.0, "#FBBF24"),
                "Muggy (≥ 22°C)": (22.0, "#F97316"),
                "Oppressive (≥ 24°C)": (24.0, "#EF4444"),
            }
            t_val, t_color = thresh_map[muggy_thresh]
            cm_yearly = (
                cm_src.groupby("year")["dew_point_2m_mean"]
                .apply(lambda s: (s >= t_val).sum())
                .reset_index(name="val")
            )

            fig_cm.add_trace(
                go.Bar(
                    x=cm_yearly["year"],
                    y=cm_yearly["val"],
                    name=f"Dew Point {muggy_thresh}",
                    marker_color=t_color,
                    hovertemplate=f"%{{x}}: <b>%{{y}} days</b> (Td ≥ {t_val:.0f}°C)<extra></extra>",
                )
            )
            cm_ytitle = f"Days per Year (Dew Point ≥ {t_val:.0f}°C)"

        fig_cm.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=30, b=20),
            xaxis_title="Year",
            yaxis_title=cm_ytitle,
            showlegend=False,
            height=430,
        )
        st.plotly_chart(fig_cm, use_container_width=True, config=chart_config("fig_cm"))

    elif explore_tab == "Seasonal Patterns":
        st.subheader(
            "Typical Seasonal Cycle",
            help="Shows the average Jan–Dec profile for your selected variable and year range, with an optional overlay comparing it against a climate normal (1961–1990 or 1991–2020) or a specific decade.",
        )

        s10_col1, s10_col2, s10_col3 = st.columns([1.4, 1.3, 1.6])
        with s10_col1:
            s10_var = st.selectbox(
                "Variable",
                options=list(VAR_META.keys()),
                format_func=lambda k: f"{VAR_META[k][0]} ({VAR_META[k][1]})",
                index=0,
                key="s10_var",
            )
        with s10_col2:
            s10_compare = st.selectbox(
                "Compare against",
                [
                    "None",
                    "1991–2020 Normal",
                    "1961–1990 Normal",
                    "1950s",
                    "1960s",
                    "1970s",
                    "1980s",
                    "1990s",
                    "2000s",
                    "2010s",
                    "2020s",
                ],
                index=1,
                key="s10_compare",
            )
        with s10_col3:
            s10_years = st.slider(
                "Year Range",
                min_value=int(df["year"].min()),
                max_value=int(df["year"].max()),
                value=(2000, int(df["year"].max())),
                key="s10_years",
            )

        s10_label, s10_unit, s10_agg = VAR_META[s10_var]
        month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

        def _monthly_clim(sub_df: pd.DataFrame) -> pd.Series:
            if s10_agg == "sum":
                # Average monthly total across years (so multi-year ranges aren't inflated)
                return sub_df.groupby(["year", "month"])[s10_var].sum().groupby("month").mean().reindex(range(1, 13))
            return sub_df.groupby("month")[s10_var].mean().reindex(range(1, 13))

        s10_src = df[(df["year"] >= s10_years[0]) & (df["year"] <= s10_years[1])]
        s10_main = _monthly_clim(s10_src)

        fig_s10 = go.Figure()

        # Optional comparison curve
        compare_ranges = {
            "1991–2020 Normal": (1991, 2020),
            "1961–1990 Normal": (1961, 1990),
            "1950s": (1950, 1959),
            "1960s": (1960, 1969),
            "1970s": (1970, 1979),
            "1980s": (1980, 1989),
            "1990s": (1990, 1999),
            "2000s": (2000, 2009),
            "2010s": (2010, 2019),
            "2020s": (2020, int(df["year"].max())),
        }
        if s10_compare != "None":
            cs, ce = compare_ranges[s10_compare]
            s10_ref = _monthly_clim(df[(df["year"] >= cs) & (df["year"] <= ce)])
            fig_s10.add_trace(
                go.Scatter(
                    x=month_labels,
                    y=s10_ref,
                    name=s10_compare,
                    mode="lines+markers",
                    line=dict(color="#38BDF8", width=2, dash="dash"),
                    marker=dict(size=5),
                    hovertemplate=f"%{{x}}: <b>%{{y:.1f}} {s10_unit}</b><extra>{s10_compare}</extra>",
                )
            )

        # Primary curve
        s10_range_label = f"{s10_years[0]}–{s10_years[1]}"
        fig_s10.add_trace(
            go.Scatter(
                x=month_labels,
                y=s10_main,
                name=s10_range_label,
                mode="lines+markers",
                line=dict(color="#F97316", width=2.5),
                marker=dict(size=6),
                hovertemplate=f"%{{x}}: <b>%{{y:.1f}} {s10_unit}</b><extra>{s10_range_label}</extra>",
            )
        )

        fig_s10.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=30, b=20),
            xaxis_title="Month",
            yaxis_title=f"{s10_label} ({s10_unit})",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            hovermode="x unified",
            height=430,
        )
        st.plotly_chart(fig_s10, use_container_width=True, config=chart_config("fig_s10"))

        st.divider()
        st.subheader(
            "Month-by-Month Distribution",
            help="Shows the full spread of values for each calendar month across your selected years—median, typical range, and outliers—rather than just the average.",
        )

        s11_col1, s11_col2, s11_col3 = st.columns([1.4, 1.0, 1.6])
        with s11_col1:
            s11_var = st.selectbox(
                "Variable",
                options=list(VAR_META.keys()),
                format_func=lambda k: f"{VAR_META[k][0]} ({VAR_META[k][1]})",
                index=0,
                key="s11_var",
            )
        with s11_col2:
            s11_style = st.radio(
                "Plot Style",
                ["Box", "Violin"],
                horizontal=True,
                key="s11_style",
            )
        with s11_col3:
            s11_years = st.slider(
                "Year Range",
                min_value=int(df["year"].min()),
                max_value=int(df["year"].max()),
                value=(2000, int(df["year"].max())),
                key="s11_years",
            )

        s11_label, s11_unit, s11_agg = VAR_META[s11_var]
        s11_src = df[(df["year"] >= s11_years[0]) & (df["year"] <= s11_years[1])].copy()

        # For sum variables (e.g., precipitation), show monthly totals per year
        if s11_agg == "sum":
            s11_plot_df = s11_src.groupby(["year", "month"])[s11_var].sum().reset_index()
            s11_yaxis = f"Monthly Total {s11_label} ({s11_unit})"
        else:
            s11_plot_df = s11_src[["month", s11_var]].copy()
            s11_yaxis = f"{s11_label} ({s11_unit})"

        month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        s11_plot_df["month_name"] = s11_plot_df["month"].map(lambda m: month_labels[m - 1])

        fig_s11 = go.Figure()
        for m_idx, m_name in enumerate(month_labels, start=1):
            vals = s11_plot_df.loc[s11_plot_df["month"] == m_idx, s11_var]
            if s11_style == "Box":
                fig_s11.add_trace(
                    go.Box(
                        y=vals,
                        name=m_name,
                        marker_color="#F97316",
                        line=dict(color="#F97316", width=1.5),
                        fillcolor="rgba(249, 115, 22, 0.25)",
                        boxpoints="outliers",
                        showlegend=False,
                        hovertemplate=f"{m_name}: <b>%{{y:.1f}} {s11_unit}</b><extra></extra>",
                    )
                )
            else:
                fig_s11.add_trace(
                    go.Violin(
                        y=vals,
                        name=m_name,
                        line_color="#38BDF8",
                        fillcolor="rgba(56, 189, 248, 0.25)",
                        box_visible=True,
                        meanline_visible=True,
                        points=False,
                        showlegend=False,
                        hovertemplate=f"{m_name}: <b>%{{y:.1f}} {s11_unit}</b><extra></extra>",
                    )
                )

        fig_s11.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=30, b=20),
            xaxis_title="Month",
            yaxis_title=s11_yaxis,
            hovermode="x unified",
            height=450,
        )
        st.plotly_chart(fig_s11, use_container_width=True, config=chart_config("fig_s11"))

        st.divider()
        st.subheader(
            "Shifting Seasons",
            help="Compares two custom periods month-by-month across Jan–Dec to show where Lagos's seasonal cycle has warmed, cooled, dried, or gotten wetter.",
        )

        s12_col1, s12_col2, s12_col3 = st.columns([1.2, 1.4, 1.4])
        with s12_col1:
            s12_var = st.selectbox(
                "Variable",
                options=list(VAR_META.keys()),
                format_func=lambda k: f"{VAR_META[k][0]} ({VAR_META[k][1]})",
                index=0,
                key="s12_var",
            )
        with s12_col2:
            s12_p1 = st.slider(
                "Period 1 (Baseline)",
                min_value=int(df["year"].min()),
                max_value=int(df["year"].max()),
                value=(1950, 1980),
                key="s12_p1",
            )
        with s12_col3:
            s12_p2 = st.slider(
                "Period 2 (Comparison)",
                min_value=int(df["year"].min()),
                max_value=int(df["year"].max()),
                value=(2000, int(df["year"].max())),
                key="s12_p2",
            )

        s12_label, s12_unit, s12_agg = VAR_META[s12_var]
        month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

        def _s12_monthly(sub_df: pd.DataFrame) -> pd.Series:
            if s12_agg == "sum":
                return sub_df.groupby(["year", "month"])[s12_var].sum().groupby("month").mean().reindex(range(1, 13))
            return sub_df.groupby("month")[s12_var].mean().reindex(range(1, 13))

        s12_m1 = _s12_monthly(df[(df["year"] >= s12_p1[0]) & (df["year"] <= s12_p1[1])])
        s12_m2 = _s12_monthly(df[(df["year"] >= s12_p2[0]) & (df["year"] <= s12_p2[1])])
        s12_diff = s12_m2 - s12_m1

        p1_label = f"{s12_p1[0]}–{s12_p1[1]}"
        p2_label = f"{s12_p2[0]}–{s12_p2[1]}"

        fig_s12 = go.Figure()
        fig_s12.add_trace(
            go.Scatter(
                x=month_labels,
                y=s12_m1,
                name=p1_label,
                mode="lines+markers",
                line=dict(color="#38BDF8", width=2.2, dash="dash"),
                marker=dict(size=6),
                hovertemplate=f"%{{x}}: <b>%{{y:.1f}} {s12_unit}</b><extra>{p1_label}</extra>",
            )
        )
        fig_s12.add_trace(
            go.Scatter(
                x=month_labels,
                y=s12_m2,
                name=p2_label,
                mode="lines+markers",
                line=dict(color="#F97316", width=2.5),
                marker=dict(size=6),
                fill="tonexty",
                fillcolor="rgba(249, 115, 22, 0.14)",
                customdata=s12_diff,
                hovertemplate=(
                    f"%{{x}}: <b>%{{y:.1f}} {s12_unit}</b>"
                    f"<br>Change: <b>%{{customdata:+.2f}} {s12_unit}</b>"
                    f"<extra>{p2_label}</extra>"
                ),
            )
        )

        fig_s12.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=30, b=20),
            xaxis_title="Month",
            yaxis_title=f"{s12_label} ({s12_unit})",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            hovermode="x unified",
            height=430,
        )
        st.plotly_chart(fig_s12, use_container_width=True, config=chart_config("fig_s12"))

        st.divider()
        st.subheader(
            "Monthly Anomalies Over Time",
            help="Displays every month's departure from your selected baseline average across the chosen year range. Blue cells are below normal; orange/red cells are above normal.",
        )

        s_an_c1, s_an_c2, s_an_c3 = st.columns([1.4, 1.1, 1.5])
        with s_an_c1:
            s_an_var = st.selectbox(
                "Variable",
                options=list(VAR_META.keys()),
                format_func=lambda k: f"{VAR_META[k][0]} ({VAR_META[k][1]})",
                index=2,  # temperature_2m_mean
                key="s_an_var",
            )
        with s_an_c2:
            s_an_base_opts = {
                "1991–2020": (1991, 2020),
                "1981–2010": (1981, 2010),
                "1961–1990": (1961, 1990),
                "1950–1980": (1950, 1980),
                "Full Period": (int(df["year"].min()), int(df["year"].max())),
            }
            s_an_base_label = st.selectbox(
                "Baseline",
                options=list(s_an_base_opts.keys()),
                index=0,
                key="s_an_base",
            )
        with s_an_c3:
            s_an_years = st.slider(
                "Year Range",
                min_value=int(df["year"].min()),
                max_value=int(df["year"].max()),
                value=(2000, int(df["year"].max())),
                key="s_an_years",
            )

        s_an_label, s_an_unit, s_an_agg = VAR_META[s_an_var]
        sb_start, sb_end = s_an_base_opts[s_an_base_label]
        month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

        # Aggregate each year-month properly (sum for precipitation, mean for others)
        s_an_monthly_all = df.groupby(["year", "month"])[s_an_var].agg(s_an_agg).reset_index()

        # Baseline average for each calendar month (1–12)
        s_an_norm = (
            s_an_monthly_all[
                (s_an_monthly_all["year"] >= sb_start) & (s_an_monthly_all["year"] <= sb_end)
            ]
            .groupby("month")[s_an_var]
            .mean()
        )

        # Calculate anomalies and filter to selected year range
        s_an_monthly_all["anomaly"] = s_an_monthly_all[s_an_var] - s_an_monthly_all["month"].map(s_an_norm)
        s_an_filtered = s_an_monthly_all[
            (s_an_monthly_all["year"] >= s_an_years[0]) & (s_an_monthly_all["year"] <= s_an_years[1])
        ]

        s_an_grid = (
            s_an_filtered.pivot(index="year", columns="month", values="anomaly")
            .reindex(columns=range(1, 13))
        )
        s_an_vals = (
            s_an_filtered.pivot(index="year", columns="month", values=s_an_var)
            .reindex(columns=range(1, 13))
        )

        max_abs = float(np.nanmax(np.abs(s_an_grid.values))) if s_an_grid.size > 0 else 1.0
        max_abs = max(max_abs, 0.1)

        fig_s_an = go.Figure(
            data=go.Heatmap(
                z=s_an_grid.values,
                x=month_labels,
                y=s_an_grid.index.astype(str),
                customdata=s_an_vals.values,
                zmid=0,
                zmin=-max_abs,
                zmax=max_abs,
                colorscale=[
                    [0.0, "#0284C7"],
                    [0.3, "#38BDF8"],
                    [0.5, "#1E293B"],
                    [0.7, "#F97316"],
                    [1.0, "#EF4444"],
                ],
                colorbar=dict(title=f"Δ {s_an_unit}"),
                hovertemplate=(
                    "Year: %{y} · %{x}<br>"
                    f"Anomaly: <b>%{{z:+.2f}} {s_an_unit}</b><br>"
                    f"Actual: %{{customdata:.1f}} {s_an_unit}"
                    f"<extra>{s_an_label} vs. {s_an_base_label}</extra>"
                ),
            )
        )

        fig_s_an.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=30, b=20),
            xaxis_title="Month",
            yaxis_title="Year",
            yaxis=dict(autorange="reversed"),
            height=520,
        )
        st.plotly_chart(fig_s_an, use_container_width=True, config=chart_config("fig_s_an"))

        st.divider()
        st.subheader(
            "Seasonal Rainfall Totals",
            help="Breaks each year's total rainfall (precipitation_sum) into Lagos's four seasons: Dry (Dec–Mar), Long Rains (Apr–Jul), August Break (Aug), and Short Rains (Sep–Nov). Note: December is grouped with the calendar year shown.",
        )

        rf_c1, rf_c2 = st.columns([1.0, 2.0])
        with rf_c1:
            rf_mode = st.radio(
                "Bar Mode",
                ["Stacked", "Grouped"],
                index=0,
                horizontal=True,
                key="rf_mode",
            )
        with rf_c2:
            rf_years = st.slider(
                "Year Range",
                min_value=int(df["year"].min()),
                max_value=int(df["year"].max()),
                value=(2000, int(df["year"].max())),
                key="rf_years",
            )

        def _lagos_season(m: int) -> str:
            if m in (12, 1, 2, 3):
                return "Dry (Dec–Mar)"
            if m in (4, 5, 6, 7):
                return "Long Rains (Apr–Jul)"
            if m == 8:
                return "August Break (Aug)"
            return "Short Rains (Sep–Nov)"

        rf_src = df[
            (df["year"] >= rf_years[0]) & (df["year"] <= rf_years[1])
        ][["year", "month", "precipitation_sum"]].copy()
        rf_src["season"] = rf_src["month"].map(_lagos_season)

        season_order = [
            ("Dry (Dec–Mar)", "#F59E0B"),
            ("Long Rains (Apr–Jul)", "#0284C7"),
            ("August Break (Aug)", "#F97316"),
            ("Short Rains (Sep–Nov)", "#38BDF8"),
        ]

        rf_grouped = (
            rf_src.groupby(["year", "season"])["precipitation_sum"]
            .sum()
            .unstack("season", fill_value=0.0)
        )

        fig_rf = go.Figure()
        for s_name, s_color in season_order:
            if s_name in rf_grouped.columns:
                fig_rf.add_trace(
                    go.Bar(
                        x=rf_grouped.index,
                        y=rf_grouped[s_name],
                        name=s_name,
                        marker_color=s_color,
                        hovertemplate=f"%{{x}}<br>{s_name}: <b>%{{y:,.1f}} mm</b><extra></extra>",
                    )
                )

        fig_rf.update_layout(
            barmode="stack" if rf_mode == "Stacked" else "group",
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=30, b=20),
            xaxis_title="Year",
            yaxis_title="Total Precipitation (mm)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            hovermode="x unified",
            height=440,
        )
        st.plotly_chart(fig_rf, use_container_width=True, config=chart_config("fig_rf"))



    elif explore_tab == "Distributions & Relationships":
        st.subheader(
            "Variable Distribution",
            help="Compares how often different values occur in your selected year range versus a baseline climate normal. Rightward shifts mean more frequent warmer, wetter, or more humid conditions.",
        )

        d13_col1, d13_col2, d13_col3 = st.columns([1.4, 1.0, 1.6])
        with d13_col1:
            d13_var = st.selectbox(
                "Variable",
                options=list(VAR_META.keys()),
                format_func=lambda k: f"{VAR_META[k][0]} ({VAR_META[k][1]})",
                index=0,
                key="d13_var",
            )
        with d13_col2:
            d13_freq = st.radio(
                "Resolution",
                ["Daily", "Weekly", "Monthly"],
                horizontal=True,
                key="d13_freq",
            )
        with d13_col3:
            d13_years = st.slider(
                "Year Range",
                min_value=int(df["year"].min()),
                max_value=int(df["year"].max()),
                value=(2000, int(df["year"].max())),
                key="d13_years",
            )

        d13_label, d13_unit, d13_agg = VAR_META[d13_var]

        def _d13_series(sub_df: pd.DataFrame) -> pd.Series:
            if d13_freq == "Monthly":
                return sub_df.groupby(["year", "month"])[d13_var].agg(d13_agg)
            if d13_freq == "Weekly":
                return sub_df.set_index("date")[d13_var].resample("W").agg(d13_agg).dropna()
            return sub_df[d13_var].dropna()

        d13_base = _d13_series(df[(df["year"] >= 1991) & (df["year"] <= 2020)])
        d13_sel = _d13_series(df[(df["year"] >= d13_years[0]) & (df["year"] <= d13_years[1])])

        d13_unit_pct = {"Daily": "% of days", "Weekly": "% of weeks", "Monthly": "% of months"}[d13_freq]

        fig_d13 = go.Figure()
        fig_d13.add_trace(
            go.Histogram(
                x=d13_base,
                name="1991–2020 Normal",
                histnorm="percent",
                marker_color="#38BDF8",
                opacity=0.45,
                nbinsx=40,
                hovertemplate=f"{d13_label}: %{{x:.1f}} {d13_unit}<br>%{{y:.1f}} {d13_unit_pct}<extra>1991–2020</extra>",
            )
        )
        fig_d13.add_trace(
            go.Histogram(
                x=d13_sel,
                name=f"{d13_years[0]}–{d13_years[1]}",
                histnorm="percent",
                marker_color="#F97316",
                opacity=0.55,
                nbinsx=40,
                hovertemplate=f"{d13_label}: %{{x:.1f}} {d13_unit}<br>%{{y:.1f}} {d13_unit_pct}<extra>{d13_years[0]}–{d13_years[1]}</extra>",
            )
        )

        # Vertical dashed mean lines for quick comparison
        fig_d13.add_vline(
            x=d13_base.mean(),
            line_dash="dash",
            line_color="#38BDF8",
            line_width=1.8,
            annotation_text=f"Normal avg: {d13_base.mean():.1f}",
            annotation_position="top left",
            annotation_font_color="#38BDF8",
        )
        fig_d13.add_vline(
            x=d13_sel.mean(),
            line_dash="dash",
            line_color="#F97316",
            line_width=1.8,
            annotation_text=f"Selected avg: {d13_sel.mean():.1f}",
            annotation_position="top right",
            annotation_font_color="#F97316",
        )

        fig_d13.update_layout(
            barmode="overlay",
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=40, b=20),
            xaxis_title=f"{d13_label} ({d13_unit})",
            yaxis_title=f"Share ({d13_unit_pct})",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            hovermode="x unified",
            height=440,
        )
        st.plotly_chart(fig_d13, use_container_width=True, config=chart_config("fig_d13"))

        st.divider()
        st.subheader(
            "Variable Relationships",
            help="Explore how any two climate variables move together. Includes a linear trend line and correlation coefficient (r), where values near +1 mean they rise together and near -1 mean they move opposite.",
        )

        var_keys_d14 = list(VAR_META.keys())

        d14_c1, d14_c2 = st.columns(2)
        with d14_c1:
            d14_x = st.selectbox(
                "X-axis variable",
                options=var_keys_d14,
                format_func=lambda k: f"{VAR_META[k][0]} ({VAR_META[k][1]})",
                index=0,  # temperature_2m_max
                key="d14_x",
            )
        with d14_c2:
            d14_y = st.selectbox(
                "Y-axis variable",
                options=var_keys_d14,
                format_func=lambda k: f"{VAR_META[k][0]} ({VAR_META[k][1]})",
                index=5 if len(var_keys_d14) > 5 else 1,  # relative_humidity_2m_mean
                key="d14_y",
            )

        d14_c3, d14_c4, d14_c5, d14_c6 = st.columns([1.0, 0.9, 0.8, 1.5])
        with d14_c3:
            d14_freq = st.radio(
                "Resolution",
                ["Daily", "Weekly", "Monthly"],
                index=2,
                horizontal=True,
                key="d14_freq",
            )
        with d14_c4:
            d14_color_by = st.selectbox(
                "Color by",
                ["None", "Year", "Month", "Season"],
                index=0,
                key="d14_color_by",
            )
        with d14_c5:
            d14_trend = st.checkbox("Trend line", value=True, key="d14_trend")
        with d14_c6:
            d14_years = st.slider(
                "Year Range",
                min_value=int(df["year"].min()),
                max_value=int(df["year"].max()),
                value=(2000, int(df["year"].max())),
                key="d14_years",
            )

        x_label, x_unit, x_agg = VAR_META[d14_x]
        y_label, y_unit, y_agg = VAR_META[d14_y]

        d14_src = df[(df["year"] >= d14_years[0]) & (df["year"] <= d14_years[1])].copy()

        if d14_freq == "Monthly":
            d14_plot = (
                d14_src.groupby(["year", "month"])
                .agg({d14_x: x_agg, d14_y: y_agg})
                .dropna()
                .reset_index()
            )
            d14_plot["label"] = pd.to_datetime(
                d14_plot[["year", "month"]].assign(day=1)
            ).dt.strftime("%Y-%m")
            point_size = 7
            point_opacity = 0.78
        elif d14_freq == "Weekly":
          d14_plot = (
              d14_src.set_index("date")[[d14_x, d14_y]]
              .resample("W")
              .agg({d14_x: x_agg, d14_y: y_agg})
              .dropna()
              .reset_index()
          )
          d14_plot["label"] = d14_plot["date"].dt.strftime("%Y-%m-%d")
          point_size = 5
          point_opacity = 0.55
        else:
            d14_plot = d14_src[["date", d14_x, d14_y]].dropna().copy()
            d14_plot["label"] = d14_plot["date"].dt.strftime("%Y-%m-%d")
            point_size = 4
            point_opacity = 0.35

        # Compute correlation if both variables have variance
        r_val = np.nan
        r2_val = np.nan
        if len(d14_plot) >= 2 and d14_plot[d14_x].nunique() > 1 and d14_plot[d14_y].nunique() > 1:
            r_val = d14_plot[d14_x].corr(d14_plot[d14_y])
            r2_val = r_val ** 2

        # Ensure year/month exist on d14_plot for all resolutions
        if "year" not in d14_plot.columns:
            d14_plot["year"] = pd.to_datetime(d14_plot["date"]).dt.year
            d14_plot["month"] = pd.to_datetime(d14_plot["date"]).dt.month

        fig_d14 = go.Figure()

        if d14_color_by == "None":
            fig_d14.add_trace(
                go.Scatter(
                    x=d14_plot[d14_x],
                    y=d14_plot[d14_y],
                    mode="markers",
                    name=f"{d14_freq} observations",
                    marker=dict(color="#38BDF8", size=point_size, opacity=point_opacity),
                    customdata=d14_plot["label"],
                    hovertemplate=(
                        "<b>%{customdata}</b><br>"
                        f"{x_label}: %{{x:.1f}} {x_unit}<br>"
                        f"{y_label}: %{{y:.1f}} {y_unit}<extra></extra>"
                    ),
                )
            )
        elif d14_color_by in ("Year", "Month"):
            c_col = "year" if d14_color_by == "Year" else "month"
            fig_d14.add_trace(
                go.Scatter(
                    x=d14_plot[d14_x],
                    y=d14_plot[d14_y],
                    mode="markers",
                    name=f"{d14_freq} observations",
                    marker=dict(
                        color=d14_plot[c_col],
                        colorscale=[[0.0, "#38BDF8"], [0.5, "#FBBF24"], [1.0, "#F97316"]],
                        showscale=True,
                        colorbar=dict(title=d14_color_by),
                        size=point_size,
                        opacity=point_opacity,
                    ),
                    customdata=d14_plot["label"],
                    hovertemplate=(
                        "<b>%{customdata}</b><br>"
                        f"{x_label}: %{{x:.1f}} {x_unit}<br>"
                        f"{y_label}: %{{y:.1f}} {y_unit}<extra></extra>"
                    ),
                )
            )
        else:
            def _d14_season(m: int) -> str:
                if m in (12, 1, 2, 3):
                    return "Dry (Dec–Mar)"
                if m in (4, 5, 6, 7):
                    return "Long Rains (Apr–Jul)"
                if m == 8:
                    return "August Break (Aug)"
                return "Short Rains (Sep–Nov)"

            d14_plot["season"] = d14_plot["month"].map(_d14_season)
            s_palette = [
                ("Dry (Dec–Mar)", "#F59E0B"),
                ("Long Rains (Apr–Jul)", "#0284C7"),
                ("August Break (Aug)", "#F97316"),
                ("Short Rains (Sep–Nov)", "#38BDF8"),
            ]
            for s_name, s_color in s_palette:
                sub = d14_plot[d14_plot["season"] == s_name]
                if not sub.empty:
                    fig_d14.add_trace(
                        go.Scatter(
                            x=sub[d14_x],
                            y=sub[d14_y],
                            mode="markers",
                            name=s_name,
                            marker=dict(color=s_color, size=point_size, opacity=point_opacity),
                            customdata=sub["label"],
                            hovertemplate=(
                                "<b>%{customdata}</b><br>"
                                f"{x_label}: %{{x:.1f}} {x_unit}<br>"
                                f"{y_label}: %{{y:.1f}} {y_unit}<extra>{s_name}</extra>"
                            ),
                        )
                    )

        if d14_trend and not np.isnan(r_val):
            slope, intercept = np.polyfit(d14_plot[d14_x], d14_plot[d14_y], 1)
            x_line = np.linspace(d14_plot[d14_x].min(), d14_plot[d14_x].max(), 100)
            y_line = slope * x_line + intercept
            fig_d14.add_trace(
                go.Scatter(
                    x=x_line,
                    y=y_line,
                    mode="lines",
                    name=f"Trend (r = {r_val:+.2f}, R² = {r2_val:.2f})",
                    line=dict(color="#F97316", width=2.4, dash="dash"),
                    hoverinfo="skip",
                )
            )

        fig_d14.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111C2E",
            plot_bgcolor="#111C2E",
            margin=dict(l=20, r=20, t=30, b=20),
            xaxis_title=f"{x_label} ({x_unit})",
            yaxis_title=f"{y_label} ({y_unit})",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            height=450,
        )
        st.plotly_chart(fig_d14, use_container_width=True, config=chart_config("fig_d14"))

        st.divider()
        st.subheader(
            "Correlation Matrix",
            help="Pearson correlation (r) across all climate variables. +1 (orange) means two variables rise together; −1 (blue) means one falls as the other rises; 0 (dark) means little linear relationship.",
        )

        cmtx_c1, cmtx_c2, cmtx_c3 = st.columns([1.1, 1.0, 1.9])
        with cmtx_c1:
            cmtx_view = st.radio(
                "View",
                ["Ranked Bars", "Full Matrix"],
                index=0,
                horizontal=True,
                key="cmtx_view",
            )
        with cmtx_c2:
            cmtx_freq = st.radio(
                "Resolution",
                ["Daily", "Weekly", "Monthly"],
                index=2,
                horizontal=True,
                key="cmtx_freq",
            )
        with cmtx_c3:
            cmtx_years = st.slider(
                "Year Range",
                min_value=int(df["year"].min()),
                max_value=int(df["year"].max()),
                value=(2000, int(df["year"].max())),
                key="cmtx_years",
            )

        cmtx_cols = [k for k in VAR_META.keys() if k in df.columns]
        cmtx_src = df[
            (df["year"] >= cmtx_years[0]) & (df["year"] <= cmtx_years[1])
        ][["date"] + cmtx_cols].copy()

        if cmtx_freq == "Monthly":
            agg_map = {k: VAR_META[k][2] for k in cmtx_cols}
            cmtx_agg = cmtx_src.set_index("date").resample("ME").agg(agg_map)
        elif cmtx_freq == "Weekly":
            agg_map = {k: VAR_META[k][2] for k in cmtx_cols}
            cmtx_agg = cmtx_src.set_index("date").resample("W").agg(agg_map)
        else:
            cmtx_agg = cmtx_src[cmtx_cols]

        corr_df = cmtx_agg.corr(method="pearson")
        short_labels = [VAR_META[k][0] for k in cmtx_cols]

        if cmtx_view == "Ranked Bars":
            cmtx_target = st.selectbox(
                "Compare all variables against",
                options=cmtx_cols,
                format_func=lambda k: f"{VAR_META[k][0]} ({VAR_META[k][1]})",
                index=0,
                key="cmtx_target",
            )

            bar_series = corr_df[cmtx_target].drop(labels=[cmtx_target]).sort_values(ascending=True)
            bar_labels = [VAR_META[k][0] for k in bar_series.index]
            bar_vals = bar_series.values
            bar_colors = np.where(bar_vals >= 0, "#F97316", "#38BDF8")

            fig_corr = go.Figure(
                data=go.Bar(
                    x=bar_vals,
                    y=bar_labels,
                    orientation="h",
                    marker_color=bar_colors,
                    text=[f"{v:+.2f}" for v in bar_vals],
                    textposition="outside",
                    hovertemplate=(
                        "<b>%{y}</b><br>"
                        f"vs. {VAR_META[cmtx_target][0]}<br>"
                        "Correlation (r): <b>%{x:+.2f}</b><extra></extra>"
                    ),
                )
            )
            fig_corr.add_vline(x=0, line_color="#94A3B8", line_width=1)
            fig_corr.update_layout(
                template="plotly_dark",
                paper_bgcolor="#111C2E",
                plot_bgcolor="#111C2E",
                margin=dict(l=20, r=40, t=20, b=20),
                xaxis=dict(title="Pearson Correlation (r)", range=[-1.15, 1.15]),
                yaxis=dict(tickfont=dict(size=11)),
                showlegend=False,
                height=520,
            )
        else:
            fig_corr = go.Figure(
                data=go.Heatmap(
                    z=corr_df.values,
                    x=short_labels,
                    y=short_labels,
                    zmin=-1.0,
                    zmax=1.0,
                    zmid=0.0,
                    colorscale=[
                        [0.0, "#0284C7"],
                        [0.25, "#38BDF8"],
                        [0.5, "#1E293B"],
                        [0.75, "#F97316"],
                        [1.0, "#EA580C"],
                    ],
                    text=np.round(corr_df.values, 2),
                    texttemplate="%{text:.2f}",
                    textfont=dict(size=9, color="#F8FAFC"),
                    colorbar=dict(title="r"),
                    hovertemplate="%{y} vs. %{x}<br>Correlation (r): <b>%{z:+.2f}</b><extra></extra>",
                )
            )
            fig_corr.update_layout(
                template="plotly_dark",
                paper_bgcolor="#111C2E",
                plot_bgcolor="#111C2E",
                margin=dict(l=20, r=20, t=30, b=20),
                xaxis=dict(tickangle=-45, tickfont=dict(size=9)),
                yaxis=dict(autorange="reversed", tickfont=dict(size=9)),
                height=600,
            )

        st.plotly_chart(fig_corr, use_container_width=True, config=chart_config("fig_corr"))
        st.divider()
        st.subheader(
            "Extremes & Records",
            help="View the highest or lowest recorded days for any climate variable, ranked alongside their departure from your selected baseline period.",
        )

        var_keys_d15 = list(VAR_META.keys())

        d15_c1, d15_c2, d15_c3, d15_c4, d15_c5 = st.columns([1.5, 0.9, 0.8, 1.1, 1.4])
        with d15_c1:
            d15_var = st.selectbox(
                "Variable",
                options=var_keys_d15,
                format_func=lambda k: f"{VAR_META[k][0]} ({VAR_META[k][1]})",
                index=0,
                key="d15_var",
            )
        with d15_c2:
            d15_dir = st.radio(
                "Extreme",
                ["Highest", "Lowest"],
                horizontal=True,
                key="d15_dir",
            )
        with d15_c3:
            d15_top_n = st.selectbox(
                "Show top",
                options=[10, 20, 50],
                index=0,
                key="d15_top_n",
            )
        with d15_c4:
            d15_base_opts = {
                "1991–2020": (1991, 2020),
                "1981–2010": (1981, 2010),
                "1961–1990": (1961, 1990),
                "1950–1980": (1950, 1980),
                "Full Period": (int(df["year"].min()), int(df["year"].max())),
            }
            d15_base_label = st.selectbox(
                "Baseline",
                options=list(d15_base_opts.keys()),
                index=0,
                key="d15_base_label",
            )
        with d15_c5:
            d15_years = st.slider(
                "Year Range",
                min_value=int(df["year"].min()),
                max_value=int(df["year"].max()),
                value=(2000, int(df["year"].max())),
                key="d15_years",
            )

        d15_label, d15_unit, _ = VAR_META[d15_var]
        b_start, b_end = d15_base_opts[d15_base_label]

        d15_src = df[
            (df["year"] >= d15_years[0]) & (df["year"] <= d15_years[1])
        ][["date", d15_var]].dropna().copy()

        d15_norm_mean = df[
            (df["year"] >= b_start) & (df["year"] <= b_end)
        ][d15_var].mean()

        d15_val_col = f"{d15_label} ({d15_unit})"
        d15_diff_col = f"vs {d15_base_label} Avg ({d15_unit})"

        d15_ranked = (
            d15_src.sort_values(by=d15_var, ascending=(d15_dir == "Lowest"))
            .head(d15_top_n)
            .reset_index(drop=True)
        )
        d15_ranked.insert(0, "Rank", d15_ranked.index + 1)
        d15_ranked["Date"] = d15_ranked["date"].dt.strftime("%Y-%m-%d")
        d15_ranked[d15_val_col] = d15_ranked[d15_var].round(2)
        d15_ranked[d15_diff_col] = (d15_ranked[d15_var] - d15_norm_mean).round(2)

        d15_display = d15_ranked[["Rank", "Date", d15_val_col, d15_diff_col]]

        d15_styled = (
            d15_display.style
            .format({d15_val_col: "{:.2f}", d15_diff_col: "{:+.2f}"})
            .set_properties(**{"text-align": "center"})
            .set_table_styles([{"selector": "th", "props": [("text-align", "center")]}])
        )

        st.dataframe(
            d15_styled,
            use_container_width=True,
            hide_index=True,
        )

elif page == "Calendar":
    st.title("Daily Weather Calendar")
    st.caption("Browse day-by-day historical weather across Lagos's archive as an interactive calendar heatmap.")

    # Ensure Rothfusz Heat Index (°C) is available even if user opens Calendar before Explore
    if "heat_index_c" not in df.columns:
        t_f = df["temperature_2m_max"] * 9.0 / 5.0 + 32.0
        rh = df["relative_humidity_2m_min"].clip(0, 100)
        hi_simple = 0.5 * (t_f + 61.0 + ((t_f - 68.0) * 1.2) + (rh * 0.094))
        hi_reg = (
            -42.379
            + 2.04901523 * t_f
            + 10.14333127 * rh
            - 0.22475541 * t_f * rh
            - 0.00683783 * t_f**2
            - 0.05481717 * rh**2
            + 0.00122874 * t_f**2 * rh
            + 0.00085282 * t_f * rh**2
            - 0.00000199 * t_f**2 * rh**2
        )
        low_adj = ((13.0 - rh) / 4.0) * np.sqrt((17.0 - (t_f - 95.0).abs()).clip(0) / 17.0)
        hi_reg = np.where((rh < 13.0) & (t_f >= 80.0) & (t_f <= 112.0), hi_reg - low_adj, hi_reg)
        high_adj = ((rh - 85.0) / 10.0) * ((87.0 - t_f) / 5.0)
        hi_reg = np.where((rh > 85.0) & (t_f >= 80.0) & (t_f <= 87.0), hi_reg + high_adj, hi_reg)
        hi_f = np.where((hi_simple + t_f) / 2.0 >= 80.0, hi_reg, hi_simple)
        df["heat_index_c"] = (hi_f - 32.0) * 5.0 / 9.0

    VAR_META_CAL = {
        "temperature_2m_max": ("Daily Max Temperature", "°C"),
        "temperature_2m_min": ("Daily Min Temperature", "°C"),
        "temperature_2m_mean": ("Daily Mean Temperature", "°C"),
        "heat_index_c": ("Heat Index (HI — Rothfusz)", "°C"),
        "apparent_temperature_max": ("Apparent Temp Max", "°C"),
        "apparent_temperature_min": ("Apparent Temp Min", "°C"),
        "apparent_temperature_mean": ("Apparent Temp Mean", "°C"),
        "relative_humidity_2m_mean": ("Mean Relative Humidity", "%"),
        "relative_humidity_2m_max": ("Max Relative Humidity", "%"),
        "relative_humidity_2m_min": ("Min Relative Humidity", "%"),
        "dew_point_2m_mean": ("Mean Dew Point", "°C"),
        "precipitation_sum": ("Precipitation", "mm"),
        "precipitation_hours": ("Precipitation Hours", "hrs"),
        "wind_speed_10m_max": ("Max Wind Speed", "km/h"),
        "shortwave_radiation_sum": ("Solar Radiation", "MJ/m²"),
        "dtr_c": ("Daily Temperature Range (DTR)", "°C"),
    }
    VAR_META_CAL = {k: v for k, v in VAR_META_CAL.items() if k in df.columns}

    all_cal_years = sorted(df["year"].unique().tolist(), reverse=True)

    c_cal1, c_cal2, c_cal3 = st.columns([1.5, 0.9, 1.4])
    with c_cal1:
        cal_var = st.selectbox(
            "Variable",
            options=list(VAR_META_CAL.keys()),
            format_func=lambda k: f"{VAR_META_CAL[k][0]} ({VAR_META_CAL[k][1]})",
            index=0,
            key="cal_var",
        )
    with c_cal2:
        cal_year = st.selectbox(
            "Year",
            options=all_cal_years,
            index=0,  # Most recent year (2026)
            key="cal_year",
        )
    with c_cal3:
        cal_scale_mode = st.selectbox(
            "Color Scale",
            options=["Fixed across all years", "Auto-scale to selected year"],
            index=0,
            key="cal_scale_mode",
        )

    cal_label, cal_unit = VAR_META_CAL[cal_var]
    year_df = df[df["year"] == cal_year].sort_values("date").copy()

    # Determine color scale bounds
    if cal_scale_mode == "Fixed across all years":
        z_min = float(df[cal_var].quantile(0.01))
        z_max = float(df[cal_var].quantile(0.99))
    else:
        z_min = float(year_df[cal_var].min())
        z_max = float(year_df[cal_var].max())
    if z_min >= z_max:
        z_max = z_min + 1.0

    # Color scale matching dashboard palette (blue -> amber -> orange -> red)
    if cal_var in ("precipitation_sum", "precipitation_hours", "relative_humidity_2m_mean", "relative_humidity_2m_max", "relative_humidity_2m_min"):
        cal_colorscale = [
            [0.0, "#1E293B"],
            [0.3, "#0284C7"],
            [0.65, "#38BDF8"],
            [1.0, "#F97316"],
        ]
    else:
        cal_colorscale = [
            [0.0, "#0284C7"],
            [0.3, "#38BDF8"],
            [0.55, "#FBBF24"],
            [0.8, "#F97316"],
            [1.0, "#EF4444"],
        ]

    st.subheader(
        "Daily Weather Calendar",
        help="Each square represents a single day, colored by the selected climate variable and unit.",
    )

    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    # Build a 12 (months) x 31 (day of month) grid
    z_grid = np.full((12, 31), np.nan)
    hover_grid = np.full((12, 31), "", dtype=object)

    year_lookup = year_df.set_index(year_df["date"].dt.strftime("%Y-%m-%d"))
    for m_idx in range(1, 13):
        for d_idx in range(1, 32):
            try:
                dt = pd.Timestamp(year=cal_year, month=m_idx, day=d_idx)
            except ValueError:
                # Invalid calendar date (e.g., Feb 30)
                hover_grid[m_idx - 1, d_idx - 1] = "Invalid date"
                continue
            ds = dt.strftime("%Y-%m-%d")
            if ds in year_lookup.index:
                row = year_lookup.loc[ds]
                val = float(row[cal_var])
                z_grid[m_idx - 1, d_idx - 1] = val
                tmax_s = f"{row['temperature_2m_max']:.1f}°C" if "temperature_2m_max" in row else "N/A"
                tmin_s = f"{row['temperature_2m_min']:.1f}°C" if "temperature_2m_min" in row else "N/A"
                rh_s = f"{row['relative_humidity_2m_mean']:.0f}%" if "relative_humidity_2m_mean" in row else "N/A"
                hi_s = f"{row['heat_index_c']:.1f}°C" if "heat_index_c" in row else "N/A"
                rain_s = f"{row['precipitation_sum']:.1f} mm" if "precipitation_sum" in row else "N/A"
                hover_grid[m_idx - 1, d_idx - 1] = (
                    f"<b>{dt.strftime('%b %d, %Y')}</b><br>"
                    f"{cal_label}: <b>{val:.1f} {cal_unit}</b><br>"
                    f"Tmax: {tmax_s} · Tmin: {tmin_s}<br>"
                    f"RH: {rh_s} · HI: {hi_s} · Rain: {rain_s}"
                )
            else:
                hover_grid[m_idx - 1, d_idx - 1] = f"<b>{dt.strftime('%b %d, %Y')}</b><br>No data"

    fig_cal = go.Figure(
        data=go.Heatmap(
            z=z_grid,
            x=list(range(1, 32)),
            y=month_names,
            zmin=z_min,
            zmax=z_max,
            colorscale=cal_colorscale,
            xgap=3,
            ygap=3,
            hoverongaps=False,
            customdata=hover_grid,
            hovertemplate="%{customdata}<extra></extra>",
            colorbar=dict(title=cal_unit),
        )
    )

    fig_cal.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111C2E",
        plot_bgcolor="#111C2E",
        margin=dict(l=20, r=20, t=20, b=30),
        xaxis=dict(title="Day of Month", tickmode="linear", dtick=2),
        yaxis=dict(autorange="reversed"),
        height=440,
    )
    st.container(key="wide_cal").plotly_chart(fig_cal, use_container_width=True, config=chart_config("fig_cal"))

    # --- Selected Day Details (Day Inspector) ---
    st.divider()
    st.subheader(
        "Selected Day Details",
        help="Pick any available date in the selected year to inspect all recorded weather measurements for that day.",
    )

    avail_dates = year_df["date"].dt.date.tolist()
    if avail_dates:
        # Default to hottest day in the selected year for immediate interest
        hottest_idx = int(year_df[cal_var].idxmax()) if not year_df[cal_var].isna().all() else year_df.index[-1]
        default_day = df.loc[hottest_idx, "date"].date()

        sel_day = st.date_input(
            "Inspect date",
            value=default_day,
            min_value=min(avail_dates),
            max_value=max(avail_dates),
            key=f"cal_day_{cal_year}",
        )

        day_match = year_df[year_df["date"].dt.date == sel_day]
        if not day_match.empty:
            drow = day_match.iloc[0]
            k1, k2, k3, k4, k5 = st.columns(5)
            k1.metric("Max Temp", f"{drow['temperature_2m_max']:.1f} °C")
            k2.metric("Min Temp", f"{drow['temperature_2m_min']:.1f} °C")
            k3.metric("Mean Humidity", f"{drow['relative_humidity_2m_mean']:.1f} %")
            hi_val = float(drow["heat_index_c"])
            hi_flag = "Danger" if hi_val >= 39.4 else ("Extreme Caution" if hi_val >= 32.2 else ("Caution" if hi_val >= 26.7 else "Normal"))
            k4.metric("Heat Index (Rothfusz)", f"{hi_val:.1f} °C", hi_flag, delta_color="off")
            rain_val = float(drow["precipitation_sum"])
            k5.metric("Precipitation", f"{rain_val:.1f} mm", "Wet" if rain_val >= 1.0 else "Dry", delta_color="off")
        else:
            st.info("No observation available for that exact date.")

    # --- Bottom Table (st.dataframe) ---
    st.divider()
    st.subheader(
        "Daily Records Table",
        help="Sortable, searchable daily table for the selected year. Use the download button on the table toolbar to export CSV.",
    )
    table_cols = [
        "date",
        "temperature_2m_max",
        "temperature_2m_min",
        "temperature_2m_mean",
        "relative_humidity_2m_mean",
        "heat_index_c",
        "precipitation_sum",
        "dtr_c",
    ]
    table_cols = [c for c in table_cols if c in year_df.columns]
    cal_table = year_df[table_cols].sort_values("date", ascending=False).copy()
    cal_table["date"] = cal_table["date"].dt.strftime("%Y-%m-%d")
    st.dataframe(cal_table, use_container_width=True, hide_index=True, height=360)

elif page == "Data Explorer":
    st.title("Data Explorer")
    st.caption(f"Showing {len(df):,} daily records from Open-Meteo (ERA5 + Forecast API).")
    st.dataframe(df.sort_values("date", ascending=False), use_container_width=True, height=520)

else:
    st.title("About & Methodology")
    st.caption("Sources, definitions, derived formulas, and known limitations behind the Lagos Climate Explorer.")

    # Quick facts row (dynamically pulls coverage from the loaded dataset)
    a1, a2, a3, a4 = st.columns(4)
    a1.metric("Location", "Lagos, Nigeria", "6.5244° N · 3.3792° E", delta_color="off")
    a2.metric("Data Source", "Open-Meteo", "ERA5 + Forecast API", delta_color="off")
    a3.metric("Coverage", f"Since {int(df['year'].min())}", f"{len(df):,} daily records", delta_color="off")
    a4.metric("Latest Record", df["date"].max().strftime("%Y-%m-%d"), "Daily resolution", delta_color="off")

    st.divider()

    st.subheader(
        "Data Source & Provenance",
        help="Where the numbers come from and how they are stored before being plotted.",
    )
    st.markdown(
        """
        - **Provider:** Open-Meteo API — `ERA5-Seamless` reanalysis for the 1950–present archive, supplemented by the live **Forecast API** (`past_days`) for the most recent days.
        - **Coordinates:** `6.5244° N, 3.3792° E` (Lagos, Nigeria).
        - **Nature of data:** Gridded climate reanalysis derived from satellite, radar, surface observations, and physics-based numerical models — **not** a single rooftop weather station.
        - **Pipeline & Format:** Automated daily ingestion into a validated Parquet dataset, with dynamic refresh as new records become available."
        """
    )

    st.divider()

    st.subheader(
        "Variables & Derived Metrics",
        help="Plain-English definitions and formulas for the core measurements and calculated indices used across the app.",
    )
    with st.expander("Variable Dictionary", expanded=False):
        st.markdown(
            """
            | Metric | Unit | Description |
            | :--- | :--- | :--- |
            | **Temperature (`Tmax`, `Tmin`, `Tmean`)** | °C | Daily maximum, minimum, and mean 2-meter air temperature. |
            | **Relative Humidity (`RHmax`, `RHmin`, `RHmean`)** | % | Daily maximum, minimum, and mean 2-meter relative humidity. |
            | **Apparent Temperature** | °C | Open-Meteo's built-in feels-like temperature incorporating temperature, humidity, wind speed, and solar radiation. |
            | **Dew Point (`Td`)** | °C | Temperature at which air reaches saturation. Higher values signal muggier, stickier conditions (`≥ 22°C` muggy, `≥ 24°C` oppressive). |
            | **Precipitation & Hours** | mm / hrs | Total daily rainfall volume and hours with measurable precipitation. |
            | **Wind Speed (`max`)** | km/h | Peak 10-meter wind speed recorded during the day. |
            | **Solar Radiation** | MJ/m² | Total incoming shortwave solar energy received at the surface. |
            | **Daily Temperature Range (DTR)** | °C | Day-to-night temperature swing: `Tmax − Tmin`. |
            """
        )

    with st.expander("Derived Formulas & Baselines"):
        st.markdown(
            """
            - **Rothfusz Heat Index (`heat_index_c`):** Calculated from daily `Tmax` and `RHmin` using the NOAA/NWS Rothfusz regression (with NOAA low/high-humidity adjustments). Reference thresholds: **Caution** `≥ 26.7°C`, **Extreme Caution** `≥ 32.2°C`, **Danger** `≥ 39.4°C`. Kept strictly separate from Open-Meteo's `apparent_temperature_max`.
            - **Cooling Gaps (Sensible ΔT & Latent Δe):** Daytime skin temperature assumed at `35°C` (`Tmax` / `RHmin`); nighttime skin temperature assumed at `34°C` (`Tmin` / `RHmax`). Saturation vapor pressure (`esat`) uses the **Tetens** formula in hPa.
            - **Cooling Degree Days (CDD):** `max(0, Tmean − Base Temp)` summed annually to track cumulative cooling demand.
            - **Baselines & Anomalies:** Selectable across `1991–2020`, `1981–2010`, `1961–1990`, `1950–1980`, or `Full Period`. Anomalies equal **observed value minus baseline average** for the matching calendar day, month, or year.
            """
        )

    st.divider()

    st.subheader(
        "Known Limitations",
        help="Important caveats to keep in mind when interpreting charts or exporting data.",
    )
    st.markdown(
        """
        - **Reanalysis vs. ground stations:** Grid-cell values smooth out microclimates (such as coastal sea-breeze pockets or urban heat islands inside Lagos) and may differ slightly from individual street-level thermometers.
        - **Partial years:** The most recent calendar year ends at the latest available record date shown above; avoid comparing incomplete annual totals against full 365-day years.
        - **Heat Index vs. Apparent Temperature:** Both are feels-like metrics, but Rothfusz Heat Index uses only temperature and humidity, while Apparent Temperature also factors in wind and sunlight.
        - **Correlation vs. causation:** This dashboard describes historical weather conditions in Lagos; it does not isolate or prove larger climate drivers (such as El Niño) on its own.
        """
    )

    st.divider()

    st.subheader(
        "Featured Research",
        help="Published research reports, deep dives, and downloadable PDFs.",
    )
    st.markdown(
        "**Hotter and Harder to Cool: What Lagos's Weather Data Says About El Niño**  \n"
    )

    assets_dir = PROJECT_ROOT / "assets"
    pdf_files = sorted(assets_dir.glob("*.pdf")) if assets_dir.exists() else []

    r_col1, r_col2, _ = st.columns([1.2, 1.2, 2.6])
    with r_col1:
        if pdf_files:
            report_path = pdf_files[0]
            st.download_button(
                label="Download PDF Report",
                data=report_path.read_bytes(),
                file_name=report_path.name,
                mime="application/pdf",
                use_container_width=True,
            )
        else:
            st.caption("No PDF found in `assets/`.")
    with r_col2:
        st.link_button(
            "Read on Substack",
            "https://substack.com/@datainpractice/p-227242939",
            use_container_width=True,
        )
    
    st.caption("Built by **Pascal Abams** · Lagos Climate Explorer · Powered by Python, Streamlit, and Plotly.")