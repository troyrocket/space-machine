"""Candidate site databases for LEO, Moon, and Mars.

All data sourced from NASA missions, ESA studies, and peer-reviewed literature.
"""

from .models import SpaceSite

# =============================================================================
# LEO — Low Earth Orbit Configurations
# =============================================================================

LEO_SITES: list[SpaceSite] = [
    SpaceSite(
        name="ISS Orbit",
        domain="leo", lat=51.6, lon=0.0, altitude_km=408,
        solar_availability=0.66,  # ~34% in shadow per orbit
        temp_min_k=173, temp_max_k=373,  # -100°C to +100°C cycling
        earth_comm_availability=0.85,  # TDRS relay network
        surface_difficulty=0.3,  # proven assembly environment
        resource_proximity=0.7,  # ISS resupply infrastructure
        radiation_exposure=0.45,  # partial SAA exposure
        description="Proven crewed orbit. ISS heritage, existing logistics chain. "
                    "TDRS relay gives near-continuous comm. Moderate radiation "
                    "from South Atlantic Anomaly passages.",
        region="mid_inclination",
        inclination_deg=51.6, orbital_period_min=92.7, debris_risk=0.35,
    ),
    SpaceSite(
        name="Sun-Synchronous Orbit",
        domain="leo", lat=97.4, lon=0.0, altitude_km=600,
        solar_availability=0.92,  # nearly constant sun
        temp_min_k=173, temp_max_k=350,
        earth_comm_availability=0.70,  # polar ground stations
        surface_difficulty=0.25,
        resource_proximity=0.3,  # no resupply infra
        radiation_exposure=0.55,  # higher altitude, polar SAA
        description="Near-constant solar illumination, ideal for power-hungry AI workloads. "
                    "Passes over poles — good for polar ground stations. "
                    "Higher radiation at 600km altitude.",
        region="polar",
        inclination_deg=97.4, orbital_period_min=96.7, debris_risk=0.45,
    ),
    SpaceSite(
        name="Equatorial LEO",
        domain="leo", lat=0.0, lon=0.0, altitude_km=500,
        solar_availability=0.62,
        temp_min_k=173, temp_max_k=373,
        earth_comm_availability=0.90,  # equatorial ground stations
        surface_difficulty=0.20,
        resource_proximity=0.5,  # equatorial launch sites
        radiation_exposure=0.30,  # minimal SAA, lowest radiation
        description="Lowest radiation environment in LEO. Excellent ground station "
                    "coverage from equatorial sites. Cheapest delta-V from equatorial "
                    "launch pads (Kourou, Cape Canaveral).",
        region="equatorial",
        inclination_deg=0.0, orbital_period_min=94.6, debris_risk=0.30,
    ),
    SpaceSite(
        name="Starlink-Adjacent Orbit",
        domain="leo", lat=53.0, lon=0.0, altitude_km=550,
        solar_availability=0.64,
        temp_min_k=173, temp_max_k=373,
        earth_comm_availability=0.95,  # Starlink mesh relay
        surface_difficulty=0.20,
        resource_proximity=0.8,  # leverage Starlink logistics
        radiation_exposure=0.40,
        description="Co-orbital with Starlink constellation. Leverage existing "
                    "inter-satellite laser links for mesh networking. "
                    "Highest bandwidth potential via Starlink relay.",
        region="mid_inclination",
        inclination_deg=53.0, orbital_period_min=95.6, debris_risk=0.50,
    ),
    SpaceSite(
        name="High LEO",
        domain="leo", lat=28.5, lon=0.0, altitude_km=1200,
        solar_availability=0.70,
        temp_min_k=173, temp_max_k=350,
        earth_comm_availability=0.80,
        surface_difficulty=0.15,  # less debris at higher alt
        resource_proximity=0.2,
        radiation_exposure=0.60,  # closer to Van Allen belt
        description="Higher altitude reduces atmospheric drag — longer orbital life "
                    "without reboost. But closer to inner Van Allen belt increases "
                    "radiation. Wider ground coverage per orbit.",
        region="mid_inclination",
        inclination_deg=28.5, orbital_period_min=109.4, debris_risk=0.25,
    ),
    SpaceSite(
        name="Polar LEO",
        domain="leo", lat=90.0, lon=0.0, altitude_km=700,
        solar_availability=0.60,
        temp_min_k=173, temp_max_k=350,
        earth_comm_availability=0.65,  # polar stations only
        surface_difficulty=0.25,
        resource_proximity=0.3,
        radiation_exposure=0.50,
        description="Full Earth coverage — every ground point visible twice per day. "
                    "Ideal for global data collection and relay. Svalbard and "
                    "Antarctica ground stations provide polar passes.",
        region="polar",
        inclination_deg=90.0, orbital_period_min=98.8, debris_risk=0.40,
    ),
]

# =============================================================================
# MOON — Lunar Surface Sites (adapted from Moonbase)
# =============================================================================

MOON_SITES: list[SpaceSite] = [
    SpaceSite(
        name="Shackleton Crater Rim",
        domain="moon", lat=-89.9, lon=0.0, altitude_km=2.1,
        solar_availability=0.89,
        temp_min_k=40, temp_max_k=220,
        earth_comm_availability=0.72,
        surface_difficulty=0.75,  # 15° slope
        resource_proximity=0.95,  # confirmed water ice
        radiation_exposure=0.65,
        description="Prime south pole location. ~89% sunlight on rim. "
                    "Interior PSR with confirmed water ice (LCROSS 2009). "
                    "Adjacent PSR provides natural cooling at ~40K.",
        region="south_pole",
    ),
    SpaceSite(
        name="De Gerlache Crater Rim",
        domain="moon", lat=-88.5, lon=270.0, altitude_km=1.8,
        solar_availability=0.84,
        temp_min_k=50, temp_max_k=230,
        earth_comm_availability=0.68,
        surface_difficulty=0.60,
        resource_proximity=0.88,
        radiation_exposure=0.65,
        description="Connected ridge between Shackleton and de Gerlache craters. "
                    "Strong illumination, access to multiple PSRs. "
                    "NASA Artemis candidate landing site.",
        region="south_pole",
    ),
    SpaceSite(
        name="Connecting Ridge",
        domain="moon", lat=-89.4, lon=315.0, altitude_km=2.3,
        solar_availability=0.92,
        temp_min_k=45, temp_max_k=210,
        earth_comm_availability=0.65,
        surface_difficulty=0.50,
        resource_proximity=0.90,
        radiation_exposure=0.65,
        description="Highest illumination of any known lunar location (~92%). "
                    "Narrow ridge connecting Shackleton and de Gerlache. "
                    "NASA/ESA high-priority study site.",
        region="south_pole",
    ),
    SpaceSite(
        name="Malapert Mountain",
        domain="moon", lat=-86.0, lon=0.0, altitude_km=5.0,
        solar_availability=0.78,
        temp_min_k=90, temp_max_k=280,
        earth_comm_availability=0.90,
        surface_difficulty=0.40,
        resource_proximity=0.45,
        radiation_exposure=0.70,
        description="Highest peak near south pole. Excellent Earth line-of-sight. "
                    "Best communication relay point. Farther from water ice.",
        region="south_pole",
    ),
    SpaceSite(
        name="Peary Crater Rim",
        domain="moon", lat=88.6, lon=33.0, altitude_km=1.9,
        solar_availability=0.83,
        temp_min_k=50, temp_max_k=230,
        earth_comm_availability=0.70,
        surface_difficulty=0.45,
        resource_proximity=0.60,
        radiation_exposure=0.65,
        description="North pole site with good illumination. Less studied than "
                    "south pole but similar advantages.",
        region="north_pole",
    ),
    SpaceSite(
        name="Aristarchus Plateau",
        domain="moon", lat=23.7, lon=-47.4, altitude_km=2.0,
        solar_availability=0.50,
        temp_min_k=100, temp_max_k=390,
        earth_comm_availability=0.98,
        surface_difficulty=0.25,
        resource_proximity=0.05,
        radiation_exposure=0.75,
        description="Near-permanent Earth visibility — best communication site. "
                    "Extreme temperature swings. No water ice.",
        region="near_side",
    ),
    SpaceSite(
        name="Von Kármán Crater",
        domain="moon", lat=-45.5, lon=176.2, altitude_km=-2.0,
        solar_availability=0.50,
        temp_min_k=100, temp_max_k=380,
        earth_comm_availability=0.0,
        surface_difficulty=0.30,
        resource_proximity=0.10,
        radiation_exposure=0.80,
        description="Far side — Chang'e 4 landing site. Radio-quiet for astronomy. "
                    "Zero direct Earth comm, requires relay satellite.",
        region="far_side",
    ),
    SpaceSite(
        name="Mare Tranquillitatis",
        domain="moon", lat=0.7, lon=23.4, altitude_km=-1.5,
        solar_availability=0.50,
        temp_min_k=100, temp_max_k=400,
        earth_comm_availability=0.99,
        surface_difficulty=0.10,
        resource_proximity=0.0,
        radiation_exposure=0.80,
        description="Apollo 11 site. Extremely flat basalt plain, ideal construction. "
                    "Near-perfect Earth visibility. Extreme thermal cycling.",
        region="near_side",
    ),
]

# =============================================================================
# MARS — Martian Surface Sites
# =============================================================================

MARS_SITES: list[SpaceSite] = [
    SpaceSite(
        name="Jezero Crater",
        domain="mars", lat=18.4, lon=77.5, altitude_km=-2.6,
        solar_availability=0.55,  # Mars day ~24.6h, dust storms
        temp_min_k=130, temp_max_k=293,
        earth_comm_availability=0.35,  # 4-24 min delay, orbital relay
        surface_difficulty=0.40,
        resource_proximity=0.60,  # ancient river delta, subsurface water
        radiation_exposure=0.75,  # thin atmosphere, no magnetosphere
        description="Perseverance rover landing site. Ancient river delta with "
                    "subsurface water potential. Well-characterized terrain. "
                    "NASA's most studied Mars location.",
        region="northern_lowlands",
        dust_storm_risk=0.45, atmospheric_density=0.006,
    ),
    SpaceSite(
        name="Hellas Basin Floor",
        domain="mars", lat=-42.4, lon=70.5, altitude_km=-8.2,
        solar_availability=0.45,
        temp_min_k=150, temp_max_k=305,  # warmest spot on Mars
        earth_comm_availability=0.30,
        surface_difficulty=0.35,
        resource_proximity=0.50,
        radiation_exposure=0.55,  # thickest atmosphere = best shielding
        description="Deepest point on Mars (-8.2 km). Thickest atmosphere — "
                    "best natural radiation shielding and warmest temperatures. "
                    "Atmospheric pressure ~1.2 kPa (double Mars average).",
        region="southern_highlands",
        dust_storm_risk=0.60, atmospheric_density=0.012,
    ),
    SpaceSite(
        name="Valles Marineris (Coprates)",
        domain="mars", lat=-14.0, lon=-60.0, altitude_km=-5.0,
        solar_availability=0.50,
        temp_min_k=140, temp_max_k=300,
        earth_comm_availability=0.35,
        surface_difficulty=0.65,  # canyon walls
        resource_proximity=0.55,  # potential subsurface water
        radiation_exposure=0.60,  # canyon walls provide partial shielding
        description="Largest canyon in solar system. Canyon walls provide natural "
                    "radiation shielding. Potential geothermal energy. "
                    "Challenging terrain but unique advantages.",
        region="equatorial",
        dust_storm_risk=0.40, atmospheric_density=0.009,
    ),
    SpaceSite(
        name="North Polar Ice Cap (Planum Boreum)",
        domain="mars", lat=85.0, lon=0.0, altitude_km=-5.0,
        solar_availability=0.42,  # seasonal variation
        temp_min_k=143, temp_max_k=220,  # cold but stable
        earth_comm_availability=0.25,
        surface_difficulty=0.50,
        resource_proximity=0.95,  # massive water ice deposits
        radiation_exposure=0.70,
        description="Permanent water ice cap. Virtually unlimited water/oxygen "
                    "via electrolysis. Cold temperatures aid cooling. "
                    "Extreme seasonal light variation.",
        region="north_pole",
        dust_storm_risk=0.30, atmospheric_density=0.008,
    ),
    SpaceSite(
        name="Elysium Planitia",
        domain="mars", lat=4.5, lon=135.6, altitude_km=-2.9,
        solar_availability=0.55,
        temp_min_k=140, temp_max_k=290,
        earth_comm_availability=0.38,
        surface_difficulty=0.20,  # very flat
        resource_proximity=0.40,
        radiation_exposure=0.72,
        description="InSight lander site. Extremely flat volcanic plain. "
                    "Easiest construction environment on Mars. "
                    "Subsurface ice detected by radar.",
        region="equatorial",
        dust_storm_risk=0.50, atmospheric_density=0.006,
    ),
    SpaceSite(
        name="Pavonis Mons Base",
        domain="mars", lat=1.0, lon=-113.0, altitude_km=14.0,
        solar_availability=0.65,  # above most dust
        temp_min_k=150, temp_max_k=260,
        earth_comm_availability=0.40,
        surface_difficulty=0.55,
        resource_proximity=0.20,
        radiation_exposure=0.80,  # very thin atmosphere at altitude
        description="Equatorial shield volcano. High altitude above most dust storms. "
                    "Near-equatorial = ideal for space elevator anchor. "
                    "Known lava tubes for underground habitat.",
        region="equatorial",
        dust_storm_risk=0.15, atmospheric_density=0.002,
    ),
    SpaceSite(
        name="Gale Crater (Mt. Sharp)",
        domain="mars", lat=-5.4, lon=137.8, altitude_km=-4.5,
        solar_availability=0.52,
        temp_min_k=143, temp_max_k=293,
        earth_comm_availability=0.35,
        surface_difficulty=0.45,
        resource_proximity=0.65,  # extensive mineral/water evidence
        radiation_exposure=0.65,  # moderate depth provides some shielding
        description="Curiosity rover site. Extensive mineral and water evidence. "
                    "Most geologically characterized Mars site after Jezero. "
                    "Crater depth aids radiation shielding.",
        region="equatorial",
        dust_storm_risk=0.45, atmospheric_density=0.008,
    ),
    SpaceSite(
        name="Arcadia Planitia",
        domain="mars", lat=46.7, lon=-176.0, altitude_km=-3.5,
        solar_availability=0.48,
        temp_min_k=140, temp_max_k=260,
        earth_comm_availability=0.30,
        surface_difficulty=0.15,  # very flat
        resource_proximity=0.80,  # shallow subsurface ice confirmed
        radiation_exposure=0.70,
        description="SpaceX's candidate Starship landing site. Flat terrain, "
                    "shallow subsurface ice confirmed by MRO radar. "
                    "Logistically optimal for Starship missions.",
        region="northern_lowlands",
        dust_storm_risk=0.50, atmospheric_density=0.007,
    ),
]

# =============================================================================
# All sites combined
# =============================================================================

ALL_SITES = LEO_SITES + MOON_SITES + MARS_SITES


def get_sites_by_domain(domain: str) -> list[SpaceSite]:
    """Get all sites for a given domain."""
    return [s for s in ALL_SITES if s.domain == domain]


def get_site_by_name(name: str) -> SpaceSite | None:
    """Find a site by partial name match."""
    for s in ALL_SITES:
        if name.lower() in s.name.lower():
            return s
    return None
