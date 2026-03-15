"""Physics and cost models for multi-domain AI infrastructure analysis.

Covers LEO orbital mechanics, lunar surface, and Martian surface environments.
All constants from NASA/NIST/ESA official sources.
"""

import math
from .models import SpaceSite

# =============================================================================
# Universal Constants
# =============================================================================

SOLAR_CONSTANT_1AU = 1361  # W/m² at 1 AU
STEFAN_BOLTZMANN = 5.67e-8  # W/(m²·K⁴)
SPEED_OF_LIGHT = 299792458  # m/s
EARTH_RADIUS_KM = 6371  # km
EARTH_MOON_DISTANCE = 384400e3  # meters
EARTH_MARS_DISTANCE_AVG = 225e9  # meters (average)
MOON_RADIUS_KM = 1737.4
MARS_RADIUS_KM = 3389.5

# Domain-specific constants
MARS_SOLAR_FRACTION = 0.431  # Mars gets 43.1% of Earth's solar (1.524 AU)
STARSHIP_COST_PER_KG_LEO = 100  # projected $/kg to LEO
STARSHIP_COST_PER_KG_MOON = 400  # projected $/kg to lunar surface
STARSHIP_COST_PER_KG_MARS = 800  # projected $/kg to Mars surface
STARSHIP_PAYLOAD_LEO = 150000  # kg
STARSHIP_PAYLOAD_MOON = 50000  # kg
STARSHIP_PAYLOAD_MARS = 100000  # kg to Mars surface


# =============================================================================
# Solar Power
# =============================================================================

def solar_power(site: SpaceSite, panel_area_m2: float,
                efficiency: float = 0.30) -> dict:
    """Calculate solar power availability for any domain."""
    # Adjust solar constant by distance from Sun
    if site.domain == "mars":
        solar_flux = SOLAR_CONSTANT_1AU * MARS_SOLAR_FRACTION
    else:  # LEO and Moon are ~1 AU
        solar_flux = SOLAR_CONSTANT_1AU

    peak_power = solar_flux * panel_area_m2 * efficiency
    avg_power = peak_power * site.solar_availability

    # Shadow duration estimation
    if site.domain == "leo":
        shadow_per_orbit_min = site.orbital_period_min * (1 - site.solar_availability)
        max_shadow_hours = shadow_per_orbit_min / 60
    elif site.domain == "moon":
        if abs(site.lat) > 85:
            max_shadow_hours = (1 - site.solar_availability) * 24 * 30
        else:
            max_shadow_hours = 14 * 24  # lunar night
    else:  # mars
        max_shadow_hours = 12.3 * (1 - site.solar_availability) / 0.5  # Mars night ~12.3h

    battery_kwh = peak_power * max_shadow_hours * 0.8 / 1000

    return {
        "solar_flux_w_m2": solar_flux,
        "peak_power_kw": peak_power / 1000,
        "avg_power_kw": avg_power / 1000,
        "max_shadow_hours": max_shadow_hours,
        "battery_kwh_needed": battery_kwh,
    }


# =============================================================================
# Cooling
# =============================================================================

def cooling_performance(site: SpaceSite, heat_load_kw: float,
                        radiator_temp_k: float = 350) -> dict:
    """Calculate thermal management performance.

    LEO/Moon: purely radiative (vacuum) P = εσA(T_hot⁴ - T_cold⁴)
    Mars: radiative + convective (thin CO2 atmosphere)
    """
    emissivity = 0.9
    t_cold = site.temp_min_k

    # Radiative cooling (all domains)
    power_per_m2 = emissivity * STEFAN_BOLTZMANN * (
        radiator_temp_k**4 - t_cold**4
    )

    # Mars gets bonus convective cooling from CO2 atmosphere
    if site.domain == "mars":
        # Convective heat transfer coefficient in thin CO2 ~2-5 W/(m²·K)
        h_conv = 3.0 * site.atmospheric_density / 0.006  # scale with density
        convective_per_m2 = h_conv * (radiator_temp_k - t_cold)
        total_per_m2 = power_per_m2 + convective_per_m2
    else:
        convective_per_m2 = 0
        total_per_m2 = power_per_m2

    radiator_area = (heat_load_kw * 1000) / max(total_per_m2, 1)
    radiator_mass = radiator_area * 7  # ~7 kg/m² deployable radiators

    return {
        "radiator_area_m2": radiator_area,
        "radiator_mass_kg": radiator_mass,
        "cold_sink_temp_k": t_cold,
        "radiative_w_m2": power_per_m2,
        "convective_w_m2": convective_per_m2,
        "total_w_m2": total_per_m2,
    }


# =============================================================================
# Communication
# =============================================================================

def communication_link(site: SpaceSite) -> dict:
    """Calculate Earth communication parameters."""
    if site.domain == "leo":
        # LEO: 1-10ms latency depending on altitude
        one_way_latency = (site.altitude_km * 1000) / SPEED_OF_LIGHT
        bandwidth_gbps = 10.0  # LEO optical downlink
        needs_relay = False
        relay_cost = 0
    elif site.domain == "moon":
        one_way_latency = EARTH_MOON_DISTANCE / SPEED_OF_LIGHT  # ~1.28s
        bandwidth_gbps = 1.2  # NASA LCRD demonstrated
        needs_relay = site.earth_comm_availability < 0.1
        relay_cost = 180e6 if needs_relay else 0
    else:  # mars
        one_way_latency = EARTH_MARS_DISTANCE_AVG / SPEED_OF_LIGHT  # ~750s = 12.5 min avg
        bandwidth_gbps = 0.1  # Mars laser comm (projected)
        needs_relay = True  # always need orbital relay at Mars
        relay_cost = 500e6  # Mars relay constellation

    data_per_day_tb = (bandwidth_gbps * 3600 * 24 *
                       site.earth_comm_availability / 8 / 1000)

    return {
        "one_way_latency_s": one_way_latency,
        "round_trip_latency_s": one_way_latency * 2,
        "bandwidth_gbps": bandwidth_gbps,
        "comm_availability": site.earth_comm_availability,
        "needs_relay": needs_relay,
        "relay_cost_usd": relay_cost,
        "data_transfer_tb_per_day": data_per_day_tb,
    }


# =============================================================================
# Radiation
# =============================================================================

def radiation_assessment(site: SpaceSite) -> dict:
    """Assess radiation environment and hardware impact."""
    if site.domain == "leo":
        # LEO: SAA hotspot, Van Allen proximity
        base_dose_msv_day = 0.5 * (1 + site.radiation_exposure)
        shielding_factor = 0.7  # spacecraft hull provides some shielding
    elif site.domain == "moon":
        # Moon: no magnetosphere, no atmosphere
        base_dose_msv_day = 0.7
        shielding_factor = 0.85 if site.altitude_km < -2 else 1.0
    else:  # mars
        # Mars: thin atmosphere provides partial shielding
        base_dose_msv_day = 0.6
        # Atmospheric shielding scales with density
        atm_shielding = 1.0 - (site.atmospheric_density / 0.012) * 0.25
        shielding_factor = atm_shielding

    annual_dose = base_dose_msv_day * 365 * shielding_factor
    rad_hardening_multiplier = 2.5 + site.radiation_exposure * 2.5

    return {
        "annual_dose_msv": annual_dose,
        "shielding_factor": shielding_factor,
        "hardware_cost_multiplier": rad_hardening_multiplier,
        "bit_flip_rate": site.radiation_exposure * 1e-6,
    }


# =============================================================================
# Cost Model
# =============================================================================

def estimate_cost(site: SpaceSite, storage_pb: float,
                  time_horizon_years: int = 10) -> dict:
    """Estimate total cost of ownership."""

    # Domain-specific launch economics
    if site.domain == "leo":
        cost_per_kg = STARSHIP_COST_PER_KG_LEO
        payload_capacity = STARSHIP_PAYLOAD_LEO
    elif site.domain == "moon":
        cost_per_kg = STARSHIP_COST_PER_KG_MOON
        payload_capacity = STARSHIP_PAYLOAD_MOON
    else:  # mars
        cost_per_kg = STARSHIP_COST_PER_KG_MARS
        payload_capacity = STARSHIP_PAYLOAD_MARS

    # Hardware
    num_racks = math.ceil(storage_pb / 0.5)
    hardware_mass = num_racks * 200
    rad_mult = 2.5 + site.radiation_exposure * 2.5
    hardware_cost = num_racks * 50000 * rad_mult

    # Power system
    power_per_rack_kw = 2.0
    total_power_kw = num_racks * power_per_rack_kw

    solar_flux = SOLAR_CONSTANT_1AU * (MARS_SOLAR_FRACTION if site.domain == "mars" else 1.0)
    panel_area = total_power_kw * 1000 / (solar_flux * 0.30 * max(site.solar_availability, 0.1))
    solar_mass = panel_area * 2.5
    solar_cost = total_power_kw * 400 * 1000

    # Battery
    if site.domain == "leo":
        battery_hours = 0.6  # ~36 min shadow per orbit
    elif site.domain == "moon":
        battery_hours = (1 - site.solar_availability) * 24 * 7
    else:
        battery_hours = 12.3  # one Mars night
    battery_kwh = total_power_kw * battery_hours
    battery_mass = battery_kwh * 4
    battery_cost = battery_kwh * 800

    # Cooling
    heat_kw = total_power_kw * 0.85
    cooling = cooling_performance(site, heat_kw)
    radiator_cost = cooling["radiator_mass_kg"] * 5000

    # Structure
    structure_mass = (hardware_mass + solar_mass + battery_mass) * 0.3
    structure_cost = structure_mass * 3000

    # Total mass
    total_mass = (hardware_mass + solar_mass + battery_mass +
                  cooling["radiator_mass_kg"] + structure_mass)

    # Launch
    num_launches = math.ceil(total_mass / payload_capacity)
    launch_cost = total_mass * cost_per_kg

    # Communication
    comm = communication_link(site)
    comm_cost = comm["relay_cost_usd"] + (50e6 if site.domain != "mars" else 200e6)

    # Operations
    if site.domain == "leo":
        ops_annual = 8e6
    elif site.domain == "moon":
        ops_annual = 12e6
    else:
        ops_annual = 20e6
    ops_cost = ops_annual * time_horizon_years

    # Insurance
    insurance = (launch_cost + hardware_cost) * 0.08

    total_cost = (launch_cost + hardware_cost + solar_cost + battery_cost +
                  radiator_cost + structure_cost + comm_cost + ops_cost + insurance)

    return {
        "launch": {"cost": launch_cost, "mass_kg": total_mass,
                   "num_launches": num_launches, "cost_per_kg": cost_per_kg},
        "hardware": {"cost": hardware_cost, "mass_kg": hardware_mass,
                     "num_racks": num_racks},
        "solar": {"cost": solar_cost, "mass_kg": solar_mass,
                  "area_m2": panel_area, "power_kw": total_power_kw},
        "battery": {"cost": battery_cost, "mass_kg": battery_mass,
                    "capacity_kwh": battery_kwh},
        "cooling": {"cost": radiator_cost, "mass_kg": cooling["radiator_mass_kg"],
                    "area_m2": cooling["radiator_area_m2"]},
        "structure": {"cost": structure_cost, "mass_kg": structure_mass},
        "communication": {"cost": comm_cost, "needs_relay": comm["needs_relay"]},
        "operations": {"cost": ops_cost, "annual": ops_annual},
        "insurance": {"cost": insurance},
        "total_cost": total_cost,
        "total_mass_kg": total_mass,
    }
