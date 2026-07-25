"""
Building Controller

Receives AI decisions, validates them against safety constraints,
updates EnergyPlus parameters, and triggers the next simulation cycle.
"""

import copy
from typing import Dict, Any, Optional, List
from datetime import datetime

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import (
    setup_logging,
    COMFORT_TEMP_MIN, COMFORT_TEMP_MAX,
    COMFORT_HUMIDITY_MIN, COMFORT_HUMIDITY_MAX,
    COMFORT_PMV_MIN, COMFORT_PMV_MAX,
)

logger = setup_logging("controller.building")


class BuildingController:
    """
    Building management controller.
    
    Acts as the bridge between AI recommendations and the EnergyPlus
    simulation engine, with safety validation at every step.
    """

    def __init__(self, simulator):
        """
        Initialize the building controller.
        
        Args:
            simulator: EnergyPlusSimulator instance.
        """
        self.simulator = simulator
        self.current_setpoints: Dict[str, float] = {
            "cooling_setpoint_c": 24.0,
            "heating_setpoint_c": 21.0,
            "ventilation_rate_pct": 100.0,
            "lighting_pct": 100.0,
        }
        self.applied_changes: List[Dict[str, Any]] = []
        self.rejected_changes: List[Dict[str, Any]] = []
        self.optimization_count: int = 0
        
        logger.info("Building controller initialized")

    def apply_optimizations(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply optimization plan from the AI agent.
        
        Validates all changes, applies safe ones, and re-runs simulation.
        
        Args:
            plan: Optimization plan with actions list.
            
        Returns:
            Dictionary with applied/rejected changes summary.
        """
        actions = plan.get("actions", [])
        applied = []
        rejected = []
        
        logger.info(f"Controller received {len(actions)} optimization actions")
        
        for action in actions:
            tool_name = action.get("tool", "")
            args = action.get("args", {})
            
            # Validate the action
            is_valid, reason = self._validate_action(tool_name, args)
            
            if is_valid:
                self._apply_action(tool_name, args)
                applied.append({
                    "tool": tool_name,
                    "args": args,
                    "timestamp": datetime.now().isoformat(),
                })
                logger.info(f"  Applied: {tool_name}")
            else:
                rejected.append({
                    "tool": tool_name,
                    "args": args,
                    "reason": reason,
                    "timestamp": datetime.now().isoformat(),
                })
                logger.warning(f"  Rejected: {tool_name} - {reason}")
        
        self.applied_changes.extend(applied)
        self.rejected_changes.extend(rejected)
        self.optimization_count += 1
        
        # Run optimized simulation
        logger.info("Running optimized simulation...")
        self.simulator.run_simulation(tag="ai_optimized")
        
        result = {
            "applied": len(applied),
            "rejected": len(rejected),
            "applied_details": applied,
            "rejected_details": rejected,
            "optimization_number": self.optimization_count,
        }
        
        return result

    def _validate_action(self, tool_name: str, args: Dict[str, Any]) -> tuple:
        """
        Validate an optimization action against safety constraints.
        
        Returns:
            Tuple of (is_valid: bool, reason: str).
        """
        if tool_name == "modify_thermostat":
            cooling = args.get("new_cooling_setpoint", 24.0)
            heating = args.get("new_heating_setpoint", 21.0)
            
            if cooling < 18 or cooling > 30:
                return False, f"Cooling setpoint {cooling}°C outside safe range (18-30°C)"
            if heating < 15 or heating > 25:
                return False, f"Heating setpoint {heating}°C outside safe range (15-25°C)"
            if heating >= cooling:
                return False, "Heating setpoint must be less than cooling setpoint"
            if (cooling - heating) < 1:
                return False, "Deadband too small (minimum 1°C)"
            
            return True, "Thermostat setpoints validated"
        
        elif tool_name == "adjust_hvac":
            mode = args.get("mode", "auto")
            valid_modes = ["auto", "cooling", "heating", "ventilation", "off"]
            if mode not in valid_modes:
                return False, f"Invalid HVAC mode: {mode}"
            return True, "HVAC settings validated"
        
        elif tool_name == "update_lighting":
            dimming = args.get("dimming_pct", 0)
            if dimming < 0 or dimming > 100:
                return False, f"Dimming percentage {dimming}% out of range (0-100)"
            return True, "Lighting settings validated"
        
        elif tool_name == "change_occupancy":
            schedule = args.get("schedule_type", "standard")
            valid = ["standard", "reduced", "weekend", "custom"]
            if schedule not in valid:
                return False, f"Invalid schedule type: {schedule}"
            return True, "Occupancy schedule validated"
        
        return True, "Action accepted (default validation)"

    def _apply_action(self, tool_name: str, args: Dict[str, Any]) -> None:
        """Apply a validated action to the controller state."""
        if tool_name == "modify_thermostat":
            self.current_setpoints["cooling_setpoint_c"] = args.get("new_cooling_setpoint", 24.0)
            self.current_setpoints["heating_setpoint_c"] = args.get("new_heating_setpoint", 21.0)
        
        elif tool_name == "update_lighting":
            reduction = args.get("dimming_pct", 0)
            self.current_setpoints["lighting_pct"] = 100 - reduction
        
        elif tool_name == "adjust_hvac":
            self.current_setpoints["hvac_mode"] = args.get("mode", "auto")
            self.current_setpoints["economizer"] = args.get("economizer", False)

    def get_current_setpoints(self) -> Dict[str, Any]:
        """Get current controller setpoints."""
        return copy.deepcopy(self.current_setpoints)

    def get_change_history(self) -> Dict[str, Any]:
        """Get history of applied and rejected changes."""
        return {
            "applied": self.applied_changes,
            "rejected": self.rejected_changes,
            "total_optimizations": self.optimization_count,
        }

    def reset_to_baseline(self) -> None:
        """Reset all setpoints to baseline values."""
        self.current_setpoints = {
            "cooling_setpoint_c": 24.0,
            "heating_setpoint_c": 21.0,
            "ventilation_rate_pct": 100.0,
            "lighting_pct": 100.0,
        }
        logger.info("Controller reset to baseline setpoints")
