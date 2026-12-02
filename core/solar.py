"""Solar PV and battery sizing for the Sustainable Energy Digital Twin.

The model is intentionally transparent and offline: it uses a specific-yield
approach (kWh per kWp per year) with explicit performance, degradation and tariff
assumptions, so every number can be explained to a judge or a facility manager.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional

# Monthly share of annual PV generation for a typical Indian location.
# Sums to 1.0; used only for the illustrative monthly chart.
MONTHLY_GENERATION_SHARE: List[float] = [
    0.075,  # Jan
    0.080,  # Feb
    0.095,  # Mar
    0.100,  # Apr
    0.105,  # May
    0.090,  # Jun
    0.080,  # Jul
    0.080,  # Aug
    0.085,  # Sep
    0.085,  # Oct
    0.075,  # Nov
    0.050,  # Dec
]

MONTH_LABELS: List[str] = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]


@dataclass(frozen=True)
class SolarConfig:
    """Economic and technical assumptions for a solar + battery study."""

    annual_consumption_kwh: float
    tariff_inr_per_kwh: float = 8.0
    export_tariff_inr_per_kwh: float = 3.0
    carbon_factor_kg_per_kwh: float = 0.42
    specific_yield_kwh_per_kwp: float = 1450.0
    performance_ratio: float = 0.80
    capex_per_kwp_inr: float = 55000.0
    battery_kwh: float = 0.0
    battery_capex_per_kwh_inr: float = 25000.0
    battery_depth_of_discharge: float = 0.90
    battery_roundtrip_efficiency: float = 0.90
    self_consumption_ratio: float = 0.55
    om_pct_of_capex: float = 0.01
    tariff_escalation: float = 0.03
    om_escalation: float = 0.02
    degradation_per_year: float = 0.005
    discount_rate: float = 0.08
    lifetime_years: int = 25


def size_from_area(
    roof_area_m2: float,
    usable_ratio: float = 0.75,
    watts_per_m2: float = 200.0,
) -> float:
    """Estimate installable DC capacity (kWp) from available roof area."""
    usable_area = max(0.0, float(roof_area_m2)) * max(0.0, min(1.0, float(usable_ratio)))
    return round(usable_area * max(0.0, float(watts_per_m2)) / 1000.0, 2)


def recommended_capacity(
    config: SolarConfig,
    max_kwp: float,
    target_offset: float = 0.60,
) -> float:
    """Size the array to offset a target share of annual consumption.

    The result is capped by the roof-limited ``max_kwp``. This avoids the common
    mistake of sizing purely for maximum generation, which wastes export tariffs
    and capital.
    """
    if max_kwp <= 0:
        return 0.0
    annual_yield_per_kwp = (
        config.specific_yield_kwh_per_kwp * config.performance_ratio
    )
    if annual_yield_per_kwp <= 0:
        return 0.0
    needed = (
        max(0.0, config.annual_consumption_kwh) * max(0.0, target_offset)
    ) / annual_yield_per_kwp
    return round(min(max_kwp, needed), 2)


def _npv(rate: float, cashflows: List[float]) -> float:
    return sum(cf / ((1.0 + rate) ** index) for index, cf in enumerate(cashflows))


def _irr(cashflows: List[float]) -> Optional[float]:
    """Bisection IRR that works on every NumPy version (np.irr was removed)."""
    if not cashflows or cashflows[0] >= 0:
        return None
    low, high = -0.90, 1.00
    low_value = _npv(low, cashflows)
    high_value = _npv(high, cashflows)
    if low_value * high_value > 0:
        return None
    for _ in range(200):
        mid = (low + high) / 2.0
        mid_value = _npv(mid, cashflows)
        if abs(mid_value) < 1e-6:
            return mid
        if low_value * mid_value <= 0:
            high = mid
            high_value = mid_value
        else:
            low = mid
            low_value = mid_value
    return (low + high) / 2.0


def simulate_solar(config: SolarConfig, capacity_kwp: float) -> Dict[str, object]:
    """Simulate a solar + battery investment over its lifetime.

    Args:
        config: Technical and economic assumptions.
        capacity_kwp: Installed DC capacity in kWp.

    Returns:
        Dictionary of annual, lifetime and cash-flow metrics plus a monthly
        generation profile for charting.
    """
    capacity = max(0.0, float(capacity_kwp))
    year1_generation = (
        capacity
        * max(0.0, config.specific_yield_kwh_per_kwp)
        * max(0.0, min(1.0, config.performance_ratio))
    )

    consumption = max(0.0, config.annual_consumption_kwh)
    self_consumed = min(
        year1_generation * max(0.0, min(1.0, config.self_consumption_ratio)),
        consumption,
    )

    # Battery shifts otherwise-exported energy into on-site consumption.
    battery_shift = 0.0
    if config.battery_kwh > 0:
        daily_usable = (
            config.battery_kwh
            * max(0.0, min(1.0, config.battery_depth_of_discharge))
            * max(0.0, min(1.0, config.battery_roundtrip_efficiency))
        )
        annual_battery_throughput = daily_usable * 365.0
        export_surplus = max(0.0, year1_generation - self_consumed)
        consumption_headroom = max(0.0, consumption - self_consumed)
        battery_shift = min(annual_battery_throughput, export_surplus, consumption_headroom)
        self_consumed += battery_shift

    exported = max(0.0, year1_generation - self_consumed)
    self_consumption_pct = (
        (self_consumed / year1_generation * 100.0) if year1_generation > 0 else 0.0
    )

    capex = capacity * max(0.0, config.capex_per_kwp_inr) + max(
        0.0, config.battery_kwh
    ) * max(0.0, config.battery_capex_per_kwh_inr)

    cashflows: List[float] = [-capex]
    lifetime_savings = 0.0
    annual_rows: List[Dict[str, float]] = []

    for year in range(1, max(1, config.lifetime_years) + 1):
        degradation = (1.0 - max(0.0, config.degradation_per_year)) ** (year - 1)
        generation = year1_generation * degradation
        self_share = (self_consumed / year1_generation) if year1_generation > 0 else 0.0
        self_year = generation * self_share
        export_year = max(0.0, generation - self_year)

        tariff = config.tariff_inr_per_kwh * (
            (1.0 + max(0.0, config.tariff_escalation)) ** (year - 1)
        )
        export_tariff = config.export_tariff_inr_per_kwh * (
            (1.0 + max(0.0, config.tariff_escalation)) ** (year - 1)
        )
        om = capex * max(0.0, config.om_pct_of_capex) * (
            (1.0 + max(0.0, config.om_escalation)) ** (year - 1)
        )

        bill_savings = self_year * tariff + export_year * export_tariff
        net = bill_savings - om
        lifetime_savings += net
        cashflows.append(net)

        annual_rows.append(
            {
                "Year": year,
                "Generation (kWh)": round(generation, 1),
                "Self-consumed (kWh)": round(self_year, 1),
                "Exported (kWh)": round(export_year, 1),
                "Bill savings (₹)": round(bill_savings, 0),
                "O&M (₹)": round(om, 0),
                "Net savings (₹)": round(net, 0),
            }
        )

    npv = _npv(max(0.0, config.discount_rate), cashflows)
    irr = _irr(cashflows)

    year1_bill_savings = (
        self_consumed * config.tariff_inr_per_kwh
        + exported * config.export_tariff_inr_per_kwh
    )
    year1_om = capex * max(0.0, config.om_pct_of_capex)
    year1_net = year1_bill_savings - year1_om
    payback_years = (capex / year1_net) if year1_net > 0 else None

    monthly_generation = [
        {
            "Month": MONTH_LABELS[index],
            "Generation (kWh)": round(year1_generation * share, 1),
        }
        for index, share in enumerate(MONTHLY_GENERATION_SHARE)
    ]

    cumulative = 0.0
    cashflow_chart: List[Dict[str, float]] = [{"Year": 0, "Cumulative cashflow (₹)": -round(capex, 0)}]
    for row in annual_rows:
        cumulative += float(row["Net savings (₹)"])
        cashflow_chart.append(
            {"Year": int(row["Year"]), "Cumulative cashflow (₹)": round(cumulative, 0)}
        )

    return {
        "capacity_kwp": round(capacity, 2),
        "annual_generation_kwh": round(year1_generation, 1),
        "self_consumed_kwh": round(self_consumed, 1),
        "exported_kwh": round(exported, 1),
        "battery_shift_kwh": round(battery_shift, 1),
        "self_consumption_pct": round(self_consumption_pct, 1),
        "annual_bill_savings_inr": round(year1_bill_savings, 0),
        "annual_om_inr": round(year1_om, 0),
        "annual_net_savings_inr": round(year1_net, 0),
        "annual_co2e_offset_kg": round(
            year1_generation * max(0.0, config.carbon_factor_kg_per_kwh), 1
        ),
        "capex_inr": round(capex, 0),
        "payback_years": round(payback_years, 1) if payback_years else None,
        "npv_inr": round(npv, 0),
        "irr_pct": round(irr * 100.0, 2) if irr is not None else None,
        "lifetime_net_savings_inr": round(lifetime_savings, 0),
        "lifetime_years": config.lifetime_years,
        "monthly_generation": monthly_generation,
        "annual_table": annual_rows,
        "cashflow_chart": cashflow_chart,
    }
