"""
Groq LLM Client

Integrates with the Groq API to provide LLM-powered building optimization
reasoning and decision-making.
"""

import json
import time
from typing import Dict, Any, Optional, List
from datetime import datetime

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import GROQ_API_KEY, GROQ_MODEL, GROQ_TEMPERATURE, GROQ_MAX_TOKENS, setup_logging

logger = setup_logging("llm.groq_client")

try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False
    logger.warning("groq package not installed - using fallback responses")


# ─── System Prompt ───────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are an expert Building Energy Management AI Agent. You analyze real-time building sensor data and provide optimization recommendations.

Your role:
1. OBSERVE: Analyze current sensor readings (temperature, humidity, energy, PMV, HVAC loads, occupancy, carbon emissions)
2. REASON: Identify inefficiencies, comfort issues, and energy waste
3. PLAN: Develop specific actionable optimization strategies
4. ACT: Provide precise setpoint adjustments and control actions

You MUST respond in valid JSON format with this exact structure:
{
    "analysis": {
        "current_state_summary": "Brief description of current conditions",
        "issues_detected": ["list of identified issues"],
        "comfort_assessment": "comfortable/slightly_warm/slightly_cool/uncomfortable",
        "energy_efficiency_rating": "good/fair/poor"
    },
    "recommendations": {
        "cooling_setpoint_c": <float>,
        "heating_setpoint_c": <float>,
        "ventilation_rate_adjustment_pct": <float between -50 and +50>,
        "lighting_adjustment_pct": <float between -100 and 0>,
        "occupancy_schedule_optimization": true/false,
        "demand_response_enabled": true/false,
        "night_setback_enabled": true/false,
        "economizer_enabled": true/false
    },
    "expected_savings": {
        "energy_reduction_pct": <float>,
        "carbon_reduction_pct": <float>,
        "comfort_impact": "improved/maintained/slightly_reduced",
        "estimated_cost_savings_pct": <float>
    },
    "reasoning": "Detailed explanation of why these changes are recommended",
    "priority": "high/medium/low",
    "confidence": <float between 0 and 1>
}

Guidelines:
- Maintain thermal comfort (PMV between -0.5 and +0.5)
- Zone temperature should stay between 20°C and 26°C
- Relative humidity should stay between 30% and 60%
- Prioritize energy savings without sacrificing occupant comfort
- Consider outdoor conditions and occupancy patterns
- Account for carbon emissions reduction
- Be aggressive with savings during unoccupied periods
- Use demand-controlled ventilation when occupancy is low
"""


class GroqClient:
    """
    Groq API client for LLM-powered building optimization.
    
    Sends building state data to the LLM and receives structured
    optimization recommendations in JSON format.
    """

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """
        Initialize the Groq client.
        
        Args:
            api_key: Groq API key (defaults to env variable).
            model: Model identifier (defaults to config).
        """
        self.api_key = api_key or GROQ_API_KEY
        self.model = model or GROQ_MODEL
        self.client = None
        self.call_count = 0
        self.total_tokens = 0
        self.call_history: List[Dict[str, Any]] = []
        
        if GROQ_AVAILABLE and self.api_key:
            try:
                self.client = Groq(api_key=self.api_key)
                logger.info(f"Groq client initialized with model: {self.model}")
            except Exception as e:
                logger.error(f"Failed to initialize Groq client: {e}")
                self.client = None
        else:
            logger.warning("Groq client not available - will use fallback responses")

    def analyze_building_state(self, building_state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Send building state to LLM and get optimization recommendations.
        
        Args:
            building_state: Current building sensor readings and metrics.
            
        Returns:
            Structured optimization recommendations from the LLM.
        """
        user_message = self._format_building_state(building_state)
        
        if self.client:
            return self._call_groq(user_message, building_state)
        else:
            return self._generate_fallback_response(building_state)

    def _format_building_state(self, state: Dict[str, Any]) -> str:
        """Format building state into a clear prompt for the LLM."""
        return f"""Analyze the following building sensor data and provide optimization recommendations:

CURRENT BUILDING STATE:
━━━━━━━━━━━━━━━━━━━━━
• Zone Temperature: {state.get('zone_temperature_c', 'N/A')}°C
• Outdoor Temperature: {state.get('outdoor_temperature_c', 'N/A')}°C
• Relative Humidity: {state.get('relative_humidity_pct', 'N/A')}%
• PMV (Thermal Comfort): {state.get('pmv', 'N/A')}
• Cooling Load: {state.get('cooling_load_w', 'N/A')} W
• Heating Load: {state.get('heating_load_w', 'N/A')} W
• Total Electricity: {state.get('total_electricity_kwh', 'N/A')} kWh
• Carbon Emissions: {state.get('carbon_kg', 'N/A')} kgCO2
• Occupancy: {state.get('occupancy_fraction', 'N/A')} (0-1 scale)

OPTIMIZATION TARGETS:
━━━━━━━━━━━━━━━━━━━━━
1. Reduce energy consumption by at least 15-25%
2. Maintain PMV between -0.5 and +0.5
3. Keep zone temperature between 20-26°C
4. Reduce carbon emissions proportionally
5. Optimize for current occupancy level

Provide your analysis and recommendations in the required JSON format."""

    def _call_groq(self, user_message: str, building_state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make an actual API call to Groq.
        
        Args:
            user_message: Formatted building state prompt.
            building_state: Raw building state for fallback.
            
        Returns:
            Parsed JSON response from the LLM.
        """
        start_time = time.time()
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_message},
                ],
                temperature=GROQ_TEMPERATURE,
                max_tokens=GROQ_MAX_TOKENS,
                response_format={"type": "json_object"},
            )
            
            elapsed = time.time() - start_time
            self.call_count += 1
            
            usage = response.usage
            if usage:
                self.total_tokens += usage.total_tokens
            
            content = response.choices[0].message.content
            result = json.loads(content)
            
            call_info = {
                "call_number": self.call_count,
                "model": self.model,
                "elapsed_seconds": round(elapsed, 3),
                "tokens_used": usage.total_tokens if usage else 0,
                "timestamp": datetime.now().isoformat(),
                "success": True,
            }
            self.call_history.append(call_info)
            
            logger.info(
                f"Groq API call #{self.call_count}: {elapsed:.2f}s, "
                f"{usage.total_tokens if usage else 0} tokens"
            )
            
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON parse error from Groq response: {e}")
            return self._generate_fallback_response(building_state)
        except Exception as e:
            logger.error(f"Groq API error: {e}")
            return self._generate_fallback_response(building_state)

    def _generate_fallback_response(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a rule-based optimization response when LLM is unavailable.
        
        Uses engineering heuristics for building optimization.
        """
        logger.info("Generating rule-based fallback optimization")
        self.call_count += 1
        
        temp = state.get("zone_temperature_c", 22.0)
        humidity = state.get("relative_humidity_pct", 45.0)
        pmv = state.get("pmv", 0.0)
        occupancy = state.get("occupancy_fraction", 0.5)
        outdoor = state.get("outdoor_temperature_c", 30.0)
        cooling = state.get("cooling_load_w", 2000.0)
        
        # Determine issues
        issues = []
        if temp > 25:
            issues.append("Zone temperature above optimal range")
        elif temp < 21:
            issues.append("Zone temperature below optimal range")
        if humidity > 60:
            issues.append("Humidity too high")
        elif humidity < 30:
            issues.append("Humidity too low")
        if abs(pmv) > 0.5:
            issues.append(f"PMV ({pmv:.2f}) outside comfort range")
        if occupancy < 0.2:
            issues.append("Low occupancy - opportunity for setback")
        if cooling > 3000:
            issues.append("High cooling load detected")
        
        # Calculate optimal setpoints
        if occupancy < 0.2:
            cooling_sp = 28.0
            heating_sp = 16.0
            vent_adj = -40.0
            lighting_adj = -80.0
            energy_savings = 35.0
        elif occupancy < 0.5:
            cooling_sp = 25.0
            heating_sp = 20.0
            vent_adj = -20.0
            lighting_adj = -40.0
            energy_savings = 20.0
        else:
            cooling_sp = 24.0
            heating_sp = 21.0
            vent_adj = 0.0
            lighting_adj = -15.0
            energy_savings = 12.0
        
        # Economizer logic
        use_economizer = outdoor < temp and outdoor > 15
        
        comfort_assessment = "comfortable"
        if abs(pmv) > 0.7:
            comfort_assessment = "uncomfortable"
        elif abs(pmv) > 0.3:
            comfort_assessment = "slightly_warm" if pmv > 0 else "slightly_cool"
        
        result = {
            "analysis": {
                "current_state_summary": f"Zone at {temp:.1f}°C, {humidity:.0f}% RH, occupancy {occupancy:.0%}",
                "issues_detected": issues if issues else ["System operating within normal parameters"],
                "comfort_assessment": comfort_assessment,
                "energy_efficiency_rating": "poor" if cooling > 3000 else ("fair" if cooling > 1500 else "good"),
            },
            "recommendations": {
                "cooling_setpoint_c": cooling_sp,
                "heating_setpoint_c": heating_sp,
                "ventilation_rate_adjustment_pct": vent_adj,
                "lighting_adjustment_pct": lighting_adj,
                "occupancy_schedule_optimization": occupancy < 0.3,
                "demand_response_enabled": cooling > 3000,
                "night_setback_enabled": occupancy < 0.1,
                "economizer_enabled": use_economizer,
            },
            "expected_savings": {
                "energy_reduction_pct": round(energy_savings, 1),
                "carbon_reduction_pct": round(energy_savings * 0.95, 1),
                "comfort_impact": "maintained" if abs(pmv) < 0.5 else "improved",
                "estimated_cost_savings_pct": round(energy_savings * 0.9, 1),
            },
            "reasoning": (
                f"Based on current conditions (T={temp:.1f}°C, occ={occupancy:.0%}, "
                f"outdoor={outdoor:.1f}°C), recommending setpoint adjustment to "
                f"{cooling_sp}°C cooling / {heating_sp}°C heating. "
                f"{'Economizer enabled due to favorable outdoor conditions. ' if use_economizer else ''}"
                f"{'Activating night setback mode for unoccupied period. ' if occupancy < 0.1 else ''}"
                f"Expected {energy_savings:.0f}% energy reduction while maintaining comfort."
            ),
            "priority": "high" if issues else "low",
            "confidence": 0.85,
        }
        
        self.call_history.append({
            "call_number": self.call_count,
            "model": "rule_based_fallback",
            "elapsed_seconds": 0.01,
            "tokens_used": 0,
            "timestamp": datetime.now().isoformat(),
            "success": True,
            "fallback": True,
        })
        
        return result

    def get_stats(self) -> Dict[str, Any]:
        """Get usage statistics."""
        return {
            "total_calls": self.call_count,
            "total_tokens": self.total_tokens,
            "model": self.model,
            "api_available": self.client is not None,
            "history": self.call_history,
        }
