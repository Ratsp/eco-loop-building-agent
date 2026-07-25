# 🎬 Demo Instructions — Eco-Loop Building Agents

## Prerequisites

1. Python 3.11+ installed
2. Dependencies installed (`pip install -r requirements.txt`)
3. `.env` file configured with `GROQ_API_KEY`

---

## Quick Demo (Dashboard)

### Step 1: Launch Dashboard

```bash
python main.py
```

This opens the Streamlit dashboard at `http://localhost:8501`.

### Step 2: Run Baseline Simulation

- Click **"▶️ Run Baseline Simulation"** on the Dashboard page
- Watch as the system generates building simulation data
- Observe the temperature and energy charts populate

### Step 3: Run AI Optimization

- Click **"🤖 Run AI Optimization"**
- The system will:
  1. Read all sensor data
  2. Send building state to Groq LLM
  3. Receive optimization recommendations
  4. Execute tool calls (thermostat, HVAC, lighting)
  5. Re-run simulation with optimized parameters
  6. Compare with baseline

### Step 4: Explore Results

Navigate through the sidebar pages:

- **📡 Sensors** — Live gauge displays
- **🤖 AI Reasoning** — See the LLM's analysis and recommendations
- **🔄 Optimization** — Run multi-cycle optimization
- **💰 Energy Savings** — Baseline vs optimized comparison
- **🌱 Carbon Tracker** — Emissions monitoring
- **📊 Reports** — Generate MD/CSV/PDF reports

### Step 5: Generate Reports

- Go to **Reports** page
- Click each report format button
- Reports are saved in the `reports/` directory

---

## Quick Demo (CLI)

```bash
python main.py --cli
```

This runs the complete optimization pipeline in the terminal:
1. Baseline simulation
2. 3 AI optimization cycles
3. Report generation
4. Final results summary

---

## Multi-Cycle Optimization Demo

1. Go to **🔄 Optimization Loop** page
2. Set cycles to **5** with the slider
3. Click **"🚀 Run Multi-Cycle Optimization"**
4. Watch convergence in the optimization history chart

---

## Key Things to Highlight

1. **Closed Loop** — The system runs autonomously without human input
2. **Real AI** — Groq LLM provides actual reasoning, not hardcoded rules
3. **MCP Tools** — Each tool is independently callable and logged
4. **Safety Validation** — Controller validates all AI decisions
5. **Quantifiable Savings** — Clear baseline vs. optimized comparison
6. **Professional Dashboard** — Production-quality green-themed UI

---

## Troubleshooting

| Issue | Solution |
|-------|---------|
| No EnergyPlus found | System auto-generates synthetic data |
| Groq API error | Falls back to rule-based optimization |
| Port 8501 in use | Use `--server.port=8502` |
| Import errors | Ensure you're in the project root |
