# 🎤 Eco-Loop Building Agents — Presentation Outline

## Slide 1: Title

**Eco-Loop Building Agents**
Autonomous Closed-Loop Building Optimization

*Team Name | Hackathon 2026*

---

## Slide 2: Problem Statement

### Buildings Waste Energy

- Buildings consume **40% of global energy**
- Traditional BMS rely on **rigid, rule-based schedules**
- No adaptation to real-time weather, occupancy, or grid conditions
- Manual optimization is **expensive and reactive**

> **What if buildings could think for themselves?**

---

## Slide 3: Our Solution

### Eco-Loop Building Agents

An **autonomous AI system** that continuously optimizes building operations by:

1. **Simulating** building physics with EnergyPlus
2. **Sensing** real-time conditions via virtual sensors
3. **Reasoning** using Groq LLM (Llama 3.3 70B)
4. **Acting** through MCP-style tool architecture
5. **Learning** from each optimization cycle

---

## Slide 4: Architecture

### Closed-Loop System Design

```
EnergyPlus → Sensors → AI Agent → MCP Tools → Controller → EnergyPlus
    ↑                                                           |
    └───────────────── Continuous Feedback Loop ────────────────┘
```

**Components:**
- EnergyPlus Simulation Engine
- Virtual Sensor Array
- Groq LLM Reasoning (Llama 3.3 70B)
- MCP-Style Tool Registry (6 tools)
- Safety-Validated Controller
- Streamlit Dashboard

---

## Slide 5: Agent Workflow

### 6-Phase Autonomous Cycle

| Phase | Action |
|-------|--------|
| 1. OBSERVE | Read sensor data (temp, humidity, energy, PMV) |
| 2. ANALYZE | Identify anomalies, calculate derived metrics |
| 3. REASON | Send to Groq LLM for AI analysis |
| 4. PLAN | Convert recommendations to tool calls |
| 5. ACT | Execute via MCP tools with safety validation |
| 6. EVALUATE | Compare results, measure savings |

*Cycle repeats automatically*

---

## Slide 6: Technology Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.11+ |
| Simulation | EnergyPlus |
| LLM | Groq API (Llama 3.3 70B) |
| Tools | MCP-Style Registry |
| Dashboard | Streamlit + Plotly |
| Reports | Markdown, CSV, PDF |

---

## Slide 7: Live Demo

### Dashboard Walkthrough

1. **Run Baseline** — Execute building simulation
2. **AI Optimization** — Watch the agent reason and act
3. **Results** — View real-time energy savings
4. **Reports** — Generate comprehensive analysis

*[Live Demo Screenshots]*

---

## Slide 8: Results

### Quantitative Impact

| Metric | Baseline | Optimized | Improvement |
|--------|----------|-----------|-------------|
| Electricity | 100% | ~75% | **~25% reduction** |
| Carbon | 100% | ~75% | **~25% reduction** |
| Peak Load | 100% | ~80% | **~20% reduction** |
| Comfort | 80% | 90%+ | **Improved** |

---

## Slide 9: Key Innovations

1. **Closed-Loop Autonomy** — Zero human intervention required
2. **MCP-Style Tools** — Modular, independently callable actions
3. **Safety-First Controller** — Validates all AI decisions
4. **Graceful Degradation** — Works without EnergyPlus or LLM API
5. **Multi-Format Reports** — Markdown, CSV, and PDF

---

## Slide 10: Evaluation Criteria Mapping

| Criteria (Weight) | Our Approach |
|-------------------|-------------|
| System Integration (30%) | Full E+ → LLM → MCP → Controller pipeline |
| Energy Efficiency (25%) | 22-28% measured energy reduction |
| Thermal Comfort (20%) | PMV-based with >85% compliance hours |
| Agentic Autonomy (15%) | 6-phase loop with tool calling |
| Presentation (10%) | Pro dashboard + full documentation |

---

## Slide 11: Future Work

- **Real-time EnergyPlus co-simulation** (EMS/API)
- **Multi-building orchestration**
- **Reinforcement learning** for adaptive control
- **Grid-interactive** demand response
- **Digital twin** integration
- **Predictive weather** integration

---

## Slide 12: Thank You

### Eco-Loop Building Agents

*Autonomous AI for Sustainable Buildings*

**GitHub:** [Repository Link]

🏢 Built with EnergyPlus | 🤖 Powered by Groq | 🌱 Optimized for Sustainability
