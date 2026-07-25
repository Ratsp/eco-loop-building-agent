"""
Report Generator

Creates comprehensive optimization reports in Markdown, CSV, and PDF formats.
"""

import os
from typing import Dict, Any, Optional, List
from datetime import datetime

import pandas as pd

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import setup_logging, REPORTS_DIR

logger = setup_logging("utils.reports")

try:
    from fpdf import FPDF
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    logger.warning("fpdf2 not installed - PDF reports unavailable")


class ReportGenerator:
    """
    Generates comprehensive building optimization reports.
    
    Supports Markdown, CSV, and PDF output formats.
    """

    def __init__(self):
        """Initialize the report generator."""
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        self.generated_reports: List[str] = []
        logger.info("Report generator initialized")

    def generate_all(
        self,
        baseline_summary: Dict[str, Any],
        optimized_summary: Dict[str, Any],
        ai_recommendations: Dict[str, Any],
        cycle_history: List[Dict[str, Any]],
    ) -> Dict[str, str]:
        """
        Generate reports in all formats.
        
        Returns:
            Dictionary with format -> filepath mappings.
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        reports = {}
        
        # Markdown report
        md_path = self.generate_markdown(
            baseline_summary, optimized_summary,
            ai_recommendations, cycle_history, timestamp,
        )
        reports["markdown"] = md_path
        
        # CSV report
        csv_path = self.generate_csv(
            baseline_summary, optimized_summary, timestamp,
        )
        reports["csv"] = csv_path
        
        # PDF report
        if PDF_AVAILABLE:
            pdf_path = self.generate_pdf(
                baseline_summary, optimized_summary,
                ai_recommendations, timestamp,
            )
            reports["pdf"] = pdf_path
        
        logger.info(f"Generated {len(reports)} reports")
        return reports

    def generate_markdown(
        self,
        baseline: Dict, optimized: Dict,
        recommendations: Dict, cycles: List[Dict],
        timestamp: str = "",
    ) -> str:
        """Generate a comprehensive Markdown report."""
        if not timestamp:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        filepath = str(REPORTS_DIR / f"optimization_report_{timestamp}.md")
        
        # Calculate savings
        b_energy = baseline.get("total_electricity_kwh", 1)
        o_energy = optimized.get("total_electricity_kwh", 1)
        energy_pct = round((1 - o_energy / max(b_energy, 0.01)) * 100, 2)
        
        b_carbon = baseline.get("total_carbon_kg", 1)
        o_carbon = optimized.get("total_carbon_kg", 1)
        carbon_pct = round((1 - o_carbon / max(b_carbon, 0.01)) * 100, 2)
        
        analysis = recommendations.get("analysis", {})
        recs = recommendations.get("recommendations", {})
        savings = recommendations.get("expected_savings", {})
        
        content = f"""# 🏢 Eco-Loop Building Optimization Report

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**System:** Eco-Loop Building Agents v1.0  
**Total Optimization Cycles:** {len(cycles)}

---

## 📊 Executive Summary

### Energy Performance

| Metric | Baseline | Optimized | Savings |
|--------|----------|-----------|---------|
| Total Electricity (kWh) | {b_energy} | {o_energy} | **{energy_pct}%** |
| Peak Load (kW) | {baseline.get('peak_electricity_kw', 'N/A')} | {optimized.get('peak_electricity_kw', 'N/A')} | - |
| Total Carbon (kgCO₂) | {b_carbon} | {o_carbon} | **{carbon_pct}%** |

### Thermal Comfort

| Metric | Baseline | Optimized |
|--------|----------|-----------|
| Avg Temperature (°C) | {baseline.get('avg_zone_temperature_c', 'N/A')} | {optimized.get('avg_zone_temperature_c', 'N/A')} |
| Avg Humidity (%) | {baseline.get('avg_humidity_pct', 'N/A')} | {optimized.get('avg_humidity_pct', 'N/A')} |
| Avg PMV | {baseline.get('avg_pmv', 'N/A')} | {optimized.get('avg_pmv', 'N/A')} |
| Comfort Hours (%) | {baseline.get('comfort_hours_pct', 'N/A')} | {optimized.get('comfort_hours_pct', 'N/A')} |

---

## 🤖 AI Recommendations Applied

| Setting | Value |
|---------|-------|
| Cooling Setpoint | {recs.get('cooling_setpoint_c', 'N/A')}°C |
| Heating Setpoint | {recs.get('heating_setpoint_c', 'N/A')}°C |
| Ventilation Adjustment | {recs.get('ventilation_rate_adjustment_pct', 'N/A')}% |
| Lighting Reduction | {recs.get('lighting_adjustment_pct', 'N/A')}% |
| Economizer | {'✅ Enabled' if recs.get('economizer_enabled') else '❌ Disabled'} |
| Demand Response | {'✅ Enabled' if recs.get('demand_response_enabled') else '❌ Disabled'} |

---

## 💡 AI Reasoning

{recommendations.get('reasoning', 'No reasoning available')}

---

## 📈 Optimization History

| Cycle | Energy Saved (%) | Carbon Saved (%) | Comfort Maintained |
|-------|-----------------|------------------|-------------------|
"""
        
        for cycle in cycles:
            eval_data = cycle.get("phases", {}).get("evaluate", {})
            content += (
                f"| {cycle.get('cycle_number', 'N/A')} | "
                f"{eval_data.get('energy_savings_pct', 'N/A')} | "
                f"{eval_data.get('carbon_savings_pct', 'N/A')} | "
                f"{'✅' if eval_data.get('comfort_maintained', False) else '⚠️'} |\n"
            )
        
        content += """
---

## 🏆 Key Achievements

"""
        content += f"- **Energy Reduction:** {energy_pct}%\n"
        content += f"- **Carbon Reduction:** {carbon_pct}%\n"
        content += f"- **Comfort Score:** {optimized.get('comfort_hours_pct', 'N/A')}%\n"
        content += f"- **Optimization Cycles:** {len(cycles)}\n"
        
        content += """
---

*Report generated by Eco-Loop Building Agents — Autonomous AI Building Optimization System*
"""
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        
        self.generated_reports.append(filepath)
        logger.info(f"Markdown report: {filepath}")
        return filepath

    def generate_csv(
        self, baseline: Dict, optimized: Dict, timestamp: str = "",
    ) -> str:
        """Generate a CSV comparison report."""
        if not timestamp:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        filepath = str(REPORTS_DIR / f"optimization_data_{timestamp}.csv")
        
        metrics = [
            "total_electricity_kwh", "peak_electricity_kw",
            "total_carbon_kg", "avg_zone_temperature_c",
            "min_zone_temperature_c", "max_zone_temperature_c",
            "avg_humidity_pct", "avg_pmv", "max_pmv", "min_pmv",
            "comfort_hours_pct", "total_cooling_kwh", "total_heating_kwh",
        ]
        
        rows = []
        for m in metrics:
            b_val = baseline.get(m, "N/A")
            o_val = optimized.get(m, "N/A")
            
            try:
                savings = round((1 - float(o_val) / max(float(b_val), 0.01)) * 100, 2)
            except (ValueError, TypeError):
                savings = "N/A"
            
            rows.append({
                "metric": m,
                "baseline": b_val,
                "optimized": o_val,
                "savings_pct": savings,
            })
        
        df = pd.DataFrame(rows)
        df.to_csv(filepath, index=False)
        
        self.generated_reports.append(filepath)
        logger.info(f"CSV report: {filepath}")
        return filepath

    def generate_pdf(
        self, baseline: Dict, optimized: Dict,
        recommendations: Dict, timestamp: str = "",
    ) -> str:
        """Generate a PDF optimization report."""
        if not PDF_AVAILABLE:
            logger.warning("PDF generation not available")
            return ""
        
        if not timestamp:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        filepath = str(REPORTS_DIR / f"optimization_report_{timestamp}.pdf")
        
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()
        
        # Title
        pdf.set_font("Helvetica", "B", 20)
        pdf.cell(0, 15, "Eco-Loop Building Optimization Report", ln=True, align="C")
        pdf.ln(5)
        
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 8, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True, align="C")
        pdf.ln(10)
        
        # Summary section
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Executive Summary", ln=True)
        pdf.ln(3)
        
        b_energy = baseline.get("total_electricity_kwh", 0)
        o_energy = optimized.get("total_electricity_kwh", 0)
        energy_pct = round((1 - o_energy / max(b_energy, 0.01)) * 100, 2)
        
        pdf.set_font("Helvetica", "", 11)
        
        data = [
            ["Metric", "Baseline", "Optimized", "Savings (%)"],
            ["Total Electricity (kWh)", str(b_energy), str(o_energy), f"{energy_pct}%"],
            ["Total Carbon (kgCO2)", str(baseline.get("total_carbon_kg", "N/A")),
             str(optimized.get("total_carbon_kg", "N/A")), "-"],
            ["Avg Temperature (C)", str(baseline.get("avg_zone_temperature_c", "N/A")),
             str(optimized.get("avg_zone_temperature_c", "N/A")), "-"],
            ["Avg PMV", str(baseline.get("avg_pmv", "N/A")),
             str(optimized.get("avg_pmv", "N/A")), "-"],
            ["Comfort Hours (%)", str(baseline.get("comfort_hours_pct", "N/A")),
             str(optimized.get("comfort_hours_pct", "N/A")), "-"],
        ]
        
        col_widths = [60, 35, 35, 30]
        
        for i, row in enumerate(data):
            if i == 0:
                pdf.set_font("Helvetica", "B", 10)
            else:
                pdf.set_font("Helvetica", "", 10)
            
            for j, cell in enumerate(row):
                pdf.cell(col_widths[j], 8, str(cell), border=1)
            pdf.ln()
        
        pdf.ln(10)
        
        # Recommendations section
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "AI Recommendations", ln=True)
        pdf.ln(3)
        
        pdf.set_font("Helvetica", "", 10)
        reasoning = recommendations.get("reasoning", "No reasoning available")
        pdf.multi_cell(0, 6, reasoning[:1000])
        
        pdf.output(filepath)
        
        self.generated_reports.append(filepath)
        logger.info(f"PDF report: {filepath}")
        return filepath
