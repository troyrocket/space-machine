"""Data models for Space Machine multi-domain site analysis."""

from dataclasses import dataclass, field


@dataclass
class SpaceSite:
    """A candidate location for AI infrastructure in space."""
    name: str
    domain: str  # "leo", "moon", "mars"
    lat: float  # degrees (or reference latitude for LEO ground track)
    lon: float  # degrees (or RAAN for LEO)
    altitude_km: float  # orbital altitude (LEO) or surface elevation km

    # Universal scoring inputs (normalized 0-1 unless noted)
    solar_availability: float  # fraction of time with solar power
    temp_min_k: float  # Kelvin, coldest
    temp_max_k: float  # Kelvin, hottest
    earth_comm_availability: float  # fraction of time with Earth link
    surface_difficulty: float  # 0-1 (terrain/debris/dust risk)
    resource_proximity: float  # 0-1 (water ice, propellant, etc.)
    radiation_exposure: float  # 0-1, normalized (1 = worst)
    description: str
    region: str  # grouping label

    # LEO-specific
    inclination_deg: float = 0.0
    orbital_period_min: float = 0.0
    debris_risk: float = 0.0  # 0-1

    # Mars-specific
    dust_storm_risk: float = 0.0  # 0-1
    atmospheric_density: float = 0.0  # relative to Earth sea level


@dataclass
class Workload:
    """User's AI infrastructure requirements."""
    compute_pflops: float = 1.0
    storage_pb: float = 50.0
    workload_type: str = "archival"
    budget_usd: float = 2e9
    time_horizon_years: int = 10
    target_domain: str = "all"  # "leo", "moon", "mars", "all"
    priorities: dict = field(default_factory=lambda: {
        "power": 0.20,
        "cooling": 0.15,
        "communication": 0.20,
        "terrain": 0.10,
        "resource": 0.10,
        "radiation": 0.10,
        "cost": 0.15,
    })


@dataclass
class SiteScore:
    """Evaluation result for a candidate site."""
    site: SpaceSite
    total_score: float
    scores: dict  # individual dimension scores (0-100)
    cost_breakdown: dict
    total_cost: float
    highlights: list
    risks: list
