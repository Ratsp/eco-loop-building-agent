"""
Autonomous Building Optimization Agent

Implements the Observe → Analyze → Reason → Plan → Act → Observe
closed-loop cycle for continuous building optimization.
"""

import json
import time
from typing import Dict, Any, Optional, List
from datetime import datetime
from enum import Enum

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import setup_logging, MAX_OPTIMIZATION_LOOPS

logger = setup_logging("agents.optimizer")


class AgentPhase(str, Enum):
    """Phases of the autonomous agent cycle."""
    IDLE = "idle"
    OBSERVE = "observe"
    ANALYZE = "analyze"
    REASON = "reason"
    PLAN = "plan"
    ACT = "act"
    EVALUATE = "evaluate"


class OptimizationAgent:
    """
    Autonomous building optimization agent.
    
    Runs a continuous closed-loop cycle:
    1. OBSERVE: Read sensor data from the building
    2. ANALYZE: Process and contextualize the data
    3. REASON: Use LLM to identify optimization opportunities
    4. PLAN: Develop specific actions from LLM recommendations
    5. ACT: Execute optimizations via tool calls
    6. EVALUATE: Assess results and prepare for next iteration
    """

    def __init__(
        self,
        simulator,
        sensors,
        llm_client,
        tool_registry,
        controller,
    ):
        """
        Initialize the optimization agent.
        
        Args:
            simulator: EnergyPlusSimulator instance.
            sensors: VirtualSensorArray instance.
            llm_client: GroqClient instance.
            tool_registry: ToolRegistry instance.
            controller: BuildingController instance.
        """
        self.simulator = simulator
        self.sensors = sensors
        self.llm_client = llm_client
        self.tool_registry = tool_registry
        self.controller = controller
        
        self.current_phase: AgentPhase = AgentPhase.IDLE
        self.loop_count: int = 0
        self.max_loops: int = MAX_OPTIMIZATION_LOOPS
        self.is_running: bool = False
        
        # Track all cycle data
        self.cycle_history: List[Dict[str, Any]] = []
        self.current_cycle: Dict[str, Any] = {}
        
        # Track optimization results
        self.baseline_summary: Optional[Dict[str, Any]] = None
        self.optimized_summary: Optional[Dict[str, Any]] = None
        self.total_energy_saved_pct: float = 0.0
        self.total_carbon_saved_pct: float = 0.0
        
        logger.info("Optimization agent initialized")

    def run_single_cycle(self) -> Dict[str, Any]:
        """
        Execute one complete optimization cycle.
        
        Returns:
            Dictionary with cycle results and metrics.
        """
        self.loop_count += 1
        cycle_start = time.time()
        
        self.current_cycle = {
            "cycle_number": self.loop_count,
            "start_time": datetime.now().isoformat(),
            "phases": {},
        }
        
        logger.info(f"═══ Starting optimization cycle #{self.loop_count} ═══")
        
        try:
            # Phase 1: OBSERVE
            observation = self._observe()
            self.current_cycle["phases"]["observe"] = observation
            
            # Phase 2: ANALYZE
            analysis = self._analyze(observation)
            self.current_cycle["phases"]["analyze"] = analysis
            
            # Phase 3: REASON (LLM)
            reasoning = self._reason(analysis)
            self.current_cycle["phases"]["reason"] = reasoning
            
            # Phase 4: PLAN
            plan = self._plan(reasoning)
            self.current_cycle["phases"]["plan"] = plan
            
            # Phase 5: ACT
            actions = self._act(plan)
            self.current_cycle["phases"]["act"] = actions
            
            # Phase 6: EVALUATE
            evaluation = self._evaluate()
            self.current_cycle["phases"]["evaluate"] = evaluation
            
            elapsed = time.time() - cycle_start
            self.current_cycle["elapsed_seconds"] = round(elapsed, 2)
            self.current_cycle["success"] = True
            
            self.cycle_history.append(self.current_cycle.copy())
            
            logger.info(f"═══ Cycle #{self.loop_count} complete ({elapsed:.1f}s) ═══")
            
            return self.current_cycle
            
        except Exception as e:
            logger.error(f"Cycle #{self.loop_count} failed: {e}")
            self.current_cycle["success"] = False
            self.current_cycle["error"] = str(e)
            self.cycle_history.append(self.current_cycle.copy())
            return self.current_cycle

    def run_continuous(self, max_cycles: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Run continuous optimization loops.
        
        Args:
            max_cycles: Maximum number of cycles (defaults to config).
            
        Returns:
            List of all cycle results.
        """
        cycles = max_cycles or self.max_loops
        self.is_running = True
        results = []
        
        logger.info(f"Starting continuous optimization: {cycles} cycles")
        
        for i in range(cycles):
            if not self.is_running:
                logger.info("Optimization stopped by external signal")
                break
            
            result = self.run_single_cycle()
            results.append(result)
            
            if not result.get("success", False):
                logger.warning(f"Cycle {i+1} failed, continuing...")
        
        self.is_running = False
        logger.info(f"Continuous optimization complete: {len(results)} cycles")
        
        return results

    def stop(self) -> None:
        """Stop the continuous optimization loop."""
        self.is_running = False
        logger.info("Optimization agent stop requested")

    def _observe(self) -> Dict[str, Any]:
        """
        Phase 1: OBSERVE - Read current building state from sensors.
        """
        self.current_phase = AgentPhase.OBSERVE
        logger.info("Phase 1: OBSERVE - Reading sensor data")
        
        # Read all sensors
        sensor_data = self.sensors.read_all()
        comfort_status = self.sensors.get_comfort_status()
        
        observation = {
            "sensor_data": sensor_data,
            "comfort_status": comfort_status,
            "timestamp": datetime.now().isoformat(),
        }
        
        logger.info(
            f"  Temp={sensor_data.get('zone_temperature_c', 'N/A')}°C, "
            f"PMV={sensor_data.get('pmv', 'N/A')}, "
            f"Energy={sensor_data.get('total_electricity_kwh', 'N/A')}kWh"
        )
        
        return observation

    def _analyze(self, observation: Dict[str, Any]) -> Dict[str, Any]:
        """
        Phase 2: ANALYZE - Process and contextualize sensor data.
        """
        self.current_phase = AgentPhase.ANALYZE
        logger.info("Phase 2: ANALYZE - Processing sensor data")
        
        sensor_data = observation["sensor_data"]
        comfort = observation["comfort_status"]
        
        # Calculate derived metrics
        temp = sensor_data.get("zone_temperature_c", 22.0)
        outdoor = sensor_data.get("outdoor_temperature_c", 30.0)
        temp_differential = outdoor - temp
        
        energy = sensor_data.get("total_electricity_kwh", 15.0)
        occupancy = sensor_data.get("occupancy_fraction", 0.5)
        energy_per_occupant = energy / max(occupancy, 0.01)
        
        # Identify anomalies and opportunities
        opportunities = []
        if occupancy < 0.2:
            opportunities.append("Low occupancy - setback opportunity")
        if temp_differential > 5:
            opportunities.append(f"High temp differential ({temp_differential:.1f}°C) - economizer potential")
        if energy_per_occupant > 50:
            opportunities.append(f"High energy per occupant ({energy_per_occupant:.0f} kWh) - efficiency issue")
        if not comfort["overall_comfortable"]:
            opportunities.append("Comfort issues detected - adjustment needed")
        
        analysis = {
            "sensor_data": sensor_data,
            "derived_metrics": {
                "temperature_differential_c": round(temp_differential, 2),
                "energy_per_occupant_kwh": round(energy_per_occupant, 2),
            },
            "comfort_status": comfort,
            "optimization_opportunities": opportunities,
            "timestamp": datetime.now().isoformat(),
        }
        
        logger.info(f"  Found {len(opportunities)} optimization opportunities")
        
        return analysis

    def _reason(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Phase 3: REASON - Use LLM to generate optimization recommendations.
        """
        self.current_phase = AgentPhase.REASON
        logger.info("Phase 3: REASON - Consulting AI for optimization")
        
        # Send building state to LLM
        building_state = analysis["sensor_data"]
        llm_response = self.llm_client.analyze_building_state(building_state)
        
        reasoning = {
            "llm_response": llm_response,
            "model_used": self.llm_client.model,
            "call_number": self.llm_client.call_count,
            "timestamp": datetime.now().isoformat(),
        }
        
        # Log key recommendations
        recs = llm_response.get("recommendations", {})
        logger.info(
            f"  LLM recommends: cooling={recs.get('cooling_setpoint_c', 'N/A')}°C, "
            f"heating={recs.get('heating_setpoint_c', 'N/A')}°C"
        )
        
        return reasoning

    def _plan(self, reasoning: Dict[str, Any]) -> Dict[str, Any]:
        """
        Phase 4: PLAN - Convert LLM recommendations to actionable tool calls.
        """
        self.current_phase = AgentPhase.PLAN
        logger.info("Phase 4: PLAN - Creating action plan")
        
        llm_response = reasoning.get("llm_response", {})
        recs = llm_response.get("recommendations", {})
        
        planned_actions = []
        
        # Plan thermostat adjustment
        cooling_sp = recs.get("cooling_setpoint_c")
        heating_sp = recs.get("heating_setpoint_c")
        if cooling_sp and heating_sp:
            planned_actions.append({
                "tool": "modify_thermostat",
                "args": {
                    "current_setpoint": 22.0,
                    "new_cooling_setpoint": float(cooling_sp),
                    "new_heating_setpoint": float(heating_sp),
                },
                "priority": 1,
            })
        
        # Plan HVAC adjustment
        economizer = recs.get("economizer_enabled", False)
        planned_actions.append({
            "tool": "adjust_hvac",
            "args": {
                "mode": "auto",
                "fan_speed": "auto",
                "economizer": bool(economizer),
            },
            "priority": 2,
        })
        
        # Plan lighting adjustment
        lighting_adj = recs.get("lighting_adjustment_pct", 0)
        if lighting_adj:
            planned_actions.append({
                "tool": "update_lighting",
                "args": {
                    "dimming_pct": abs(float(lighting_adj)),
                    "daylight_harvesting": True,
                    "zones_affected": "all",
                },
                "priority": 3,
            })
        
        # Plan occupancy optimization
        if recs.get("occupancy_schedule_optimization"):
            planned_actions.append({
                "tool": "change_occupancy",
                "args": {
                    "schedule_type": "reduced",
                },
                "priority": 4,
            })
        
        plan = {
            "actions": planned_actions,
            "total_actions": len(planned_actions),
            "timestamp": datetime.now().isoformat(),
        }
        
        logger.info(f"  Planned {len(planned_actions)} actions")
        
        return plan

    def _act(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Phase 5: ACT - Execute planned actions via tool registry.
        """
        self.current_phase = AgentPhase.ACT
        logger.info("Phase 5: ACT - Executing optimizations")
        
        actions = plan.get("actions", [])
        results = []
        
        # Sort by priority and execute
        for action in sorted(actions, key=lambda x: x.get("priority", 99)):
            tool_name = action["tool"]
            args = action["args"]
            
            logger.info(f"  Executing tool: {tool_name}")
            
            result = self.tool_registry.call(tool_name, **args)
            results.append({
                "tool": tool_name,
                "success": result.success,
                "result": result.to_dict(),
            })
        
        # Apply optimizations and re-run simulation
        self.controller.apply_optimizations(plan)
        
        action_results = {
            "executed_actions": results,
            "total_executed": len(results),
            "successful": sum(1 for r in results if r["success"]),
            "timestamp": datetime.now().isoformat(),
        }
        
        logger.info(
            f"  Executed {action_results['successful']}/{action_results['total_executed']} "
            f"actions successfully"
        )
        
        return action_results

    def _evaluate(self) -> Dict[str, Any]:
        """
        Phase 6: EVALUATE - Assess optimization results.
        """
        self.current_phase = AgentPhase.EVALUATE
        logger.info("Phase 6: EVALUATE - Assessing results")
        
        # Get updated state from controller
        new_state = self.simulator.get_current_state()
        self.sensors.update_state(new_state)
        
        # Compare with baseline
        current_summary = self.simulator.get_summary()
        
        if self.baseline_summary:
            baseline_energy = self.baseline_summary.get("total_electricity_kwh", 1)
            current_energy = current_summary.get("total_electricity_kwh", 1)
            energy_savings = round((1 - current_energy / max(baseline_energy, 0.01)) * 100, 2)
            
            baseline_carbon = self.baseline_summary.get("total_carbon_kg", 1)
            current_carbon = current_summary.get("total_carbon_kg", 1)
            carbon_savings = round((1 - current_carbon / max(baseline_carbon, 0.01)) * 100, 2)
        else:
            energy_savings = 0.0
            carbon_savings = 0.0
        
        self.total_energy_saved_pct = energy_savings
        self.total_carbon_saved_pct = carbon_savings
        self.optimized_summary = current_summary
        
        evaluation = {
            "current_summary": current_summary,
            "energy_savings_pct": energy_savings,
            "carbon_savings_pct": carbon_savings,
            "comfort_maintained": current_summary.get("comfort_hours_pct", 0) > 80,
            "cycle_number": self.loop_count,
            "timestamp": datetime.now().isoformat(),
        }
        
        logger.info(
            f"  Energy savings: {energy_savings}%, "
            f"Carbon savings: {carbon_savings}%, "
            f"Comfort: {current_summary.get('comfort_hours_pct', 'N/A')}%"
        )
        
        return evaluation

    def get_status(self) -> Dict[str, Any]:
        """Get current agent status and metrics."""
        return {
            "current_phase": self.current_phase.value,
            "loop_count": self.loop_count,
            "is_running": self.is_running,
            "total_energy_saved_pct": self.total_energy_saved_pct,
            "total_carbon_saved_pct": self.total_carbon_saved_pct,
            "total_cycles_completed": len(self.cycle_history),
            "baseline_available": self.baseline_summary is not None,
            "llm_calls": self.llm_client.call_count,
            "tool_calls": len(self.tool_registry.get_call_log()),
        }

    def get_latest_cycle(self) -> Optional[Dict[str, Any]]:
        """Get the most recent cycle data."""
        if self.cycle_history:
            return self.cycle_history[-1]
        return None

    def get_all_cycles(self) -> List[Dict[str, Any]]:
        """Get all cycle history."""
        return self.cycle_history
