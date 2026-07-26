"""
Eco-Loop Building Agents — Streamlit Dashboard

Professional green-themed interactive dashboard for building
optimization monitoring and control.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import setup_logging, validate_config, REPORTS_DIR

logger = setup_logging("dashboard")

# ─── Page Configuration ─────────────────────────────────────────────────────
st.set_page_config(
    page_title="Eco-Loop Building Agents",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ─── Custom CSS ──────────────────────────────────────────────────────────────
def inject_custom_css():
    """Inject clean, professional green-themed CSS."""
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * { font-family: 'Inter', sans-serif; }
    
    .stApp {
        background: #0c1a12;
    }
    
    [data-testid="stSidebar"] {
        background: #0f1f15;
        border-right: 1px solid rgba(34, 197, 94, 0.12);
    }
    
    .main-header {
        background: rgba(34, 197, 94, 0.06);
        border: 1px solid rgba(34, 197, 94, 0.15);
        border-radius: 14px;
        padding: 28px 36px;
        margin-bottom: 28px;
    }
    
    .main-header h1 {
        color: #4ade80;
        font-size: 1.9em;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.01em;
    }
    
    .main-header p {
        color: rgba(134, 239, 172, 0.7);
        font-size: 1em;
        font-weight: 400;
        margin: 6px 0 0 0;
    }
    
    .metric-card {
        background: rgba(34, 197, 94, 0.04);
        border: 1px solid rgba(34, 197, 94, 0.12);
        border-radius: 12px;
        padding: 22px;
        text-align: center;
        transition: border-color 0.2s ease, transform 0.2s ease;
    }
    
    .metric-card:hover {
        border-color: rgba(34, 197, 94, 0.3);
        transform: translateY(-1px);
    }
    
    .metric-value {
        font-size: 2em;
        font-weight: 700;
        color: #4ade80;
        line-height: 1.2;
    }
    
    .metric-label {
        font-size: 0.75em;
        color: rgba(134, 239, 172, 0.6);
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin-top: 6px;
        font-weight: 500;
    }
    
    .metric-delta-positive { color: #4ade80; font-size: 0.85em; margin-top: 4px; }
    .metric-delta-negative { color: #f87171; font-size: 0.85em; margin-top: 4px; }
    
    .phase-indicator {
        background: rgba(34, 197, 94, 0.04);
        border-left: 3px solid #22c55e;
        padding: 14px 18px;
        border-radius: 0 10px 10px 0;
        margin: 10px 0;
        color: #d1fae5;
        font-size: 0.92em;
        line-height: 1.7;
    }
    
    .section-header {
        color: #4ade80;
        border-bottom: 1px solid rgba(34, 197, 94, 0.15);
        padding-bottom: 10px;
        margin-bottom: 20px;
        font-weight: 600;
    }
    
    /* Streamlit metric overrides */
    [data-testid="stMetric"] {
        background: rgba(34, 197, 94, 0.04);
        border: 1px solid rgba(34, 197, 94, 0.1);
        border-radius: 10px;
        padding: 18px;
        overflow: visible !important;
    }
    
    [data-testid="stMetricValue"] {
        color: #4ade80 !important;
        font-weight: 600 !important;
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
        word-break: break-word !important;
        font-size: calc(1.4rem + 0.4vw) !important;
    }
    
    [data-testid="stMetricLabel"] {
        color: rgba(134, 239, 172, 0.6) !important;
        font-weight: 500 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.5px !important;
        font-size: 0.75em !important;
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
    }
    
    [data-testid="stMetricDelta"] svg {
        display: none;
    }
    
    [data-testid="stMetricDelta"] {
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] .stRadio > label {
        color: rgba(134, 239, 172, 0.7);
    }
    
    div[role="radiogroup"] label {
        color: #d1fae5 !important;
        font-weight: 400 !important;
        font-size: 0.92em !important;
    }
    
    .stButton > button {
        background: #16a34a;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 24px;
        font-weight: 600;
        font-size: 0.88em;
        transition: all 0.2s ease;
        letter-spacing: 0.01em;
    }
    
    .stButton > button:hover {
        background: #22c55e;
        transform: translateY(-1px);
    }
    
    .stExpander {
        background: rgba(34, 197, 94, 0.03);
        border: 1px solid rgba(34, 197, 94, 0.1);
        border-radius: 10px;
    }
    
    hr {
        border-color: rgba(34, 197, 94, 0.1);
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: rgba(34, 197, 94, 0.04);
        border: 1px solid rgba(34, 197, 94, 0.1);
        border-radius: 8px 8px 0 0;
        color: rgba(134, 239, 172, 0.7);
        font-size: 0.88em;
    }
    
    .stTabs [aria-selected="true"] {
        background: rgba(34, 197, 94, 0.12) !important;
        border-color: rgba(34, 197, 94, 0.3) !important;
        color: #4ade80 !important;
    }
    
    /* Cleaner headings */
    h1, h2, h3 { color: #d1fae5; font-weight: 600; }
    p, li { color: rgba(209, 250, 229, 0.75); line-height: 1.65; }
    
    /* Data tables */
    [data-testid="stDataFrame"] {
        border: 1px solid rgba(34, 197, 94, 0.08);
        border-radius: 8px;
    }
    
    /* Info/Warning boxes */
    .stAlert {
        border-radius: 10px;
    }
    </style>
    """, unsafe_allow_html=True)


# ─── Chart Theme ─────────────────────────────────────────────────────────────
CHART_TEMPLATE = {
    "layout": {
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": "rgba(10,31,10,0.6)",
        "font": {"color": "#86efac", "family": "Inter"},
        "xaxis": {
            "gridcolor": "rgba(34,197,94,0.1)",
            "zerolinecolor": "rgba(34,197,94,0.2)",
        },
        "yaxis": {
            "gridcolor": "rgba(34,197,94,0.1)",
            "zerolinecolor": "rgba(34,197,94,0.2)",
        },
    }
}

GREEN_PALETTE = [
    "#22c55e", "#16a34a", "#4ade80", "#86efac",
    "#10b981", "#34d399", "#059669", "#a7f3d0",
    "#15803d", "#bbf7d0",
]


def create_chart_layout(title: str, xaxis: str = "", yaxis: str = "") -> dict:
    """Create a standardized chart layout."""
    return {
        "title": {"text": title, "font": {"color": "#4ade80", "size": 15}},
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": "rgba(12,26,18,0.4)",
        "font": {"color": "rgba(134,239,172,0.7)", "family": "Inter", "size": 12},
        "xaxis": {
            "title": xaxis,
            "gridcolor": "rgba(34,197,94,0.06)",
            "zerolinecolor": "rgba(34,197,94,0.1)",
        },
        "yaxis": {
            "title": yaxis,
            "gridcolor": "rgba(34,197,94,0.06)",
            "zerolinecolor": "rgba(34,197,94,0.1)",
        },
        "legend": {"font": {"color": "rgba(134,239,172,0.7)"}},
        "margin": {"t": 50, "b": 50, "l": 55, "r": 25},
    }


# ─── Initialize Session State ───────────────────────────────────────────────
def initialize_session():
    """Initialize all session state variables."""
    if "initialized" not in st.session_state:
        from src.energyplus.simulator import EnergyPlusSimulator
        from src.energyplus.sensors import VirtualSensorArray
        from src.llm.groq_client import GroqClient
        from src.tools.registry import ToolRegistry
        from src.tools.building_tools import register_all_tools
        from src.controller.building_controller import BuildingController
        from src.agents.optimizer import OptimizationAgent
        from src.utils.reports import ReportGenerator
        
        # Create instances
        simulator = EnergyPlusSimulator()
        sensors = VirtualSensorArray()
        llm_client = GroqClient()
        tool_registry = ToolRegistry()
        controller = BuildingController(simulator)
        
        register_all_tools(tool_registry, simulator)
        
        agent = OptimizationAgent(
            simulator=simulator,
            sensors=sensors,
            llm_client=llm_client,
            tool_registry=tool_registry,
            controller=controller,
        )
        
        report_gen = ReportGenerator()
        
        # Store in session
        st.session_state.simulator = simulator
        st.session_state.sensors = sensors
        st.session_state.llm_client = llm_client
        st.session_state.tool_registry = tool_registry
        st.session_state.controller = controller
        st.session_state.agent = agent
        st.session_state.report_gen = report_gen
        
        st.session_state.baseline_run = False
        st.session_state.optimized_run = False
        st.session_state.optimization_cycles = []
        st.session_state.ai_responses = []
        
        st.session_state.initialized = True
        logger.info("Dashboard session initialized")


# ─── Sidebar ─────────────────────────────────────────────────────────────────
def render_sidebar():
    """Render the sidebar navigation."""
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; padding: 16px 0;">
            <h2 style="color: #22c55e; margin: 0;">🏢 Eco-Loop</h2>
            <p style="color: #86efac; font-size: 0.85em; margin: 4px 0 0 0;">Building Agents v1.0</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.divider()
        
        page = st.radio(
            "Navigation",
            [
                "🏠 Dashboard",
                "⚡ Live Simulation",
                "📡 Sensors",
                "🤖 AI Reasoning",
                "🔄 Optimization Loop",
                "💰 Energy Savings",
                "🌱 Carbon Tracker",
                "📊 Reports",
            ],
            label_visibility="collapsed",
        )
        
        st.divider()
        
        # System status
        config_status = validate_config()
        
        st.markdown("### ⚙️ System Status")
        
        ep_status = "🟢 Found" if config_status["energyplus_found"] else "🟡 Synthetic Mode"
        groq_status = "🟢 Connected" if config_status["groq_api_key"] else "🟡 Fallback Mode"
        
        st.markdown(f"**EnergyPlus:** {ep_status}")
        st.markdown(f"**Groq LLM:** {groq_status}")
        st.markdown(f"**Model:** `{config_status['groq_model']}`")
        
        if st.session_state.get("baseline_run"):
            st.markdown("**Baseline:** 🟢 Complete")
        
        if st.session_state.get("optimized_run"):
            st.markdown("**Optimized:** 🟢 Complete")
        
        return page


# ─── Page: Dashboard ─────────────────────────────────────────────────────────
def page_dashboard():
    """Main dashboard overview page."""
    st.markdown("""
    <div class="main-header">
        <h1>🏢 Eco-Loop Building Agents</h1>
        <p>Autonomous Closed-Loop Building Optimization System</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Quick actions
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("▶️ Run Baseline Simulation", width="stretch"):
            with st.spinner("Running baseline simulation..."):
                sim = st.session_state.simulator
                result = sim.run_simulation(tag="baseline")
                
                state = sim.get_current_state()
                st.session_state.sensors.update_state(state)
                
                st.session_state.agent.baseline_summary = sim.get_summary()
                st.session_state.baseline_run = True
                
                st.success(f"✅ Baseline simulation complete — {result.get('rows_parsed', 0)} data points")
                st.rerun()
    
    with col2:
        if st.button("🤖 Run AI Optimization", width="stretch"):
            if not st.session_state.get("baseline_run"):
                st.warning("⚠️ Run baseline simulation first")
            else:
                with st.spinner("Running AI optimization cycle..."):
                    agent = st.session_state.agent
                    cycle_result = agent.run_single_cycle()
                    
                    st.session_state.optimization_cycles.append(cycle_result)
                    st.session_state.optimized_run = True
                    
                    # Store AI response
                    reasoning = cycle_result.get("phases", {}).get("reason", {})
                    if reasoning:
                        st.session_state.ai_responses.append(reasoning)
                    
                    st.success("✅ Optimization cycle complete!")
                    st.rerun()
    
    with col3:
        if st.button("📊 Generate Reports", width="stretch"):
            if not st.session_state.get("optimized_run"):
                st.warning("⚠️ Run optimization first")
            else:
                with st.spinner("Generating reports..."):
                    agent = st.session_state.agent
                    reports = st.session_state.report_gen.generate_all(
                        baseline_summary=agent.baseline_summary or {},
                        optimized_summary=agent.optimized_summary or {},
                        ai_recommendations=agent.get_latest_cycle().get("phases", {}).get("reason", {}).get("llm_response", {}),
                        cycle_history=agent.get_all_cycles(),
                    )
                    st.success(f"✅ Generated {len(reports)} reports!")
    
    st.divider()
    
    # Key metrics
    if st.session_state.get("baseline_run"):
        sim = st.session_state.simulator
        summary = sim.get_summary()
        agent = st.session_state.agent
        
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.metric(
                "🌡️ Zone Temp",
                f"{summary.get('avg_zone_temperature_c', 'N/A')}°C",
                delta=f"{summary.get('avg_pmv', 0):.2f} PMV",
            )
        
        with col2:
            st.metric(
                "⚡ Total Energy",
                f"{summary.get('total_electricity_kwh', 'N/A')} kWh",
                delta=f"-{agent.total_energy_saved_pct:.1f}%" if agent.total_energy_saved_pct > 0 else None,
            )
        
        with col3:
            st.metric(
                "🌱 Carbon",
                f"{summary.get('total_carbon_kg', 'N/A')} kg",
                delta=f"-{agent.total_carbon_saved_pct:.1f}%" if agent.total_carbon_saved_pct > 0 else None,
            )
        
        with col4:
            st.metric(
                "😊 Comfort",
                f"{summary.get('comfort_hours_pct', 'N/A')}%",
            )
        
        with col5:
            st.metric(
                "🔄 Cycles",
                f"{agent.loop_count}",
            )
        
        st.divider()
        
        # Main charts
        df = sim.get_results()
        if df is not None:
            col1, col2 = st.columns(2)
            
            with col1:
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=df["hour"], y=df["zone_temperature_c"],
                    name="Zone Temp", line={"color": "#22c55e", "width": 2},
                    fill="tozeroy", fillcolor="rgba(34,197,94,0.1)",
                ))
                fig.add_trace(go.Scatter(
                    x=df["hour"], y=df["outdoor_temperature_c"],
                    name="Outdoor Temp", line={"color": "#f97316", "width": 2, "dash": "dash"},
                ))
                fig.add_trace(go.Scatter(
                    x=df["hour"], y=df["setpoint_temperature_c"],
                    name="Setpoint", line={"color": "#3b82f6", "width": 1, "dash": "dot"},
                ))
                fig.update_layout(**create_chart_layout("🌡️ Temperature Profile", "Hour", "Temperature (°C)"))
                st.plotly_chart(fig, width="stretch")
            
            with col2:
                fig = go.Figure()
                fig.add_trace(go.Bar(
                    x=df["hour"], y=df["total_electricity_kwh"],
                    name="Total", marker_color="#22c55e",
                    opacity=0.7,
                ))
                fig.add_trace(go.Scatter(
                    x=df["hour"], y=df["hvac_energy_kwh"],
                    name="HVAC", line={"color": "#f59e0b", "width": 2},
                ))
                fig.update_layout(**create_chart_layout("⚡ Energy Consumption", "Hour", "Energy (kWh)"))
                st.plotly_chart(fig, width="stretch")
    else:
        st.info("👈 Click **Run Baseline Simulation** to get started!")
        
        st.markdown("""
        ### 🚀 Getting Started
        
        1. **Run Baseline** — Execute the initial building simulation
        2. **AI Optimization** — Let the AI agent analyze and optimize
        3. **View Results** — Explore charts, savings, and reports
        
        The system automatically handles everything in a closed-loop:
        
        `EnergyPlus → Sensors → AI → Optimization → Controller → EnergyPlus`
        """)


# ─── Page: Live Simulation ──────────────────────────────────────────────────
def page_simulation():
    """Live simulation view with detailed building data."""
    st.markdown("## ⚡ Live Simulation Data")
    
    sim = st.session_state.simulator
    df = sim.get_results()
    
    if df is None:
        st.warning("No simulation data available. Run a simulation from the Dashboard.")
        return
    
    # Simulation info
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Data Points", len(df))
    with col2:
        st.metric("Simulation Runs", sim.run_count)
    with col3:
        st.metric("Last Run", sim.last_run_time.strftime("%H:%M:%S") if sim.last_run_time else "N/A")
    
    st.divider()
    
    # Detailed charts
    tab1, tab2, tab3, tab4 = st.tabs(["Temperature", "Energy", "Comfort", "HVAC"])
    
    with tab1:
        fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1,
                           subplot_titles=("Temperature", "Humidity"))
        
        fig.add_trace(go.Scatter(x=df["hour"], y=df["zone_temperature_c"],
                                name="Zone Temp", line={"color": "#22c55e"}), row=1, col=1)
        fig.add_trace(go.Scatter(x=df["hour"], y=df["outdoor_temperature_c"],
                                name="Outdoor", line={"color": "#f97316", "dash": "dash"}), row=1, col=1)
        fig.add_trace(go.Scatter(x=df["hour"], y=df["relative_humidity_pct"],
                                name="Humidity", line={"color": "#3b82f6"}), row=2, col=1)
        
        fig.update_layout(**create_chart_layout("Temperature & Humidity"))
        fig.update_layout(height=500)
        st.plotly_chart(fig, width="stretch")
    
    with tab2:
        fig = make_subplots(rows=1, cols=2, subplot_titles=("Energy Breakdown", "Cumulative"))
        
        fig.add_trace(go.Bar(x=df["hour"], y=df["hvac_energy_kwh"],
                           name="HVAC", marker_color="#22c55e"), row=1, col=1)
        fig.add_trace(go.Bar(x=df["hour"], y=df["lighting_kwh"],
                           name="Lighting", marker_color="#f59e0b"), row=1, col=1)
        fig.add_trace(go.Bar(x=df["hour"], y=df["equipment_kwh"],
                           name="Equipment", marker_color="#8b5cf6"), row=1, col=1)
        
        fig.add_trace(go.Scatter(x=df["hour"], y=df["total_electricity_kwh"].cumsum(),
                                name="Cumulative", line={"color": "#22c55e", "width": 3},
                                fill="tozeroy", fillcolor="rgba(34,197,94,0.1)"), row=1, col=2)
        
        fig.update_layout(**create_chart_layout("Energy Analysis"))
        fig.update_layout(height=400, barmode="stack")
        st.plotly_chart(fig, width="stretch")
    
    with tab3:
        col1, col2 = st.columns(2)
        
        with col1:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df["hour"], y=df["pmv"],
                name="PMV", line={"color": "#22c55e", "width": 2},
                fill="tozeroy", fillcolor="rgba(34,197,94,0.1)",
            ))
            fig.add_hline(y=0.5, line_dash="dash", line_color="rgba(250,204,21,0.5)")
            fig.add_hline(y=-0.5, line_dash="dash", line_color="rgba(250,204,21,0.5)")
            fig.update_layout(**create_chart_layout("PMV Comfort Index", "Hour", "PMV"))
            st.plotly_chart(fig, width="stretch")
        
        with col2:
            comfort_count = df["pmv"].between(-0.5, 0.5).sum()
            total = len(df)
            
            fig = go.Figure(go.Pie(
                labels=["Comfortable", "Uncomfortable"],
                values=[comfort_count, total - comfort_count],
                hole=0.6,
                marker_colors=["#22c55e", "#ef4444"],
            ))
            fig.update_layout(**create_chart_layout("Comfort Distribution"))
            st.plotly_chart(fig, width="stretch")
    
    with tab4:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df["hour"], y=df["cooling_load_w"],
            name="Cooling", line={"color": "#3b82f6", "width": 2},
            fill="tozeroy", fillcolor="rgba(59,130,246,0.1)",
        ))
        fig.add_trace(go.Scatter(
            x=df["hour"], y=df["heating_load_w"],
            name="Heating", line={"color": "#ef4444", "width": 2},
            fill="tozeroy", fillcolor="rgba(239,68,68,0.1)",
        ))
        fig.update_layout(**create_chart_layout("HVAC Load Profile", "Hour", "Load (W)"))
        st.plotly_chart(fig, width="stretch")
    
    # Raw data
    with st.expander("📋 Raw Simulation Data"):
        st.dataframe(df, width="stretch", height=300)


# ─── Page: Sensors ───────────────────────────────────────────────────────────
def page_sensors():
    """Virtual sensor readings display."""
    st.markdown("## 📡 Virtual Sensor Array")
    
    sensors = st.session_state.sensors
    readings = sensors.read_all()
    comfort = sensors.get_comfort_status()
    
    # Sensor gauges
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=readings["zone_temperature_c"],
            title={"text": "Zone Temperature (°C)", "font": {"color": "#86efac"}},
            gauge={
                "axis": {"range": [15, 35], "tickcolor": "#86efac"},
                "bar": {"color": "#22c55e"},
                "bgcolor": "rgba(10,31,10,0.5)",
                "steps": [
                    {"range": [15, 20], "color": "rgba(59,130,246,0.3)"},
                    {"range": [20, 26], "color": "rgba(34,197,94,0.3)"},
                    {"range": [26, 35], "color": "rgba(239,68,68,0.3)"},
                ],
                "threshold": {"line": {"color": "white", "width": 2}, "thickness": 0.75, "value": readings["zone_temperature_c"]},
            },
        ))
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font={"color": "#86efac"}, height=250)
        st.plotly_chart(fig, width="stretch")
    
    with col2:
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=readings["relative_humidity_pct"],
            title={"text": "Humidity (%)", "font": {"color": "#86efac"}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": "#86efac"},
                "bar": {"color": "#3b82f6"},
                "bgcolor": "rgba(10,31,10,0.5)",
                "steps": [
                    {"range": [0, 30], "color": "rgba(250,204,21,0.3)"},
                    {"range": [30, 60], "color": "rgba(34,197,94,0.3)"},
                    {"range": [60, 100], "color": "rgba(239,68,68,0.3)"},
                ],
            },
        ))
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font={"color": "#86efac"}, height=250)
        st.plotly_chart(fig, width="stretch")
    
    with col3:
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=readings["pmv"],
            title={"text": "PMV Index", "font": {"color": "#86efac"}},
            number={"suffix": ""},
            gauge={
                "axis": {"range": [-3, 3], "tickcolor": "#86efac"},
                "bar": {"color": "#f59e0b"},
                "bgcolor": "rgba(10,31,10,0.5)",
                "steps": [
                    {"range": [-3, -0.5], "color": "rgba(59,130,246,0.3)"},
                    {"range": [-0.5, 0.5], "color": "rgba(34,197,94,0.3)"},
                    {"range": [0.5, 3], "color": "rgba(239,68,68,0.3)"},
                ],
            },
        ))
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font={"color": "#86efac"}, height=250)
        st.plotly_chart(fig, width="stretch")
    
    with col4:
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=readings["total_electricity_kwh"],
            title={"text": "Electricity (kWh)", "font": {"color": "#86efac"}},
            gauge={
                "axis": {"range": [0, 50], "tickcolor": "#86efac"},
                "bar": {"color": "#f97316"},
                "bgcolor": "rgba(10,31,10,0.5)",
            },
        ))
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font={"color": "#86efac"}, height=250)
        st.plotly_chart(fig, width="stretch")
    
    st.divider()
    
    # Comfort status
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 😊 Comfort Assessment")
        status_color = "#22c55e" if comfort["overall_comfortable"] else "#ef4444"
        status_text = "✅ Comfortable" if comfort["overall_comfortable"] else "⚠️ Needs Adjustment"
        
        st.markdown(f"""
        <div style="background: rgba(34,197,94,0.08); border: 1px solid {status_color}40; 
                    border-radius: 12px; padding: 20px;">
            <h3 style="color: {status_color}; margin: 0 0 12px 0;">{status_text}</h3>
            <p style="color: #86efac;">Temperature: {'✅' if comfort['temperature_ok'] else '❌'} {comfort['temperature_c']:.1f}°C</p>
            <p style="color: #86efac;">Humidity: {'✅' if comfort['humidity_ok'] else '❌'} {comfort['humidity_pct']:.1f}%</p>
            <p style="color: #86efac;">PMV: {'✅' if comfort['pmv_ok'] else '❌'} {comfort['pmv']:.3f}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("### 📊 All Sensor Readings")
        sensor_df = pd.DataFrame([
            {"Sensor": k.replace("_", " ").title(), "Value": f"{v:.3f}"}
            for k, v in readings.items()
        ])
        st.dataframe(sensor_df, width="stretch", hide_index=True)


# ─── Page: AI Reasoning ─────────────────────────────────────────────────────
def page_ai_reasoning():
    """AI agent reasoning and decision visualization."""
    st.markdown("## 🤖 AI Reasoning Engine")
    
    agent = st.session_state.agent
    llm = st.session_state.llm_client
    
    # LLM Status
    stats = llm.get_stats()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Calls", stats["total_calls"])
    with col2:
        st.metric("Tokens Used", f"{stats['total_tokens']:,}")
    with col3:
        st.metric("Model", stats["model"].split("/")[-1][:20])
    with col4:
        st.metric("API Status", "🟢 Active" if stats["api_available"] else "🟡 Fallback")
    
    st.divider()
    
    # Latest AI reasoning
    latest_cycle = agent.get_latest_cycle()
    
    if latest_cycle:
        reasoning_phase = latest_cycle.get("phases", {}).get("reason", {})
        llm_response = reasoning_phase.get("llm_response", {})
        
        if llm_response:
            analysis = llm_response.get("analysis", {})
            recommendations = llm_response.get("recommendations", {})
            expected_savings = llm_response.get("expected_savings", {})
            
            st.markdown("### 🔍 Latest Analysis")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"""
                <div class="phase-indicator">
                    <strong>State Summary:</strong> {analysis.get('current_state_summary', 'N/A')}<br>
                    <strong>Comfort:</strong> {analysis.get('comfort_assessment', 'N/A')}<br>
                    <strong>Efficiency:</strong> {analysis.get('energy_efficiency_rating', 'N/A')}
                </div>
                """, unsafe_allow_html=True)
                
                issues = analysis.get("issues_detected", [])
                if issues:
                    st.markdown("**Issues Detected:**")
                    for issue in issues:
                        st.markdown(f"- ⚠️ {issue}")
            
            with col2:
                st.markdown("**🔧 Recommendations:**")
                for key, value in recommendations.items():
                    display_key = key.replace("_", " ").title()
                    if isinstance(value, bool):
                        icon = "✅" if value else "❌"
                        st.markdown(f"- {display_key}: {icon}")
                    else:
                        st.markdown(f"- {display_key}: **{value}**")
            
            st.divider()
            
            # AI reasoning text
            st.markdown("### 💡 AI Reasoning")
            st.info(llm_response.get("reasoning", "No reasoning available"))
            
            # Expected savings
            st.markdown("### 📈 Expected Impact")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Energy Reduction", f"{expected_savings.get('energy_reduction_pct', 0)}%")
            with col2:
                st.metric("Carbon Reduction", f"{expected_savings.get('carbon_reduction_pct', 0)}%")
            with col3:
                st.metric("Comfort Impact", expected_savings.get("comfort_impact", "N/A"))
    else:
        st.info("Run an optimization cycle from the Dashboard to see AI reasoning.")
    
    # Call history
    if stats["history"]:
        with st.expander("📜 LLM Call History"):
            hist_df = pd.DataFrame(stats["history"])
            st.dataframe(hist_df, width="stretch", hide_index=True)


# ─── Page: Optimization Loop ────────────────────────────────────────────────
def page_optimization():
    """Closed-loop optimization visualization."""
    st.markdown("## 🔄 Closed-Loop Optimization")
    
    agent = st.session_state.agent
    
    # Loop diagram
    st.markdown("""
    <div style="background: rgba(34,197,94,0.05); border: 1px solid rgba(34,197,94,0.2); 
                border-radius: 12px; padding: 24px; text-align: center;">
        <p style="color: #22c55e; font-size: 1.2em; font-weight: 600;">
            🏭 EnergyPlus → 📡 Sensors → 🤖 AI Agent → 🔧 Optimizer → 🎮 Controller → 🏭 EnergyPlus
        </p>
        <p style="color: #86efac; font-size: 0.9em;">Autonomous Closed-Loop Cycle</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.divider()
    
    # Multi-cycle run
    col1, col2 = st.columns([2, 1])
    
    with col1:
        num_cycles = st.slider("Number of optimization cycles", 1, 10, 3)
    
    with col2:
        if st.button("🚀 Run Multi-Cycle Optimization", width="stretch"):
            if not st.session_state.get("baseline_run"):
                st.warning("⚠️ Run baseline simulation first from Dashboard")
            else:
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                for i in range(num_cycles):
                    status_text.text(f"Running cycle {i+1}/{num_cycles}...")
                    progress_bar.progress((i + 1) / num_cycles)
                    
                    cycle_result = agent.run_single_cycle()
                    st.session_state.optimization_cycles.append(cycle_result)
                
                st.session_state.optimized_run = True
                st.success(f"✅ Completed {num_cycles} optimization cycles!")
                st.rerun()
    
    st.divider()
    
    # Cycle history
    cycles = agent.get_all_cycles()
    
    if cycles:
        st.markdown("### 📊 Optimization History")
        
        # Extract metrics from cycles
        cycle_data = []
        for c in cycles:
            eval_phase = c.get("phases", {}).get("evaluate", {})
            cycle_data.append({
                "Cycle": c.get("cycle_number", 0),
                "Energy Saved (%)": eval_phase.get("energy_savings_pct", 0),
                "Carbon Saved (%)": eval_phase.get("carbon_savings_pct", 0),
                "Comfort Maintained": "✅" if eval_phase.get("comfort_maintained", False) else "⚠️",
                "Duration (s)": c.get("elapsed_seconds", 0),
            })
        
        cycle_df = pd.DataFrame(cycle_data)
        st.dataframe(cycle_df, width="stretch", hide_index=True)
        
        # Convergence chart
        if len(cycle_data) > 1:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=[d["Cycle"] for d in cycle_data],
                y=[d["Energy Saved (%)"] for d in cycle_data],
                name="Energy Savings",
                line={"color": "#22c55e", "width": 3},
                mode="lines+markers",
            ))
            fig.add_trace(go.Scatter(
                x=[d["Cycle"] for d in cycle_data],
                y=[d["Carbon Saved (%)"] for d in cycle_data],
                name="Carbon Savings",
                line={"color": "#3b82f6", "width": 3},
                mode="lines+markers",
            ))
            fig.update_layout(**create_chart_layout("Optimization Convergence", "Cycle", "Savings (%)"))
            st.plotly_chart(fig, width="stretch")
        
        # Phase timeline for latest cycle
        latest = cycles[-1]
        st.markdown("### 🔄 Latest Cycle Phases")
        
        phases = ["observe", "analyze", "reason", "plan", "act", "evaluate"]
        phase_icons = ["📡", "🔍", "🤖", "📋", "⚡", "✅"]
        
        cols = st.columns(6)
        for i, (phase, icon) in enumerate(zip(phases, phase_icons)):
            with cols[i]:
                phase_data = latest.get("phases", {}).get(phase, {})
                status = "✅" if phase_data else "⏳"
                st.markdown(f"""
                <div style="background: rgba(34,197,94,0.1); border: 1px solid rgba(34,197,94,0.3);
                           border-radius: 8px; padding: 12px; text-align: center;">
                    <div style="font-size: 1.5em;">{icon}</div>
                    <div style="color: #22c55e; font-weight: 600; font-size: 0.85em;">{phase.upper()}</div>
                    <div style="color: #86efac; font-size: 0.75em;">{status}</div>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("No optimization cycles run yet. Start from the Dashboard.")
    
    # Tool call log
    tool_log = st.session_state.tool_registry.get_call_log()
    if tool_log:
        with st.expander(f"🔧 Tool Call Log ({len(tool_log)} calls)"):
            log_df = pd.DataFrame(tool_log)
            st.dataframe(log_df, width="stretch", hide_index=True)


# ─── Page: Energy Savings ───────────────────────────────────────────────────
def page_energy_savings():
    """Energy savings comparison and analysis."""
    st.markdown("## 💰 Energy Savings Analysis")
    
    agent = st.session_state.agent
    sim = st.session_state.simulator
    
    baseline = agent.baseline_summary
    optimized = agent.optimized_summary
    
    if not baseline or not optimized:
        st.warning("⚠️ Run both baseline and optimization to see savings comparison.")
        
        if not st.session_state.get("baseline_run"):
            if st.button("▶️ Run Baseline + Optimization"):
                with st.spinner("Running baseline..."):
                    result = sim.run_simulation(tag="baseline")
                    state = sim.get_current_state()
                    st.session_state.sensors.update_state(state)
                    agent.baseline_summary = sim.get_summary()
                    st.session_state.baseline_run = True
                
                with st.spinner("Running optimization..."):
                    cycle_result = agent.run_single_cycle()
                    st.session_state.optimization_cycles.append(cycle_result)
                    st.session_state.optimized_run = True
                
                st.success("✅ Complete!")
                st.rerun()
        return
    
    # Calculate savings
    b_energy = baseline.get("total_electricity_kwh", 1)
    o_energy = optimized.get("total_electricity_kwh", 1)
    energy_pct = round((1 - o_energy / max(b_energy, 0.01)) * 100, 2)
    energy_saved = round(b_energy - o_energy, 2)
    
    b_carbon = baseline.get("total_carbon_kg", 1)
    o_carbon = optimized.get("total_carbon_kg", 1)
    carbon_pct = round((1 - o_carbon / max(b_carbon, 0.01)) * 100, 2)
    
    b_peak = baseline.get("peak_electricity_kw", 1)
    o_peak = optimized.get("peak_electricity_kw", 1)
    peak_pct = round((1 - o_peak / max(b_peak, 0.01)) * 100, 2)
    
    # Big number metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{energy_pct}%</div>
            <div class="metric-label">Energy Reduction</div>
            <div class="metric-delta-positive">{energy_saved} kWh saved</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{carbon_pct}%</div>
            <div class="metric-label">Carbon Reduction</div>
            <div class="metric-delta-positive">{round(b_carbon - o_carbon, 2)} kgCO₂</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{peak_pct}%</div>
            <div class="metric-label">Peak Load Reduction</div>
            <div class="metric-delta-positive">{round(b_peak - o_peak, 2)} kW</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        comfort = optimized.get("comfort_hours_pct", 0)
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{comfort}%</div>
            <div class="metric-label">Comfort Score</div>
            <div class="metric-delta-positive">PMV within bounds</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.divider()
    
    # Comparison charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Bar comparison
        metrics = ["Electricity\n(kWh)", "Carbon\n(kgCO₂)", "Peak Load\n(kW)", "Cooling\n(kWh)", "Heating\n(kWh)"]
        baseline_vals = [
            b_energy, b_carbon, b_peak,
            baseline.get("total_cooling_kwh", 0),
            baseline.get("total_heating_kwh", 0),
        ]
        optimized_vals = [
            o_energy, o_carbon, o_peak,
            optimized.get("total_cooling_kwh", 0),
            optimized.get("total_heating_kwh", 0),
        ]
        
        fig = go.Figure()
        fig.add_trace(go.Bar(name="Baseline", x=metrics, y=baseline_vals,
                           marker_color="#ef4444", opacity=0.7))
        fig.add_trace(go.Bar(name="Optimized", x=metrics, y=optimized_vals,
                           marker_color="#22c55e", opacity=0.9))
        fig.update_layout(**create_chart_layout("Baseline vs Optimized Comparison"))
        fig.update_layout(barmode="group")
        st.plotly_chart(fig, width="stretch")
    
    with col2:
        # Savings breakdown pie
        savings_data = {
            "HVAC Savings": abs(baseline.get("total_cooling_kwh", 0) - optimized.get("total_cooling_kwh", 0)),
            "Heating Savings": abs(baseline.get("total_heating_kwh", 0) - optimized.get("total_heating_kwh", 0)),
            "Other Savings": max(0, energy_saved - abs(baseline.get("total_cooling_kwh", 0) - optimized.get("total_cooling_kwh", 0))),
        }
        
        fig = go.Figure(go.Pie(
            labels=list(savings_data.keys()),
            values=list(savings_data.values()),
            hole=0.5,
            marker_colors=["#22c55e", "#16a34a", "#4ade80"],
        ))
        fig.update_layout(**create_chart_layout("Energy Savings Breakdown"))
        st.plotly_chart(fig, width="stretch")
    
    # Detailed comparison table
    st.markdown("### 📊 Detailed Comparison")
    
    comp_data = []
    for key in baseline:
        if key in optimized and isinstance(baseline[key], (int, float)):
            b_val = baseline[key]
            o_val = optimized[key]
            try:
                change = round((o_val - b_val) / max(abs(b_val), 0.01) * 100, 2)
            except (ZeroDivisionError, TypeError):
                change = 0
            
            comp_data.append({
                "Metric": key.replace("_", " ").title(),
                "Baseline": round(b_val, 3),
                "Optimized": round(o_val, 3),
                "Change (%)": change,
                "Status": "✅ Improved" if change < 0 else ("⚠️ Increased" if change > 0 else "➡️ Unchanged"),
            })
    
    if comp_data:
        comp_df = pd.DataFrame(comp_data)
        st.dataframe(comp_df, width="stretch", hide_index=True)


# ─── Page: Carbon Tracker ───────────────────────────────────────────────────
def page_carbon():
    """Carbon emissions tracking and reduction analysis."""
    st.markdown("## 🌱 Carbon Emissions Tracker")
    
    sim = st.session_state.simulator
    df = sim.get_results()
    agent = st.session_state.agent
    
    if df is None:
        st.warning("Run a simulation first to see carbon data.")
        return
    
    # Carbon metrics
    total_carbon = df["carbon_kg"].sum()
    avg_carbon = df["carbon_kg"].mean()
    peak_carbon = df["carbon_kg"].max()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Carbon", f"{total_carbon:.2f} kgCO₂")
    with col2:
        st.metric("Average Rate", f"{avg_carbon:.4f} kgCO₂/step")
    with col3:
        st.metric("Peak Rate", f"{peak_carbon:.4f} kgCO₂/step")
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df["hour"], y=df["carbon_kg"],
            name="Carbon Emissions",
            line={"color": "#22c55e", "width": 2},
            fill="tozeroy", fillcolor="rgba(34,197,94,0.15)",
        ))
        fig.update_layout(**create_chart_layout("🌱 Carbon Emissions Over Time", "Hour", "Carbon (kgCO₂)"))
        st.plotly_chart(fig, width="stretch")
    
    with col2:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df["hour"], y=df["carbon_kg"].cumsum(),
            name="Cumulative Carbon",
            line={"color": "#16a34a", "width": 3},
            fill="tozeroy", fillcolor="rgba(22,163,74,0.1)",
        ))
        fig.update_layout(**create_chart_layout("📈 Cumulative Carbon Footprint", "Hour", "Total Carbon (kgCO₂)"))
        st.plotly_chart(fig, width="stretch")
    
    # Carbon intensity by hour
    if "occupancy_fraction" in df.columns:
        fig = go.Figure()
        carbon_intensity = df["carbon_kg"] / df["total_electricity_kwh"].clip(lower=0.001)
        fig.add_trace(go.Bar(
            x=df["hour"], y=carbon_intensity,
            name="Carbon Intensity",
            marker_color="#22c55e",
            opacity=0.7,
        ))
        fig.update_layout(**create_chart_layout("Carbon Intensity (kgCO₂/kWh)", "Hour", "Intensity"))
        st.plotly_chart(fig, width="stretch")


# ─── Page: Reports ───────────────────────────────────────────────────────────
def page_reports():
    """Report generation and download page."""
    st.markdown("## 📊 Reports & Analytics")
    
    agent = st.session_state.agent
    report_gen = st.session_state.report_gen
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📝 Generate Markdown Report", width="stretch"):
            if agent.baseline_summary and agent.optimized_summary:
                latest = agent.get_latest_cycle() or {}
                llm_resp = latest.get("phases", {}).get("reason", {}).get("llm_response", {})
                path = report_gen.generate_markdown(
                    agent.baseline_summary, agent.optimized_summary,
                    llm_resp, agent.get_all_cycles(),
                )
                st.success(f"✅ Report saved: {path}")
            else:
                st.warning("Run baseline and optimization first")
    
    with col2:
        if st.button("📊 Generate CSV Data", width="stretch"):
            if agent.baseline_summary and agent.optimized_summary:
                path = report_gen.generate_csv(agent.baseline_summary, agent.optimized_summary)
                st.success(f"✅ Data saved: {path}")
            else:
                st.warning("Run baseline and optimization first")
    
    with col3:
        if st.button("📑 Generate PDF Report", width="stretch"):
            if agent.baseline_summary and agent.optimized_summary:
                latest = agent.get_latest_cycle() or {}
                llm_resp = latest.get("phases", {}).get("reason", {}).get("llm_response", {})
                path = report_gen.generate_pdf(
                    agent.baseline_summary, agent.optimized_summary, llm_resp,
                )
                if path:
                    st.success(f"✅ PDF saved: {path}")
                else:
                    st.warning("PDF generation requires fpdf2 package")
            else:
                st.warning("Run baseline and optimization first")
    
    st.divider()
    
    # Show generated reports
    if report_gen.generated_reports:
        st.markdown("### 📁 Generated Reports")
        for rpt in report_gen.generated_reports:
            filename = Path(rpt).name
            st.markdown(f"- 📄 `{filename}`")
            
            if rpt.endswith(".md"):
                with st.expander(f"Preview: {filename}"):
                    try:
                        with open(rpt, "r", encoding="utf-8") as f:
                            st.markdown(f.read())
                    except Exception as e:
                        st.error(f"Error reading: {e}")
    
    # System metrics
    st.divider()
    st.markdown("### ⚙️ System Metrics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Agent Status**")
        status = agent.get_status()
        status_df = pd.DataFrame([
            {"Parameter": k.replace("_", " ").title(), "Value": str(v)}
            for k, v in status.items()
        ])
        st.dataframe(status_df, width="stretch", hide_index=True)
    
    with col2:
        st.markdown("**Registered Tools**")
        tools = st.session_state.tool_registry.list_tools()
        tools_df = pd.DataFrame(tools)
        st.dataframe(tools_df, width="stretch", hide_index=True)


# ─── Main App ────────────────────────────────────────────────────────────────
def main():
    """Main Streamlit application entry point."""
    inject_custom_css()
    initialize_session()
    
    page = render_sidebar()
    
    if "Dashboard" in page:
        page_dashboard()
    elif "Simulation" in page:
        page_simulation()
    elif "Sensors" in page:
        page_sensors()
    elif "AI Reasoning" in page:
        page_ai_reasoning()
    elif "Optimization" in page:
        page_optimization()
    elif "Energy Savings" in page:
        page_energy_savings()
    elif "Carbon" in page:
        page_carbon()
    elif "Reports" in page:
        page_reports()


if __name__ == "__main__":
    main()
