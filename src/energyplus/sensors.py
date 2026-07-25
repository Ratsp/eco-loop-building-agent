"""
Virtual Sensor Layer

Provides a clean interface to read building sensor data
from EnergyPlus simulation outputs.
"""

from typing import Dict, Optional, List, Any
from datetime import datetime

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import setup_logging

logger = setup_logging("energyplus.sensors")


class VirtualSensorArray:
    """
    Virtual sensor interface for building monitoring.
    
    Reads from EnergyPlus simulation output DataFrames and provides
    clean accessor functions for each sensor type.
    """

    def __init__(self):
        """Initialize the virtual sensor array."""
        self._state: Dict[str, float] = {}
        self._history: List[Dict[str, Any]] = []
        self._last_update: Optional[datetime] = None
        logger.info("Virtual sensor array initialized")

    def update_state(self, state: Dict[str, float]) -> None:
        """
        Update all sensor readings from a new simulation state.
        
        Args:
            state: Dictionary of sensor_name -> value mappings.
        """
        self._state = state.copy()
        self._last_update = datetime.now()
        self._history.append({
            "timestamp": self._last_update.isoformat(),
            **state,
        })
        logger.debug(f"Sensor state updated: {len(state)} readings")

    def read_temperature(self) -> float:
        """Read current zone air temperature (°C)."""
        val = self._state.get("zone_temperature_c", 22.0)
        logger.debug(f"Temperature sensor: {val}°C")
        return val

    def read_outdoor_temperature(self) -> float:
        """Read current outdoor temperature (°C)."""
        val = self._state.get("outdoor_temperature_c", 30.0)
        logger.debug(f"Outdoor temperature sensor: {val}°C")
        return val

    def read_humidity(self) -> float:
        """Read current relative humidity (%)."""
        val = self._state.get("relative_humidity_pct", 45.0)
        logger.debug(f"Humidity sensor: {val}%")
        return val

    def read_energy(self) -> float:
        """Read current total electricity consumption (kWh)."""
        val = self._state.get("total_electricity_kwh", 15.0)
        logger.debug(f"Energy sensor: {val} kWh")
        return val

    def read_pmv(self) -> float:
        """Read current Predicted Mean Vote (-3 to +3)."""
        val = self._state.get("pmv", 0.0)
        logger.debug(f"PMV sensor: {val}")
        return val

    def read_hvac(self) -> Dict[str, float]:
        """Read current HVAC loads (W)."""
        hvac_data = {
            "cooling_load_w": self._state.get("cooling_load_w", 0.0),
            "heating_load_w": self._state.get("heating_load_w", 0.0),
            "hvac_energy_kwh": self._state.get("hvac_energy_kwh", 0.0),
        }
        logger.debug(f"HVAC sensor: cooling={hvac_data['cooling_load_w']}W, heating={hvac_data['heating_load_w']}W")
        return hvac_data

    def read_carbon(self) -> float:
        """Read current carbon emissions (kgCO2)."""
        val = self._state.get("carbon_kg", 0.0)
        logger.debug(f"Carbon sensor: {val} kgCO2")
        return val

    def read_occupancy(self) -> float:
        """Read current occupancy fraction (0-1)."""
        val = self._state.get("occupancy_fraction", 0.0)
        logger.debug(f"Occupancy sensor: {val}")
        return val

    def read_all(self) -> Dict[str, float]:
        """Read all sensor values at once."""
        return {
            "zone_temperature_c": self.read_temperature(),
            "outdoor_temperature_c": self.read_outdoor_temperature(),
            "relative_humidity_pct": self.read_humidity(),
            "total_electricity_kwh": self.read_energy(),
            "pmv": self.read_pmv(),
            "cooling_load_w": self._state.get("cooling_load_w", 0.0),
            "heating_load_w": self._state.get("heating_load_w", 0.0),
            "carbon_kg": self.read_carbon(),
            "occupancy_fraction": self.read_occupancy(),
        }

    def get_comfort_status(self) -> Dict[str, Any]:
        """
        Evaluate current thermal comfort conditions.
        
        Returns:
            Dictionary with comfort assessment.
        """
        temp = self.read_temperature()
        humidity = self.read_humidity()
        pmv = self.read_pmv()
        
        temp_ok = 20.0 <= temp <= 26.0
        humidity_ok = 30.0 <= humidity <= 60.0
        pmv_ok = -0.5 <= pmv <= 0.5
        
        overall = temp_ok and humidity_ok and pmv_ok
        
        return {
            "overall_comfortable": overall,
            "temperature_ok": temp_ok,
            "humidity_ok": humidity_ok,
            "pmv_ok": pmv_ok,
            "temperature_c": temp,
            "humidity_pct": humidity,
            "pmv": pmv,
            "assessment": "Comfortable" if overall else "Needs Adjustment",
        }

    def get_history(self) -> List[Dict[str, Any]]:
        """Return full sensor reading history."""
        return self._history

    def get_last_update(self) -> Optional[str]:
        """Return timestamp of last sensor update."""
        return self._last_update.isoformat() if self._last_update else None
