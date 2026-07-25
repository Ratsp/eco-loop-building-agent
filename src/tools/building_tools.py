"""
Building Management Tools

Concrete tool implementations for the MCP-style tool registry.
Each tool performs a specific building management operation.
"""

import json
import os
from typing import Dict, Any, Optional
from datetime import datetime

import pandas as pd

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import setup_logging, REPORTS_DIR, DATA_DIR

logger = setup_logging("tools.building_tools")


def read_simulation_data(simulator: Any) -> Dict[str, Any]:
    """
    Read the latest simulation results.
    
    Args:
        simulator: EnergyPlusSimulator instance.
        
    Returns:
        Dictionary with current building state and summary.
    """
    state = simulator.get_current_state()
    summary = simulator.get_summary()
    
    return {
        "current_state": state,
        "summary": summary,
        "data_available": simulator.simulation_results is not None,
        "total_runs": simulator.run_count,
    }


def modify_thermostat(
    current_setpoint: float,
    new_cooling_setpoint: float,
    new_heating_setpoint: float,
) -> Dict[str, Any]:
    """
    Modify thermostat setpoints.
    
    Args:
        current_setpoint: Current setpoint temperature.
        new_cooling_setpoint: New cooling setpoint (°C).
        new_heating_setpoint: New heating setpoint (°C).
        
    Returns:
        Dictionary with old and new setpoints.
    """
    # Validate setpoints
    if new_cooling_setpoint < 18 or new_cooling_setpoint > 30:
        return {
            "success": False,
            "error": f"Cooling setpoint {new_cooling_setpoint}°C out of safe range (18-30°C)",
        }
    
    if new_heating_setpoint < 15 or new_heating_setpoint > 25:
        return {
            "success": False,
            "error": f"Heating setpoint {new_heating_setpoint}°C out of safe range (15-25°C)",
        }
    
    if new_heating_setpoint >= new_cooling_setpoint:
        return {
            "success": False,
            "error": "Heating setpoint must be lower than cooling setpoint",
        }
    
    result = {
        "success": True,
        "previous_setpoint": current_setpoint,
        "new_cooling_setpoint": new_cooling_setpoint,
        "new_heating_setpoint": new_heating_setpoint,
        "deadband": new_cooling_setpoint - new_heating_setpoint,
        "timestamp": datetime.now().isoformat(),
    }
    
    logger.info(
        f"Thermostat modified: cooling={new_cooling_setpoint}°C, "
        f"heating={new_heating_setpoint}°C"
    )
    
    return result


def adjust_hvac(
    mode: str = "auto",
    fan_speed: str = "auto",
    economizer: bool = False,
) -> Dict[str, Any]:
    """
    Adjust HVAC operation mode and settings.
    
    Args:
        mode: Operating mode (auto/cooling/heating/ventilation/off).
        fan_speed: Fan speed (auto/low/medium/high).
        economizer: Enable economizer mode.
        
    Returns:
        Dictionary with new HVAC settings.
    """
    valid_modes = ["auto", "cooling", "heating", "ventilation", "off"]
    valid_speeds = ["auto", "low", "medium", "high"]
    
    if mode not in valid_modes:
        return {"success": False, "error": f"Invalid mode: {mode}. Valid: {valid_modes}"}
    
    if fan_speed not in valid_speeds:
        return {"success": False, "error": f"Invalid fan speed: {fan_speed}. Valid: {valid_speeds}"}
    
    result = {
        "success": True,
        "mode": mode,
        "fan_speed": fan_speed,
        "economizer_enabled": economizer,
        "timestamp": datetime.now().isoformat(),
    }
    
    logger.info(f"HVAC adjusted: mode={mode}, fan={fan_speed}, economizer={economizer}")
    return result


def change_occupancy_schedule(
    schedule_type: str = "standard",
    custom_hours: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    """
    Update building occupancy schedule.
    
    Args:
        schedule_type: Schedule type (standard/reduced/weekend/custom).
        custom_hours: Custom hour-by-hour occupancy fractions.
        
    Returns:
        Dictionary with the applied schedule.
    """
    schedules = {
        "standard": {str(h): (0.8 if 8 <= h <= 18 else 0.05) for h in range(24)},
        "reduced": {str(h): (0.5 if 9 <= h <= 17 else 0.02) for h in range(24)},
        "weekend": {str(h): (0.1 if 10 <= h <= 16 else 0.0) for h in range(24)},
    }
    
    if schedule_type == "custom" and custom_hours:
        schedule = custom_hours
    elif schedule_type in schedules:
        schedule = schedules[schedule_type]
    else:
        return {"success": False, "error": f"Invalid schedule type: {schedule_type}"}
    
    result = {
        "success": True,
        "schedule_type": schedule_type,
        "schedule": schedule,
        "timestamp": datetime.now().isoformat(),
    }
    
    logger.info(f"Occupancy schedule updated: {schedule_type}")
    return result


def update_lighting_schedule(
    dimming_pct: float = 0.0,
    daylight_harvesting: bool = True,
    zones_affected: str = "all",
) -> Dict[str, Any]:
    """
    Update lighting control schedule.
    
    Args:
        dimming_pct: Dimming level reduction percentage (0-100).
        daylight_harvesting: Enable daylight harvesting.
        zones_affected: Which zones to affect.
        
    Returns:
        Dictionary with new lighting settings.
    """
    dimming_pct = max(0, min(100, dimming_pct))
    
    result = {
        "success": True,
        "dimming_reduction_pct": dimming_pct,
        "daylight_harvesting": daylight_harvesting,
        "zones_affected": zones_affected,
        "estimated_savings_pct": dimming_pct * 0.85,
        "timestamp": datetime.now().isoformat(),
    }
    
    logger.info(f"Lighting updated: dimming={dimming_pct}%, harvest={daylight_harvesting}")
    return result


def generate_report(
    baseline_summary: Dict[str, Any],
    optimized_summary: Dict[str, Any],
    ai_recommendations: Dict[str, Any],
    format_type: str = "markdown",
) -> Dict[str, Any]:
    """
    Generate an optimization report.
    
    Args:
        baseline_summary: Summary from baseline simulation.
        optimized_summary: Summary from optimized simulation.
        ai_recommendations: AI agent recommendations.
        format_type: Report format (markdown/csv).
        
    Returns:
        Dictionary with report content and file path.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Calculate savings
    baseline_energy = baseline_summary.get("total_electricity_kwh", 1)
    optimized_energy = optimized_summary.get("total_electricity_kwh", 1)
    energy_savings_pct = round(
        (1 - optimized_energy / max(baseline_energy, 0.01)) * 100, 2
    )
    
    baseline_carbon = baseline_summary.get("total_carbon_kg", 1)
    optimized_carbon = optimized_summary.get("total_carbon_kg", 1)
    carbon_savings_pct = round(
        (1 - optimized_carbon / max(baseline_carbon, 0.01)) * 100, 2
    )
    
    if format_type == "markdown":
        content = _generate_markdown_report(
            baseline_summary, optimized_summary,
            ai_recommendations, energy_savings_pct, carbon_savings_pct,
        )
        filepath = str(REPORTS_DIR / f"optimization_report_{timestamp}.md")
    else:
        content = _generate_csv_data(baseline_summary, optimized_summary)
        filepath = str(REPORTS_DIR / f"optimization_data_{timestamp}.csv")
    
    # Write report file
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    
    logger.info(f"Report generated: {filepath}")
    
    return {
        "success": True,
        "filepath": filepath,
        "format": format_type,
        "energy_savings_pct": energy_savings_pct,
        "carbon_savings_pct": carbon_savings_pct,
        "content_preview": content[:500],
    }


def _generate_markdown_report(
    baseline: Dict, optimized: Dict,
    recommendations: Dict, energy_pct: float, carbon_pct: float,
) -> str:
    """Generate a markdown optimization report."""
    analysis = recommendations.get("analysis", {})
    recs = recommendations.get("recommendations", {})
    savings = recommendations.get("expected_savings", {})
    reasoning = recommendations.get("reasoning", "N/A")
    
    report = f"""# 🏢 Eco-Loop Building Optimization Report

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**System:** Eco-Loop Building Agents v1.0

---

## 📊 Executive Summary

| Metric | Baseline | Optimized | Savings |
|--------|----------|-----------|---------|
| Total Electricity (kWh) | {baseline.get('total_electricity_kwh', 'N/A')} | {optimized.get('total_electricity_kwh', 'N/A')} | **{energy_pct}%** |
| Total Carbon (kgCO₂) | {baseline.get('total_carbon_kg', 'N/A')} | {optimized.get('total_carbon_kg', 'N/A')} | **{carbon_pct}%** |
| Avg Temperature (°C) | {baseline.get('avg_zone_temperature_c', 'N/A')} | {optimized.get('avg_zone_temperature_c', 'N/A')} | - |
| Avg PMV | {baseline.get('avg_pmv', 'N/A')} | {optimized.get('avg_pmv', 'N/A')} | - |
| Comfort Hours (%) | {baseline.get('comfort_hours_pct', 'N/A')} | {optimized.get('comfort_hours_pct', 'N/A')} | - |

---

## 🤖 AI Analysis

**State Assessment:** {analysis.get('current_state_summary', 'N/A')}

**Issues Detected:**
{chr(10).join('- ' + issue for issue in analysis.get('issues_detected', ['None']))}

**Comfort Assessment:** {analysis.get('comfort_assessment', 'N/A')}
**Energy Efficiency:** {analysis.get('energy_efficiency_rating', 'N/A')}

---

## 🔧 Recommended Actions

| Parameter | Value |
|-----------|-------|
| Cooling Setpoint | {recs.get('cooling_setpoint_c', 'N/A')}°C |
| Heating Setpoint | {recs.get('heating_setpoint_c', 'N/A')}°C |
| Ventilation Adjustment | {recs.get('ventilation_rate_adjustment_pct', 'N/A')}% |
| Lighting Reduction | {recs.get('lighting_adjustment_pct', 'N/A')}% |
| Demand Response | {'Enabled' if recs.get('demand_response_enabled') else 'Disabled'} |
| Economizer | {'Enabled' if recs.get('economizer_enabled') else 'Disabled'} |

---

## 💡 AI Reasoning

{reasoning}

---

## 📈 Expected Savings

- **Energy Reduction:** {savings.get('energy_reduction_pct', 'N/A')}%
- **Carbon Reduction:** {savings.get('carbon_reduction_pct', 'N/A')}%
- **Comfort Impact:** {savings.get('comfort_impact', 'N/A')}
- **Cost Savings:** {savings.get('estimated_cost_savings_pct', 'N/A')}%

---

*Report generated by Eco-Loop Building Agents — Autonomous Building Optimization System*
"""
    return report


def _generate_csv_data(baseline: Dict, optimized: Dict) -> str:
    """Generate CSV comparison data."""
    lines = ["metric,baseline,optimized,unit"]
    
    metrics = [
        ("total_electricity_kwh", "kWh"),
        ("total_carbon_kg", "kgCO2"),
        ("avg_zone_temperature_c", "°C"),
        ("avg_humidity_pct", "%"),
        ("avg_pmv", "-"),
        ("comfort_hours_pct", "%"),
        ("peak_electricity_kw", "kW"),
        ("total_cooling_kwh", "kWh"),
        ("total_heating_kwh", "kWh"),
    ]
    
    for metric, unit in metrics:
        b_val = baseline.get(metric, "N/A")
        o_val = optimized.get(metric, "N/A")
        lines.append(f"{metric},{b_val},{o_val},{unit}")
    
    return "\n".join(lines)


def register_all_tools(registry: Any, simulator: Any) -> None:
    """
    Register all building management tools with the registry.
    
    Args:
        registry: ToolRegistry instance.
        simulator: EnergyPlusSimulator instance.
    """
    registry.register(
        name="read_simulation",
        description="Read the latest EnergyPlus simulation data and building state",
        parameters={"simulator": "EnergyPlusSimulator instance"},
        handler=lambda: read_simulation_data(simulator),
    )
    
    registry.register(
        name="modify_thermostat",
        description="Modify HVAC thermostat cooling and heating setpoints",
        parameters={
            "current_setpoint": "Current temperature setpoint (°C)",
            "new_cooling_setpoint": "New cooling setpoint (°C, range 18-30)",
            "new_heating_setpoint": "New heating setpoint (°C, range 15-25)",
        },
        handler=modify_thermostat,
    )
    
    registry.register(
        name="adjust_hvac",
        description="Adjust HVAC operation mode, fan speed, and economizer",
        parameters={
            "mode": "Operating mode (auto/cooling/heating/ventilation/off)",
            "fan_speed": "Fan speed (auto/low/medium/high)",
            "economizer": "Enable free cooling economizer (bool)",
        },
        handler=adjust_hvac,
    )
    
    registry.register(
        name="change_occupancy",
        description="Update building occupancy schedule",
        parameters={
            "schedule_type": "Schedule type (standard/reduced/weekend/custom)",
            "custom_hours": "Custom hour-by-hour occupancy fractions (optional dict)",
        },
        handler=change_occupancy_schedule,
    )
    
    registry.register(
        name="update_lighting",
        description="Update lighting dimming level and daylight harvesting",
        parameters={
            "dimming_pct": "Dimming reduction percentage (0-100)",
            "daylight_harvesting": "Enable daylight harvesting (bool)",
            "zones_affected": "Which zones to affect (str)",
        },
        handler=update_lighting_schedule,
    )
    
    registry.register(
        name="generate_report",
        description="Generate optimization comparison report in markdown or CSV",
        parameters={
            "baseline_summary": "Baseline simulation summary dict",
            "optimized_summary": "Optimized simulation summary dict",
            "ai_recommendations": "AI recommendations dict",
            "format_type": "Report format (markdown/csv)",
        },
        handler=generate_report,
    )
    
    logger.info(f"Registered {len(registry.list_tools())} building management tools")
