"""
Eco-Loop Building Agents — Main Entry Point

Autonomous closed-loop building optimization system integrating
EnergyPlus simulation, Groq LLM reasoning, and MCP-style tool architecture.

Usage:
    Dashboard:  streamlit run main.py
    CLI Mode:   python main.py --cli
"""

import sys
import argparse
from pathlib import Path

# Ensure project root is in path
PROJECT_ROOT = Path(__file__).parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))

from config import setup_logging, validate_config

logger = setup_logging("main")


def run_cli():
    """
    Run the optimization pipeline in CLI mode.
    
    Executes baseline simulation, AI optimization, and report generation
    without the Streamlit dashboard.
    """
    from src.energyplus.simulator import EnergyPlusSimulator
    from src.energyplus.sensors import VirtualSensorArray
    from src.llm.groq_client import GroqClient
    from src.tools.registry import ToolRegistry
    from src.tools.building_tools import register_all_tools
    from src.controller.building_controller import BuildingController
    from src.agents.optimizer import OptimizationAgent
    from src.utils.reports import ReportGenerator

    print("\n" + "=" * 60)
    print("  🏢 Eco-Loop Building Agents")
    print("  Autonomous Building Optimization System")
    print("=" * 60 + "\n")

    # Validate configuration
    config = validate_config()
    print("📋 Configuration:")
    for key, value in config.items():
        print(f"   {key}: {value}")
    print()

    # Initialize components
    print("🔧 Initializing components...")
    simulator = EnergyPlusSimulator()
    sensors = VirtualSensorArray()
    llm_client = GroqClient()
    tool_registry = ToolRegistry()
    controller = BuildingController(simulator)
    report_gen = ReportGenerator()

    register_all_tools(tool_registry, simulator)

    agent = OptimizationAgent(
        simulator=simulator,
        sensors=sensors,
        llm_client=llm_client,
        tool_registry=tool_registry,
        controller=controller,
    )

    # Step 1: Run baseline simulation
    print("\n" + "─" * 50)
    print("📊 Step 1: Running Baseline Simulation")
    print("─" * 50)

    baseline_result = simulator.run_simulation(tag="baseline")
    print(f"   Status: {'✅ Success' if baseline_result['success'] else '❌ Failed'}")
    print(f"   Data points: {baseline_result.get('rows_parsed', 0)}")

    # Update sensors with baseline state
    state = simulator.get_current_state()
    sensors.update_state(state)

    # Store baseline summary
    baseline_summary = simulator.get_summary()
    agent.baseline_summary = baseline_summary

    print(f"\n   Baseline Summary:")
    print(f"   ├── Total Electricity: {baseline_summary.get('total_electricity_kwh', 'N/A')} kWh")
    print(f"   ├── Avg Temperature:   {baseline_summary.get('avg_zone_temperature_c', 'N/A')}°C")
    print(f"   ├── Avg PMV:           {baseline_summary.get('avg_pmv', 'N/A')}")
    print(f"   ├── Comfort Hours:     {baseline_summary.get('comfort_hours_pct', 'N/A')}%")
    print(f"   └── Total Carbon:      {baseline_summary.get('total_carbon_kg', 'N/A')} kgCO₂")

    # Step 2: Run AI optimization cycles
    print("\n" + "─" * 50)
    print("🤖 Step 2: Running AI Optimization Cycles")
    print("─" * 50)

    num_cycles = 3
    for i in range(num_cycles):
        print(f"\n   ── Cycle {i + 1}/{num_cycles} ──")
        cycle_result = agent.run_single_cycle()
        
        eval_data = cycle_result.get("phases", {}).get("evaluate", {})
        print(f"   Energy Saved:  {eval_data.get('energy_savings_pct', 0):.1f}%")
        print(f"   Carbon Saved:  {eval_data.get('carbon_savings_pct', 0):.1f}%")
        print(f"   Comfort:       {'✅ Maintained' if eval_data.get('comfort_maintained') else '⚠️ Adjusted'}")

    # Step 3: Generate reports
    print("\n" + "─" * 50)
    print("📑 Step 3: Generating Reports")
    print("─" * 50)

    latest_cycle = agent.get_latest_cycle() or {}
    llm_response = latest_cycle.get("phases", {}).get("reason", {}).get("llm_response", {})

    reports = report_gen.generate_all(
        baseline_summary=agent.baseline_summary or {},
        optimized_summary=agent.optimized_summary or {},
        ai_recommendations=llm_response,
        cycle_history=agent.get_all_cycles(),
    )

    for fmt, path in reports.items():
        print(f"   📄 {fmt}: {path}")

    # Final summary
    print("\n" + "=" * 60)
    print("  🏆 OPTIMIZATION RESULTS")
    print("=" * 60)
    
    optimized_summary = agent.optimized_summary or {}
    
    b_energy = baseline_summary.get("total_electricity_kwh", 1)
    o_energy = optimized_summary.get("total_electricity_kwh", 1)
    energy_pct = round((1 - o_energy / max(b_energy, 0.01)) * 100, 2)
    
    b_carbon = baseline_summary.get("total_carbon_kg", 1)
    o_carbon = optimized_summary.get("total_carbon_kg", 1)
    carbon_pct = round((1 - o_carbon / max(b_carbon, 0.01)) * 100, 2)

    print(f"\n   ⚡ Energy Reduction:   {energy_pct}%")
    print(f"   🌱 Carbon Reduction:   {carbon_pct}%")
    print(f"   😊 Comfort Score:      {optimized_summary.get('comfort_hours_pct', 'N/A')}%")
    print(f"   🔄 Optimization Cycles: {agent.loop_count}")
    print(f"   🤖 LLM Calls:          {llm_client.call_count}")
    print(f"   🔧 Tool Calls:         {len(tool_registry.get_call_log())}")
    
    print("\n" + "=" * 60)
    print("  ✅ Eco-Loop Building Agents — Complete")
    print("=" * 60 + "\n")

    return {
        "energy_savings_pct": energy_pct,
        "carbon_savings_pct": carbon_pct,
        "comfort_score": optimized_summary.get("comfort_hours_pct", 0),
        "cycles": agent.loop_count,
        "reports": reports,
    }



if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Eco-Loop Building Agents — Autonomous Building Optimization"
    )
    parser.add_argument(
        "--cli",
        action="store_true",
        help="Run in CLI mode (no dashboard)",
    )
    parser.add_argument(
        "--cycles",
        type=int,
        default=3,
        help="Number of optimization cycles (CLI mode)",
    )
    
    args = parser.parse_args()
    
    if args.cli:
        run_cli()

