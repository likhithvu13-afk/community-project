"""Counterfactual scenario engine for the Sustainable Energy Digital Twin.

This module turns the twin from a dashboard into a decision tool. It compares
three states of the same building over the same telemetry window:

* **Baseline** - what normal operation should have consumed.
* **Current**  - what the building actually consumed.
* **Optimized** - what it would have consumed with a chosen set of safe
  interventions applied.

Every recommendation is simulated before it is shown, so the projected kWh,
cost and CO2e savings are *computed from the data*, not guessed.
"""

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Sequence

import pandas as pd

from core.actions import zone_type_for_asset
from core.config import EXCESS_BASELINE_FACTOR, STATE_ACTIVE_THRESHOLD


@dataclass(frozen=True)
class Intervention:
    """A pre-approved efficiency intervention that can be simulated."""

    action_id: str
    label: str
    zone_type: str
    reduction_factor: float  # fraction of current power removed
    applies_when: str  # "unoccupied" or "always"
    capex_inr: float
    risk: str  # LOW / MEDIUM / HIGH
    explanation: str

    @property
    def scope_label(self) -> str:
        return "when unoccupied" if self.applies_when == "unoccupied" else "all hours"


# Safe, explainable catalogue. The first entry per zone is the default
# recommendation; the second is an optional deeper retrofit.
INTERVENTIONS: Dict[str, List[Intervention]] = {
    "hvac": [
        Intervention(
            action_id="hvac_setback",
            label="HVAC low-power setback when unoccupied",
            zone_type="hvac",
            reduction_factor=0.35,
            applies_when="unoccupied",
            capex_inr=0.0,
            risk="LOW",
            explanation=(
                "Trim cooling/heating output when the zone is empty while keeping "
                "the minimum ventilation required by building safety rules."
            ),
        ),
        Intervention(
            action_id="hvac_schedule",
            label="HVAC scheduled after-hours shutdown",
            zone_type="hvac",
            reduction_factor=0.60,
            applies_when="unoccupied",
            capex_inr=15000.0,
            risk="MEDIUM",
            explanation=(
                "Add a BMS schedule that drops HVAC to ventilation-only mode outside "
                "occupied hours."
            ),
        ),
    ],
    "lighting": [
        Intervention(
            action_id="lighting_auto_off",
            label="Occupancy-based lighting auto-off",
            zone_type="lighting",
            reduction_factor=0.85,
            applies_when="unoccupied",
            capex_inr=8000.0,
            risk="LOW",
            explanation=(
                "Use occupancy sensors to switch off lighting circuits when no one "
                "is in the zone."
            ),
        ),
        Intervention(
            action_id="lighting_led",
            label="LED retrofit with dimming",
            zone_type="lighting",
            reduction_factor=0.45,
            applies_when="always",
            capex_inr=65000.0,
            risk="LOW",
            explanation=(
                "Replace remaining fluorescent fixtures with dimmable LEDs and a "
                "daylight-linked dimming profile."
            ),
        ),
    ],
    "computers": [
        Intervention(
            action_id="computer_sleep",
            label="Computer cluster sleep policy",
            zone_type="computers",
            reduction_factor=0.80,
            applies_when="unoccupied",
            capex_inr=0.0,
            risk="LOW",
            explanation=(
                "Enforce sleep/idle policy on the cluster outside working hours while "
                "keeping scheduled maintenance windows available."
            ),
        ),
        Intervention(
            action_id="computer_power_mgmt",
            label="Cluster power-management profile",
            zone_type="computers",
            reduction_factor=0.35,
            applies_when="always",
            capex_inr=18000.0,
            risk="LOW",
            explanation=(
                "Apply CPU power capping and efficient power-supply profiles to reduce "
                "load at all times."
            ),
        ),
    ],
    "printers": [
        Intervention(
            action_id="printer_deep_sleep",
            label="Printer deep-sleep after idle timeout",
            zone_type="printers",
            reduction_factor=0.95,
            applies_when="unoccupied",
            capex_inr=0.0,
            risk="LOW",
            explanation=(
                "Set an aggressive idle timeout so printers enter deep sleep when the "
                "zone is empty."
            ),
        ),
        Intervention(
            action_id="printer_auto_off",
            label="Printer auto-off schedule",
            zone_type="printers",
            reduction_factor=0.50,
            applies_when="always",
            capex_inr=5000.0,
            risk="LOW",
            explanation=(
                "Power down printers outside office hours and on weekends."
            ),
        ),
    ],
}

_ALL_INTERVENTIONS: Dict[str, Intervention] = {
    action.action_id: action
    for actions in INTERVENTIONS.values()
    for action in actions
}


def build_intervention_catalog() -> Dict[str, List[Intervention]]:
    """Return a copy of the intervention catalogue keyed by zone type."""
    return {zone: list(actions) for zone, actions in INTERVENTIONS.items()}


def interventions_for_asset(asset_id: str) -> List[Intervention]:
    """Return all interventions available for an asset, empty for unknown zones."""
    zone_type = zone_type_for_asset(asset_id)
    return list(INTERVENTIONS.get(zone_type, [])) if zone_type else []


def get_intervention(action_id: str) -> Optional[Intervention]:
    """Look up a single intervention by its stable action id."""
    return _ALL_INTERVENTIONS.get(action_id)


def period_hours(df: pd.DataFrame, interval_minutes: float = 5.0) -> float:
    """Return the telemetry window length in hours (at least one interval)."""
    fallback = max(float(interval_minutes), 1.0) / 60.0
    if df.empty or "timestamp" not in df.columns:
        return fallback
    timestamps = pd.to_datetime(df["timestamp"])
    span = (timestamps.max() - timestamps.min()).total_seconds() / 3600.0
    return max(span + fallback, fallback)


def annualization_factor(df: pd.DataFrame, interval_minutes: float = 5.0) -> float:
    """Factor used to extrapolate a telemetry window to a full year."""
    return 8760.0 / period_hours(df, interval_minutes)


def _interval_hours(row: pd.Series, default_minutes: float) -> float:
    if "interval_minutes" in row.index and pd.notna(row["interval_minutes"]):
        return max(float(row["interval_minutes"]), 0.1) / 60.0
    return max(float(default_minutes), 0.1) / 60.0


def simulate_scenarios(
    df: pd.DataFrame,
    baselines: Dict[str, float],
    action_ids: Sequence[str],
    carbon_factor: float = 0.42,
    tariff: float = 8.0,
    interval_minutes: float = 5.0,
) -> Dict[str, object]:
    """Simulate baseline, current and optimized energy for a telemetry window.

    Args:
        df: Cleaned telemetry with ``timestamp``, ``asset_id``, ``power_w`` and
            ``occupancy_count`` columns.
        baselines: Mapping of asset id to baseline power in Watts.
        action_ids: Interventions to apply in the optimized scenario.
        carbon_factor: kg CO2e per kWh.
        tariff: Currency per kWh.
        interval_minutes: Fallback integration window when the dataframe has no
            ``interval_minutes`` column.

    Returns:
        A dictionary with headline totals, peak demand and a per-zone table.
    """
    selected = [
        _ALL_INTERVENTIONS[action_id]
        for action_id in dict.fromkeys(action_ids)
        if action_id in _ALL_INTERVENTIONS
    ]

    rows: List[Dict[str, object]] = []
    current_kwh = 0.0
    baseline_kwh = 0.0
    optimized_kwh = 0.0
    waste_kwh = 0.0
    current_by_zone: Dict[str, float] = {}
    baseline_by_zone: Dict[str, float] = {}
    optimized_by_zone: Dict[str, float] = {}

    for _, row in df.iterrows():
        asset_id = str(row["asset_id"])
        power = float(row["power_w"])
        occupancy = int(row["occupancy_count"])
        baseline = float(baselines.get(asset_id, 0.0))
        hours = _interval_hours(row, interval_minutes)

        # Combined reduction for every selected action that applies to this row.
        reduction = 0.0
        for action in selected:
            if action.zone_type != zone_type_for_asset(asset_id):
                continue
            if action.applies_when == "unoccupied" and occupancy > 0:
                continue
            reduction = 1.0 - (1.0 - reduction) * (1.0 - action.reduction_factor)

        optimized_power = max(0.0, power * (1.0 - reduction))
        row_current = power / 1000.0 * hours
        # Reference load: normal baseline while occupied, standby (OFF threshold)
        # while empty. This keeps the baseline an honest "what should have been
        # used" line instead of assuming full load in an empty building.
        reference_power = baseline if occupancy > 0 else 0.10 * baseline
        row_baseline = reference_power / 1000.0 * hours
        row_optimized = optimized_power / 1000.0 * hours

        current_kwh += row_current
        baseline_kwh += row_baseline
        optimized_kwh += row_optimized
        current_by_zone[asset_id] = current_by_zone.get(asset_id, 0.0) + row_current
        baseline_by_zone[asset_id] = baseline_by_zone.get(asset_id, 0.0) + row_baseline
        optimized_by_zone[asset_id] = (
            optimized_by_zone.get(asset_id, 0.0) + row_optimized
        )

        if occupancy == 0 and power > STATE_ACTIVE_THRESHOLD * baseline:
            waste_kwh += max(0.0, power - EXCESS_BASELINE_FACTOR * baseline) / 1000.0 * hours

        rows.append(
            {
                "timestamp": row["timestamp"],
                "asset_id": asset_id,
                "current_w": power,
                "optimized_w": optimized_power,
            }
        )

    if rows:
        power_df = pd.DataFrame(rows)
        peak_current_kw = (
            float(power_df.groupby("timestamp")["current_w"].sum().max()) / 1000.0
        )
        peak_optimized_kw = (
            float(power_df.groupby("timestamp")["optimized_w"].sum().max()) / 1000.0
        )
    else:
        peak_current_kw = 0.0
        peak_optimized_kw = 0.0

    savings_kwh = max(0.0, current_kwh - optimized_kwh)
    savings_co2e = savings_kwh * carbon_factor
    savings_cost = savings_kwh * tariff

    zone_rows: List[Dict[str, object]] = []
    for asset_id in sorted(current_by_zone):
        current = current_by_zone[asset_id]
        baseline = baseline_by_zone[asset_id]
        optimized = optimized_by_zone[asset_id]
        zone_savings = max(0.0, current - optimized)
        zone_rows.append(
            {
                "Asset ID": asset_id,
                "Zone": zone_type_for_asset(asset_id) or asset_id,
                "Baseline (kWh)": round(baseline, 4),
                "Current (kWh)": round(current, 4),
                "Optimized (kWh)": round(optimized, 4),
                "Savings (kWh)": round(zone_savings, 4),
                "Savings (%)": round(
                    (zone_savings / current * 100.0) if current > 0 else 0.0, 2
                ),
                "Savings (₹)": round(zone_savings * tariff, 2),
                "CO2e Avoided (kg)": round(zone_savings * carbon_factor, 4),
            }
        )

    return {
        "current_kwh": round(current_kwh, 4),
        "baseline_kwh": round(baseline_kwh, 4),
        "optimized_kwh": round(optimized_kwh, 4),
        "waste_kwh": round(waste_kwh, 4),
        "savings_kwh": round(savings_kwh, 4),
        "savings_pct": round(
            (savings_kwh / current_kwh * 100.0) if current_kwh > 0 else 0.0, 2
        ),
        "savings_cost_inr": round(savings_cost, 2),
        "savings_co2e_kg": round(savings_co2e, 4),
        "peak_current_kw": round(peak_current_kw, 4),
        "peak_optimized_kw": round(peak_optimized_kw, 4),
        "peak_reduction_pct": round(
            ((peak_current_kw - peak_optimized_kw) / peak_current_kw * 100.0)
            if peak_current_kw > 0
            else 0.0,
            2,
        ),
        "zone_table": pd.DataFrame(zone_rows),
        "actions": [action.action_id for action in selected],
        "period_hours": round(period_hours(df, interval_minutes), 3),
    }


def recommend_interventions(
    df: pd.DataFrame,
    baselines: Dict[str, float],
    carbon_factor: float = 0.42,
    tariff: float = 8.0,
    interval_minutes: float = 5.0,
) -> List[Dict[str, object]]:
    """Rank the default intervention for each zone by simulated savings.

    Each recommendation carries the simulated kWh/CO2e/₹ impact, a confidence
    label derived from whether the zone actually wastes energy while unoccupied,
    and a simple payback based on annualised savings.
    """
    factor = annualization_factor(df, interval_minutes)
    recommendations: List[Dict[str, object]] = []

    for asset_id, group in df.groupby("asset_id"):
        zone_type = zone_type_for_asset(str(asset_id))
        if zone_type is None:
            continue
        catalog = INTERVENTIONS.get(zone_type, [])
        if not catalog:
            continue
        primary = catalog[0]

        single = simulate_scenarios(
            group,
            baselines,
            [primary.action_id],
            carbon_factor=carbon_factor,
            tariff=tariff,
            interval_minutes=interval_minutes,
        )
        savings_kwh = float(single["savings_kwh"])
        savings_co2e = float(single["savings_co2e_kg"])
        savings_cost = float(single["savings_cost_inr"])
        waste_kwh = float(single["waste_kwh"])

        unoccupied_active = bool(
            (
                (group["occupancy_count"] == 0)
                & (group["power_w"] > STATE_ACTIVE_THRESHOLD * float(baselines.get(asset_id, 0.0)))
            ).any()
        )
        if unoccupied_active and waste_kwh > 0:
            confidence = "HIGH"
        elif savings_kwh > 0:
            confidence = "MEDIUM"
        else:
            confidence = "LOW"

        annual_savings_kwh = savings_kwh * factor
        annual_savings_inr = annual_savings_kwh * tariff
        payback_years = (
            round(primary.capex_inr / annual_savings_inr, 1)
            if annual_savings_inr > 0 and primary.capex_inr > 0
            else (0.0 if primary.capex_inr == 0 and annual_savings_inr > 0 else None)
        )

        recommendations.append(
            {
                "action_id": primary.action_id,
                "label": primary.label,
                "asset_id": str(asset_id),
                "zone_type": zone_type,
                "scope": primary.scope_label,
                "risk": primary.risk,
                "explanation": primary.explanation,
                "capex_inr": primary.capex_inr,
                "savings_kwh": round(savings_kwh, 4),
                "savings_co2e_kg": round(savings_co2e, 4),
                "savings_cost_inr": round(savings_cost, 2),
                "annual_savings_kwh": round(annual_savings_kwh, 1),
                "annual_savings_inr": round(annual_savings_inr, 0),
                "payback_years": payback_years,
                "confidence": confidence,
            }
        )

    recommendations.sort(key=lambda item: item["savings_co2e_kg"], reverse=True)
    return recommendations
