# 🏗️ System Architecture — Eco-Loop Building Agents

## Overview

Eco-Loop Building Agents implements an autonomous closed-loop building optimization system that integrates physics-based simulation with AI-powered reasoning.

---

## System Flow Diagram

```mermaid
flowchart TB
    subgraph Simulation["🏭 Simulation Engine"]
        EP[EnergyPlus]
        IDF[IDF Building Model]
        EPW[EPW Weather Data]
        IDF --> EP
        EPW --> EP
    end
    
    subgraph Sensors["📡 Sensor Layer"]
        ST[Temperature Sensor]
        SH[Humidity Sensor]
        SE[Energy Sensor]
        SP[PMV Sensor]
        SC[Carbon Sensor]
        SO[Occupancy Sensor]
    end
    
    subgraph AI["🤖 AI Engine"]
        LLM[Groq LLM - Llama 3.3 70B]
        AG[Optimization Agent]
        RE[Reasoning Engine]
        AG --> RE
        RE --> LLM
        LLM --> RE
    end
    
    subgraph Tools["🔧 MCP Tool Registry"]
        T1[read_simulation]
        T2[modify_thermostat]
        T3[adjust_hvac]
        T4[change_occupancy]
        T5[update_lighting]
        T6[generate_report]
    end
    
    subgraph Controller["🎮 Building Controller"]
        VAL[Safety Validator]
        APL[Action Applier]
        VAL --> APL
    end
    
    subgraph Dashboard["📊 Streamlit Dashboard"]
        D1[Real-time Charts]
        D2[Sensor Gauges]
        D3[AI Reasoning View]
        D4[Energy Savings]
        D5[Reports]
    end
    
    EP --> Sensors
    Sensors --> AG
    AG --> Tools
    Tools --> Controller
    Controller --> EP
    
    EP --> Dashboard
    AG --> Dashboard
    Tools --> Dashboard
```

---

## Closed-Loop Sequence Diagram

```mermaid
sequenceDiagram
    participant EP as EnergyPlus
    participant SN as Sensors
    participant AG as AI Agent
    participant LLM as Groq LLM
    participant TR as Tool Registry
    participant CT as Controller
    
    Note over EP,CT: Initialization Phase
    EP->>EP: Run Baseline Simulation
    EP->>SN: Publish Building State
    
    Note over EP,CT: Optimization Loop
    loop Every Optimization Cycle
        SN->>AG: Phase 1: OBSERVE<br/>Read sensor data
        AG->>AG: Phase 2: ANALYZE<br/>Process & contextualize
        AG->>LLM: Phase 3: REASON<br/>Send building state
        LLM->>AG: Return JSON recommendations
        AG->>AG: Phase 4: PLAN<br/>Create action plan
        AG->>TR: Phase 5: ACT<br/>Execute tools
        TR->>CT: Forward validated actions
        CT->>CT: Validate safety constraints
        CT->>EP: Update parameters
        EP->>EP: Run optimized simulation
        EP->>SN: Publish new state
        SN->>AG: Phase 6: EVALUATE<br/>Assess results
    end
    
    Note over EP,CT: Report Generation
    AG->>TR: generate_report
    TR->>TR: Create MD/CSV/PDF
```

---

## Agent Decision Flow

```mermaid
flowchart LR
    subgraph Observe
        O1[Read Temperature]
        O2[Read Humidity]
        O3[Read Energy]
        O4[Read PMV]
        O5[Read HVAC]
        O6[Read Carbon]
    end
    
    subgraph Analyze
        A1[Calculate Differentials]
        A2[Check Comfort Bounds]
        A3[Identify Anomalies]
        A4[Find Opportunities]
    end
    
    subgraph Reason
        R1[Format Building State]
        R2[Send to Groq LLM]
        R3[Parse JSON Response]
    end
    
    subgraph Plan
        P1[Thermostat Adjustment]
        P2[HVAC Mode Change]
        P3[Lighting Optimization]
        P4[Schedule Update]
    end
    
    subgraph Act
        AC1[Call MCP Tools]
        AC2[Validate Actions]
        AC3[Apply Changes]
        AC4[Re-run Simulation]
    end
    
    subgraph Evaluate
        E1[Compare with Baseline]
        E2[Calculate Savings]
        E3[Check Comfort]
        E4[Log Results]
    end
    
    Observe --> Analyze --> Reason --> Plan --> Act --> Evaluate
    Evaluate -.->|Loop| Observe
```

---

## Data Flow Diagram

```mermaid
flowchart TD
    IDF["IDF File<br/>(Building Model)"] --> SIM["EnergyPlus<br/>Simulator"]
    EPW["EPW File<br/>(Weather Data)"] --> SIM
    
    SIM --> |"Simulation Output<br/>(DataFrame)"| SENS["Virtual Sensors"]
    
    SENS --> |"Sensor Readings<br/>(Dict)"| AGENT["Optimization<br/>Agent"]
    
    AGENT --> |"Building State<br/>(JSON)"| GROQ["Groq LLM"]
    
    GROQ --> |"Recommendations<br/>(Structured JSON)"| AGENT
    
    AGENT --> |"Action Plan"| TOOLS["MCP Tools"]
    
    TOOLS --> |"Tool Results"| CTRL["Controller"]
    
    CTRL --> |"Validated Params"| SIM
    
    AGENT --> |"Cycle Data"| RPT["Report Generator"]
    RPT --> MD["Markdown Report"]
    RPT --> CSV["CSV Data"]
    RPT --> PDF["PDF Report"]
    
    AGENT --> |"Real-time Data"| DASH["Dashboard"]
    
    style SIM fill:#16a34a,color:#fff
    style GROQ fill:#f59e0b,color:#fff
    style AGENT fill:#3b82f6,color:#fff
    style DASH fill:#8b5cf6,color:#fff
```

---

## Component Responsibilities

### EnergyPlus Simulator
- Executes building energy simulations
- Supports real IDF/EPW files and synthetic data
- Auto-detects EnergyPlus installation
- Outputs structured DataFrames

### Virtual Sensor Layer
- Provides clean accessor functions (read_temperature(), read_humidity(), etc.)
- Maintains sensor reading history
- Evaluates comfort status

### Groq LLM Client
- Connects to Groq API with Llama 3.3 70B
- Sends building state, receives structured JSON
- Includes rule-based fallback when API unavailable
- Tracks usage statistics

### MCP Tool Registry
- Registers tools with metadata and schemas
- Independent tool execution with logging
- Provides tool schemas for LLM function calling

### Building Controller
- Validates all AI recommendations against safety constraints
- Applies validated changes
- Triggers re-simulation
- Maintains change history

### Optimization Agent
- Orchestrates the 6-phase closed loop
- Tracks optimization convergence
- Compares baseline vs. optimized metrics
- Supports continuous and single-cycle modes

---

## Design Decisions

| Decision | Rationale |
|----------|-----------|
| Synthetic data fallback | Enables demonstration without EnergyPlus installation |
| Rule-based LLM fallback | Ensures system works even without API connectivity |
| MCP-style tools | Modular, testable, and independently callable |
| Safety validation layer | Prevents AI from setting dangerous parameters |
| Structured JSON output | Ensures consistent, parseable LLM responses |
| Streamlit over Flask | Faster development, built-in chart support |
| Green-themed UI | Reflects sustainability focus |
