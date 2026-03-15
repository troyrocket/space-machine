"""Multi-criteria scoring engine for space AI infrastructure site evaluation."""

from .models import SpaceSite, Workload, SiteScore
from .physics import estimate_cost
from .sites import ALL_SITES, get_sites_by_domain


def _normalize(value: float, min_val: float, max_val: float) -> float:
    if max_val == min_val:
        return 50.0
    return max(0, min(100, (value - min_val) / (max_val - min_val) * 100))


def score_site(site: SpaceSite, workload: Workload) -> SiteScore:
    """Score a single site against workload requirements."""

    # Power: higher solar availability = better
    power_score = site.solar_availability * 100

    # Cooling: lower min temp = better cold sink
    cooling_score = _normalize(400 - site.temp_min_k, 0, 380)

    # Communication: higher Earth comm availability = better
    comm_score = site.earth_comm_availability * 100

    # Terrain/Surface: lower difficulty = better
    terrain_score = (1 - site.surface_difficulty) * 100

    # Resources: higher proximity = better
    resource_score = site.resource_proximity * 100

    # Radiation: lower exposure = better
    radiation_score = (1 - site.radiation_exposure) * 100

    # Cost
    cost_data = estimate_cost(site, workload.storage_pb, workload.time_horizon_years)
    cost_ratio = cost_data["total_cost"] / workload.budget_usd
    cost_score = max(0, min(100, (2 - cost_ratio) * 50))

    scores = {
        "power": round(power_score, 1),
        "cooling": round(cooling_score, 1),
        "communication": round(comm_score, 1),
        "terrain": round(terrain_score, 1),
        "resource": round(resource_score, 1),
        "radiation": round(radiation_score, 1),
        "cost": round(cost_score, 1),
    }

    # Weighted total
    weights = workload.priorities
    total = sum(scores[k] * weights.get(k, 0.1) for k in scores)
    total = round(total / sum(weights.values()), 1)

    # Generate highlights and risks
    highlights = []
    risks = []

    if power_score > 80:
        highlights.append(f"Excellent solar: {site.solar_availability*100:.0f}%")
    if cooling_score > 80:
        highlights.append(f"Superior cooling: {site.temp_min_k:.0f}K cold sink")
    if comm_score > 80:
        highlights.append(f"Strong Earth link: {site.earth_comm_availability*100:.0f}%")
    if resource_score > 80:
        highlights.append("Rich local resources")
    if terrain_score > 80:
        highlights.append("Easy construction environment")

    if power_score < 50:
        risks.append("Low solar — needs large battery bank")
    if comm_score < 20:
        risks.append("Minimal Earth comm — requires relay ($180M+)")
    if radiation_score < 30:
        risks.append("High radiation — rad-hardened hardware (4-5x cost)")
    if terrain_score < 40:
        risks.append("Difficult terrain/surface environment")
    if cost_ratio > 1.5:
        risks.append(f"Over budget: ~${cost_data['total_cost']/1e9:.1f}B vs ${workload.budget_usd/1e9:.1f}B")

    # Domain-specific highlights/risks
    if site.domain == "leo":
        if site.debris_risk > 0.4:
            risks.append(f"Elevated debris risk ({site.debris_risk*100:.0f}%)")
        if site.orbital_period_min < 95:
            highlights.append(f"Fast orbit: {site.orbital_period_min:.0f} min period")
    elif site.domain == "mars":
        if site.dust_storm_risk > 0.5:
            risks.append(f"High dust storm risk ({site.dust_storm_risk*100:.0f}%)")
        if site.atmospheric_density > 0.008:
            highlights.append("Thick atmosphere aids shielding & cooling")

    return SiteScore(
        site=site,
        total_score=total,
        scores=scores,
        cost_breakdown=cost_data,
        total_cost=cost_data["total_cost"],
        highlights=highlights,
        risks=risks,
    )


def evaluate_sites(workload: Workload, domain: str = "all") -> list[SiteScore]:
    """Evaluate and rank sites, optionally filtered by domain."""
    if domain == "all":
        sites = ALL_SITES
    else:
        sites = get_sites_by_domain(domain)

    results = [score_site(site, workload) for site in sites]
    results.sort(key=lambda r: r.total_score, reverse=True)
    return results


def format_score_bar(score: float, width: int = 10) -> str:
    filled = round(score / 100 * width)
    return "█" * filled + "░" * (width - filled)


def format_cost(amount: float) -> str:
    if amount >= 1e9:
        return f"${amount/1e9:.1f}B"
    elif amount >= 1e6:
        return f"${amount/1e6:.0f}M"
    return f"${amount/1e3:.0f}K"


DOMAIN_EMOJI = {"leo": "🛰️", "moon": "🌙", "mars": "🔴"}
DOMAIN_LABEL = {"leo": "LEO", "moon": "MOON", "mars": "MARS"}


def print_results(results: list[SiteScore], top_n: int = 5):
    """Print formatted results to terminal."""
    print("\n" + "=" * 65)
    print("  🚀 SPACE MACHINE — Multi-Domain AI Infrastructure Analysis")
    print("=" * 65)

    for i, r in enumerate(results[:top_n]):
        site = r.site
        medals = ["🥇", "🥈", "🥉"] + [f"{j+4}." for j in range(20)]
        medal = medals[i]
        domain_tag = f"{DOMAIN_EMOJI.get(site.domain, '')} {DOMAIN_LABEL.get(site.domain, site.domain)}"

        print(f"\n{medal} {site.name}  [{domain_tag}]")
        if site.domain == "leo":
            print(f"   Altitude: {site.altitude_km:.0f} km | "
                  f"Inclination: {site.inclination_deg:.1f}° | "
                  f"Period: {site.orbital_period_min:.1f} min")
        else:
            ns = 'S' if site.lat < 0 else 'N'
            ew = 'W' if site.lon < 0 else 'E'
            print(f"   ({abs(site.lat):.1f}°{ns}, {abs(site.lon):.1f}°{ew}) "
                  f"— {site.region.replace('_', ' ').title()}")

        print(f"   Overall Score: {r.total_score:.0f}/100")
        print()
        print(f"   Solar Power:    {format_score_bar(r.scores['power'])} {r.scores['power']:.0f}")
        print(f"   Cooling:        {format_score_bar(r.scores['cooling'])} {r.scores['cooling']:.0f}")
        print(f"   Communication:  {format_score_bar(r.scores['communication'])} {r.scores['communication']:.0f}")
        print(f"   Terrain:        {format_score_bar(r.scores['terrain'])} {r.scores['terrain']:.0f}")
        print(f"   Resources:      {format_score_bar(r.scores['resource'])} {r.scores['resource']:.0f}")
        print(f"   Radiation:      {format_score_bar(r.scores['radiation'])} {r.scores['radiation']:.0f}")
        print(f"   Cost:           {format_score_bar(r.scores['cost'])} {r.scores['cost']:.0f}")
        print()
        print(f"   Estimated TCO:  {format_cost(r.total_cost)} "
              f"({r.cost_breakdown['launch']['num_launches']} launches)")

        if r.highlights:
            print(f"   ✅ {' | '.join(r.highlights[:3])}")
        if r.risks:
            print(f"   ⚠️  {' | '.join(r.risks[:2])}")

    print("\n" + "-" * 65)
    # Summary by domain
    domains_seen = set()
    for r in results:
        d = r.site.domain
        if d not in domains_seen:
            domain_results = [x for x in results if x.site.domain == d]
            best = domain_results[0]
            print(f"  {DOMAIN_EMOJI.get(d, '')} Best {DOMAIN_LABEL.get(d, d)}: "
                  f"{best.site.name} (Score: {best.total_score:.0f}/100)")
            domains_seen.add(d)
    print("-" * 65)
