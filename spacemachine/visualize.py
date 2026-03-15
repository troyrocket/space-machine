"""Generate interactive 3D multi-domain visualization using CesiumJS.

Three domains with proper 3D terrain:
- LEO: Earth (WGS84) + Cesium World Terrain + orbital rings
- Moon: Moon ellipsoid + NASA LRO Moon Terrain (asset 2684829)
- Mars: Mars ellipsoid + tinted globe
"""

import json
from .models import SiteScore


def _score_to_color(score: float) -> dict:
    if score < 50:
        r = 255
        g = int(score / 50 * 255)
    else:
        r = int((100 - score) / 50 * 255)
        g = 255
    return {"r": r, "g": g, "b": 0, "a": 200}


def _format_cost(amount: float) -> str:
    if amount >= 1e9:
        return f"${amount/1e9:.1f}B"
    elif amount >= 1e6:
        return f"${amount/1e6:.0f}M"
    return f"${amount/1e3:.0f}K"


def generate_html(results: list[SiteScore], output_path: str = "space_machine_analysis.html",
                  cesium_token: str = ""):
    """Generate standalone HTML with multi-domain 3D visualization."""

    sites_data = []
    for i, r in enumerate(results):
        sites_data.append({
            "name": r.site.name,
            "domain": r.site.domain,
            "lat": r.site.lat,
            "lon": r.site.lon,
            "altitude_km": r.site.altitude_km,
            "score": round(r.total_score, 1),
            "scores": r.scores,
            "rank": i + 1,
            "region": r.site.region,
            "description": r.site.description,
            "cost": r.total_cost,
            "cost_formatted": _format_cost(r.total_cost),
            "highlights": r.highlights,
            "risks": r.risks,
            "color": _score_to_color(r.total_score),
            "cost_breakdown": {
                "launch": r.cost_breakdown["launch"]["cost"],
                "hardware": r.cost_breakdown["hardware"]["cost"],
                "solar": r.cost_breakdown["solar"]["cost"],
                "comm": r.cost_breakdown["communication"]["cost"],
                "ops": r.cost_breakdown["operations"]["cost"],
                "num_launches": r.cost_breakdown["launch"]["num_launches"],
                "total_mass_kg": r.cost_breakdown["total_mass_kg"],
                "cost_per_kg": r.cost_breakdown["launch"]["cost_per_kg"],
            },
            "inclination_deg": r.site.inclination_deg,
            "orbital_period_min": r.site.orbital_period_min,
        })

    sites_json = json.dumps(sites_data)
    html = _HTML_TEMPLATE.replace("/*__SITES_DATA__*/[]", sites_json)
    if cesium_token:
        html = html.replace("__CESIUM_TOKEN__", cesium_token)

    with open(output_path, "w") as f:
        f.write(html)

    return output_path


_HTML_TEMPLATE = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Space Machine — Multi-Domain AI Infrastructure</title>
<script src="https://cesium.com/downloads/cesiumjs/releases/1.139.1/Build/Cesium/Cesium.js"></script>
<link href="https://cesium.com/downloads/cesiumjs/releases/1.139.1/Build/Cesium/Widgets/widgets.css" rel="stylesheet">
<link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    background: #000;
    color: #e0e0e0;
    font-family: 'Space Mono', -apple-system, monospace;
    overflow: hidden;
    height: 100vh;
  }
  #cesiumContainer { position: absolute; top: 0; left: 0; right: 0; bottom: 0; }

  .cesium-viewer-toolbar,
  .cesium-viewer-animationContainer,
  .cesium-viewer-timelineContainer,
  .cesium-viewer-fullscreenContainer,
  .cesium-viewer-infoBoxContainer,
  .cesium-viewer-selectionIndicatorContainer,
  .cesium-viewer-bottom { display: none !important; }
  .cesium-widget-credits { opacity: 0.15 !important; font-size: 7px !important; }

  /* Header */
  #header {
    position: absolute; top: 16px; left: 50%;
    transform: translateX(-50%);
    text-align: center; z-index: 10; pointer-events: none;
    opacity: 0; animation: fadeUp 0.8s ease 0.3s forwards;
  }
  @keyframes fadeUp {
    from { opacity: 0; transform: translateX(-50%) translateY(10px); }
    to { opacity: 1; transform: translateX(-50%) translateY(0); }
  }
  @keyframes fadeIn {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
  }
  #header h1 {
    font-size: 42px; font-weight: 700; letter-spacing: 18px;
    color: #fff; text-transform: uppercase;
    font-family: 'Orbitron', sans-serif;
    text-shadow: 0 0 80px rgba(100,180,255,0.5), 0 0 30px rgba(100,180,255,0.2);
  }
  #header .subtitle {
    font-size: 10px; color: #667; letter-spacing: 4px;
    margin-top: 4px; text-transform: uppercase;
  }

  /* Domain tabs — minimal icon pills, expand on hover */
  #domain-tabs {
    position: absolute; top: 20px; left: 20px;
    display: flex; flex-direction: column; gap: 4px; z-index: 10;
    opacity: 0; animation: fadeIn 0.6s ease 0.5s forwards;
  }
  .domain-tab {
    width: 38px; height: 38px;
    padding: 0;
    background: rgba(12,12,24,0.85);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 10px; color: #556; font-size: 16px;
    cursor: pointer; transition: all 0.3s ease;
    font-family: 'Orbitron', sans-serif;
    backdrop-filter: blur(12px);
    display: flex; align-items: center; justify-content: flex-start;
    overflow: hidden; white-space: nowrap;
    padding-left: 10px;
  }
  .domain-tab .tab-label {
    font-size: 9px; letter-spacing: 2px; margin-left: 8px;
    opacity: 0; transition: opacity 0.2s; color: inherit;
  }
  .domain-tab:hover {
    width: 120px;
    border-color: rgba(255,255,255,0.2); color: #aab;
  }
  .domain-tab:hover .tab-label { opacity: 1; }
  .domain-tab.active-leo { border-color: #64b4ff; color: #64b4ff; background: rgba(100,180,255,0.08); }
  .domain-tab.active-moon { border-color: #fbbf24; color: #fbbf24; background: rgba(251,191,36,0.08); }
  .domain-tab.active-mars { border-color: #ff6b6b; color: #ff6b6b; background: rgba(255,107,107,0.08); }
  .domain-tab.active-leo:hover, .domain-tab.active-moon:hover, .domain-tab.active-mars:hover {
    box-shadow: 0 0 16px rgba(100,180,255,0.12);
  }

  /* Right panel */
  #panel {
    position: absolute; top: 0; right: 0; width: 320px;
    background: rgba(6,6,14,0.94);
    border-left: 1px solid rgba(100,180,255,0.12);
    z-index: 10;
    backdrop-filter: blur(16px);
    max-height: 100vh; overflow-y: auto;
    opacity: 0; animation: fadeIn 0.8s ease 0.8s forwards;
    transition: width 0.3s ease;
  }
  #panel.collapsed { width: 0; overflow: hidden; border-left: none; }
  #panel::-webkit-scrollbar { width: 3px; }
  #panel::-webkit-scrollbar-thumb { background: #222; border-radius: 2px; }
  #panel-header {
    padding: 14px 18px 10px;
    border-bottom: 1px solid rgba(100,180,255,0.06);
    position: sticky; top: 0;
    background: rgba(6,6,14,0.98); z-index: 1;
    display: flex; justify-content: space-between; align-items: center;
    min-width: 320px;
  }
  #panel h2 {
    font-size: 10px; font-weight: 600; letter-spacing: 3px;
    text-transform: uppercase; font-family: 'Orbitron', sans-serif;
  }
  #panel-toggle {
    background: none; border: 1px solid rgba(100,180,255,0.15);
    color: #667; font-size: 14px; cursor: pointer;
    width: 24px; height: 24px; border-radius: 6px;
    display: flex; align-items: center; justify-content: center;
    transition: all 0.2s;
  }
  #panel-toggle:hover { border-color: rgba(100,180,255,0.4); color: #aab; }
  #panel-open {
    position: absolute; top: 16px; right: 16px; z-index: 11;
    background: rgba(12,12,24,0.9); border: 1px solid rgba(100,180,255,0.15);
    color: #64b4ff; font-size: 10px; cursor: pointer;
    padding: 8px 14px; border-radius: 8px;
    font-family: inherit; letter-spacing: 2px;
    transition: all 0.2s; display: none;
  }
  #panel-open:hover { border-color: rgba(100,180,255,0.4); }
  #panel-open.visible { display: block; }
  #panel-body { padding: 12px 18px 18px; }
  #panel h3 { font-size: 14px; font-weight: 700; color: #fff; margin-bottom: 2px; }
  .coords { font-size: 10px; color: #556; margin-bottom: 8px; font-family: 'Space Mono', monospace; }
  .description { font-size: 11px; color: #889; line-height: 1.6; margin-bottom: 14px; }

  .total-score {
    text-align: center; margin: 12px 0; padding: 14px;
    border-radius: 10px; border: 1px solid rgba(100,180,255,0.08);
  }
  .total-score .number {
    font-size: 44px; font-weight: 700; font-family: 'Orbitron', sans-serif;
    line-height: 1;
  }
  .total-score .label { font-size: 9px; color: #556; letter-spacing: 3px; text-transform: uppercase; margin-top: 4px; }

  .score-row { display: flex; align-items: center; margin-bottom: 4px; font-size: 11px; }
  .score-label { width: 95px; color: #778; font-size: 10px; }
  .score-bar-bg { flex: 1; height: 6px; background: rgba(255,255,255,0.04); border-radius: 3px; overflow: hidden; margin: 0 8px; }
  .score-bar-fill { height: 100%; border-radius: 3px; transition: width 0.8s cubic-bezier(0.4,0,0.2,1); }
  .score-value { width: 24px; text-align: right; color: #99a; font-size: 10px; font-family: 'Space Mono', monospace; }

  .tag { display: inline-block; padding: 2px 8px; border-radius: 10px; font-size: 9px; margin: 2px; }
  .tag-good { background: rgba(0,255,100,0.08); color: #4eda8a; border: 1px solid rgba(0,255,100,0.15); }
  .tag-risk { background: rgba(255,100,0,0.08); color: #e8844a; border: 1px solid rgba(255,100,0,0.15); }

  .cost-section { margin-top: 14px; padding-top: 12px; border-top: 1px solid rgba(255,255,255,0.04); }
  .cost-row { display: flex; justify-content: space-between; font-size: 10px; margin-bottom: 3px; }
  .cost-row .cost-label { color: #667; }
  .cost-row .cost-value { color: #aab; font-family: 'Space Mono', monospace; }
  .cost-row.total { color: #fff; font-weight: 600; font-size: 12px; margin-top: 6px; padding-top: 6px; border-top: 1px solid rgba(255,255,255,0.08); }
  .cost-row.total .cost-label, .cost-row.total .cost-value { color: #fff; }

  #radar-canvas { display: block; margin: 8px auto; }

  /* Site list */
  #site-list {
    position: absolute; bottom: 16px; left: 0; right: 0;
    display: flex; gap: 4px; z-index: 10;
    flex-wrap: wrap; justify-content: center;
    padding: 0 16px;
    opacity: 0; animation: fadeIn 0.8s ease 1s forwards;
  }
  .site-btn {
    padding: 5px 12px;
    background: rgba(12,12,24,0.9);
    border: 1px solid rgba(100,180,255,0.1);
    border-radius: 16px; color: #778; font-size: 10px;
    cursor: pointer; transition: all 0.25s ease;
    font-family: inherit; white-space: nowrap;
  }
  .site-btn:hover { border-color: rgba(100,180,255,0.4); color: #ccc; transform: translateY(-1px); }
  .site-btn.active { border-color: #64b4ff; color: #64b4ff; background: rgba(100,180,255,0.08); box-shadow: 0 0 12px rgba(100,180,255,0.15); }
  .site-btn .rank { font-weight: 700; margin-right: 3px; }
  .site-btn .score-badge { display: inline-block; margin-left: 4px; padding: 1px 4px; border-radius: 6px; font-size: 8px; font-weight: 600; font-family: 'Space Mono', monospace; }

  /* Zoom bar */
  #zoom-bar {
    position: absolute; left: 16px; bottom: 60px;
    z-index: 10; display: flex; flex-direction: column; align-items: center; gap: 6px;
    opacity: 0; animation: fadeIn 0.8s ease 1.2s forwards;
  }
  #zoom-bar button {
    width: 32px; height: 32px; border-radius: 8px;
    background: rgba(12,12,24,0.9); border: 1px solid rgba(100,180,255,0.12);
    color: #889; font-size: 18px; cursor: pointer;
    display: flex; align-items: center; justify-content: center;
    transition: all 0.2s; font-family: inherit;
  }
  #zoom-bar button:hover { border-color: rgba(100,180,255,0.4); color: #ccc; }
  #zoom-slider {
    -webkit-appearance: none; appearance: none;
    width: 6px; height: 180px;
    writing-mode: vertical-lr; direction: rtl;
    background: transparent; cursor: pointer;
  }
  #zoom-slider::-webkit-slider-runnable-track { width: 4px; height: 180px; background: rgba(100,180,255,0.08); border-radius: 2px; border: 1px solid rgba(100,180,255,0.1); }
  #zoom-slider::-webkit-slider-thumb { -webkit-appearance: none; width: 14px; height: 14px; border-radius: 50%; background: #64b4ff; border: 2px solid rgba(255,255,255,0.3); cursor: grab; margin-left: -5px; box-shadow: 0 0 8px rgba(100,180,255,0.4); }
  #zoom-label { font-size: 8px; color: #556; letter-spacing: 1px; writing-mode: vertical-rl; }

  /* Reference info cards — draggable */
  #ref-info {
    position: absolute; top: 260px; left: 16px;
    z-index: 10; display: flex; flex-direction: column; gap: 8px;
    opacity: 0; animation: fadeIn 0.8s ease 1.2s forwards;
    cursor: grab;
  }
  #ref-info.dragging { cursor: grabbing; opacity: 0.9; }
  .ref-card {
    background: rgba(6,6,14,0.92);
    border: 1px solid rgba(100,180,255,0.1);
    border-radius: 8px; padding: 10px 14px;
    backdrop-filter: blur(12px); min-width: 190px;
  }
  .ref-card h4 { font-size: 10px; letter-spacing: 2px; text-transform: uppercase; margin-bottom: 6px; }
  .ref-card .ref-stat { font-size: 10px; color: #889; margin-bottom: 2px; display: flex; justify-content: space-between; }
  .ref-card .ref-stat span { color: #bbc; font-family: 'Space Mono', monospace; }

  /* Token overlay */
  #token-overlay {
    position: absolute; top: 0; left: 0; right: 0; bottom: 0;
    background: rgba(0,0,0,0.96); z-index: 1000;
    display: flex; align-items: center; justify-content: center;
  }
  #token-overlay.hidden { display: none; }
  #token-box {
    background: rgba(12,12,22,0.98); border: 1px solid rgba(100,180,255,0.15);
    border-radius: 14px; padding: 44px; max-width: 480px; text-align: center;
  }
  #token-box h2 {
    font-size: 24px; font-weight: 900; margin-bottom: 6px;
    letter-spacing: 8px; text-transform: uppercase;
    font-family: 'Orbitron', sans-serif;
    background: linear-gradient(135deg, #64b4ff, #a855f7, #ff6b6b);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  }
  #token-box .sub { font-size: 10px; color: #445; letter-spacing: 3px; margin-bottom: 28px; }
  #token-box p { color: #778; font-size: 12px; line-height: 1.8; margin-bottom: 24px; text-align: left; }
  #token-box a { color: #64b4ff; text-decoration: none; }
  #token-input {
    width: 100%; padding: 12px 16px; background: rgba(255,255,255,0.03);
    border: 1px solid rgba(100,180,255,0.15); border-radius: 8px;
    color: #fff; font-family: 'Space Mono', monospace; font-size: 12px; margin-bottom: 16px;
  }
  #token-input:focus { outline: none; border-color: rgba(100,180,255,0.4); }
  #token-submit {
    padding: 12px 36px;
    background: linear-gradient(135deg, rgba(100,180,255,0.15), rgba(168,85,247,0.1));
    border: 1px solid rgba(100,180,255,0.25); border-radius: 8px;
    color: #64b4ff; font-family: 'Orbitron', sans-serif; font-size: 12px; cursor: pointer;
    letter-spacing: 3px; transition: all 0.3s;
  }
  #token-submit:hover { transform: translateY(-1px); background: linear-gradient(135deg, rgba(100,180,255,0.25), rgba(168,85,247,0.15)); }

  /* Loading */
  #loading {
    position: absolute; top: 50%; left: 50%;
    transform: translate(-50%, -50%);
    z-index: 9; text-align: center; pointer-events: none;
  }
  #loading.hidden { display: none; }
  .loader { width: 40px; height: 40px; border: 2px solid rgba(100,180,255,0.1); border-top-color: #64b4ff; border-radius: 50%; animation: spin 1s linear infinite; margin: 0 auto 12px; }
  @keyframes spin { to { transform: rotate(360deg); } }
  #loading p { font-size: 11px; color: #556; letter-spacing: 2px; }

  /* (overview is now inside tabs) */
</style>
</head>
<body>

<div id="token-overlay">
  <div id="token-box">
    <h2>Space Machine</h2>
    <div class="sub">Multi-Domain AI Infrastructure</div>
    <p>
      This visualization uses <strong>CesiumJS</strong> with NASA terrain data for Earth, Moon, and Mars.<br><br>
      1. Go to <a href="https://ion.cesium.com/signup" target="_blank">ion.cesium.com/signup</a> (free)<br>
      2. Copy your default access token<br>
      3. Paste below to launch
    </p>
    <input type="text" id="token-input" placeholder="eyJhb...">
    <br>
    <button id="token-submit">LAUNCH</button>
  </div>
</div>

<div id="cesiumContainer"></div>

<div id="loading">
  <div class="loader"></div>
  <p id="loading-text">Loading Earth Terrain...</p>
</div>

<div id="header">
  <h1>SPACE MACHINE</h1>
  <div class="subtitle">Multi-Domain AI Infrastructure &middot; LEO &middot; Moon &middot; Mars</div>
</div>

<div id="domain-tabs">
  <div class="domain-tab active-leo" data-domain="leo" onclick="switchDomain('leo')">&#x1F6F0;&#xFE0F;<span class="tab-label">LEO</span></div>
  <div class="domain-tab" data-domain="moon" onclick="switchDomain('moon')">&#x1F315;<span class="tab-label">MOON</span></div>
  <div class="domain-tab" data-domain="mars" onclick="switchDomain('mars')">&#x1F534;<span class="tab-label">MARS</span></div>
  <div style="height:1px;background:rgba(255,255,255,0.06);margin:4px 4px"></div>
  <div class="domain-tab" data-domain="overview" onclick="flyOverview()" style="font-size:14px">&#x2699;&#xFE0F;<span class="tab-label">OVERVIEW</span></div>
</div>

<div id="ref-info"></div>

<!-- overview is now in tabs -->

<!-- Zoom bar -->
<div id="zoom-bar">
  <button id="zoom-in" title="Zoom In">+</button>
  <input type="range" id="zoom-slider" min="0" max="100" value="30">
  <button id="zoom-out" title="Zoom Out">&minus;</button>
  <div id="zoom-label">ALTITUDE</div>
</div>

<button id="panel-open" onclick="openPanel()">ANALYSIS</button>

<div id="panel" class="collapsed">
  <div id="panel-header">
    <h2 id="panel-title">Site Analysis</h2>
    <button id="panel-toggle" onclick="togglePanel()">&minus;</button>
  </div>
  <div id="panel-body">
    <p style="color:#556; font-size:11px; padding: 20px 0;">Select a site to view analysis</p>
  </div>
</div>

<div id="site-list"></div>

<script>
var SITES = /*__SITES_DATA__*/[];
var EMBEDDED_TOKEN = '__CESIUM_TOKEN__';
var NO_TOKEN_MARKER = '__CESIUM' + '_TOKEN__';
var currentViewer = null;
var currentDomain = 'leo';
var cesiumToken = '';

// Domain config
var DOMAIN_COLORS = { leo: '#64b4ff', moon: '#fbbf24', mars: '#ff6b6b' };
var DOMAIN_ICONS = { leo: '\u{1F6F0}\uFE0F', moon: '\u{1F319}', mars: '\u{1F534}' };
var DOMAIN_LABELS = { leo: 'LOW EARTH ORBIT', moon: 'LUNAR SURFACE', mars: 'MARS SURFACE' };
var SCORE_DIMS = [
  ['Solar Power', 'power', '#ffaa00'],
  ['Cooling', 'cooling', '#00ccff'],
  ['Comms', 'communication', '#44ff88'],
  ['Terrain', 'terrain', '#bb88ff'],
  ['Resources', 'resource', '#00ffcc'],
  ['Radiation', 'radiation', '#ff6644'],
  ['Cost', 'cost', '#ffdd00']
];

// Group & rank sites by domain
var sitesByDomain = { leo: [], moon: [], mars: [] };
SITES.forEach(function(s) { if (sitesByDomain[s.domain]) sitesByDomain[s.domain].push(s); });
Object.keys(sitesByDomain).forEach(function(d) {
  sitesByDomain[d].sort(function(a, b) { return b.score - a.score; });
  sitesByDomain[d].forEach(function(s, i) { s.domainRank = i + 1; });
});

function formatCost(amount) {
  if (amount >= 1e9) return '$' + (amount/1e9).toFixed(1) + 'B';
  if (amount >= 1e6) return '$' + (amount/1e6).toFixed(0) + 'M';
  return '$' + Math.round(amount).toLocaleString();
}

// ================================================================
// TOKEN FLOW
// ================================================================
document.getElementById('token-submit').addEventListener('click', function() {
  var token = document.getElementById('token-input').value.trim();
  if (token) launchApp(token);
});
document.getElementById('token-input').addEventListener('keydown', function(e) {
  if (e.key === 'Enter') {
    var token = this.value.trim();
    if (token) launchApp(token);
  }
});

// Auto-launch if token embedded
if (EMBEDDED_TOKEN && EMBEDDED_TOKEN !== NO_TOKEN_MARKER) {
  document.getElementById('token-overlay').classList.add('hidden');
  launchApp(EMBEDDED_TOKEN);
}

function launchApp(token) {
  cesiumToken = token;
  document.getElementById('token-overlay').classList.add('hidden');
  Cesium.Ion.defaultAccessToken = token;
  console.log('[SM] Token set, launching LEO...');
  switchDomain('leo').catch(function(err) {
    console.error('[SM] Launch error:', err);
    // Show error on page
    document.getElementById('loading').innerHTML =
      '<p style="color:#ff6644;font-size:12px">Error: ' + err.message + '</p>';
  });
}

// ================================================================
// VIEWER MANAGEMENT — destroy & recreate per domain
// ================================================================
async function createViewer(domain) {
  // Destroy existing
  if (currentViewer) {
    currentViewer.destroy();
    currentViewer = null;
  }

  var loadingEl = document.getElementById('loading');
  var loadingText = document.getElementById('loading-text');
  loadingEl.classList.remove('hidden');

  var viewer;

  if (domain === 'leo') {
    loadingText.textContent = 'Loading Earth...';
    console.log('[SM] Creating Earth/LEO viewer...');

    // Reset to Earth ellipsoid (critical if switching from Moon/Mars)
    Cesium.Ellipsoid.default = Cesium.Ellipsoid.WGS84;

    // Simplest possible Earth viewer — all Cesium defaults
    viewer = new Cesium.Viewer('cesiumContainer', {
      baseLayerPicker: false,
      geocoder: false,
      homeButton: false,
      sceneModePicker: false,
      navigationHelpButton: false,
      animation: false,
      timeline: false,
      fullscreenButton: false,
      infoBox: false,
      selectionIndicator: false,
    });
    console.log('[SM] Earth viewer created OK');

    viewer.scene.globe.enableLighting = true;
    viewer.scene.backgroundColor = Cesium.Color.BLACK;

    // Camera: Earth from 35,000 km
    viewer.camera.flyTo({
      destination: Cesium.Cartesian3.fromDegrees(30, 20, 35000000),
      duration: 0
    });
    console.log('[SM] Camera set, adding orbits...');

    addLeoOrbits(viewer);
    loadingEl.classList.add('hidden');
    console.log('[SM] LEO init complete');

  } else if (domain === 'moon') {
    loadingText.textContent = 'Loading NASA Moon Terrain...';

    // Set Moon ellipsoid globally BEFORE creating viewer
    Cesium.Ellipsoid.default = Cesium.Ellipsoid.MOON;

    viewer = new Cesium.Viewer('cesiumContainer', {
      terrainProvider: false,
      baseLayer: false,
      baseLayerPicker: false,
      geocoder: false,
      homeButton: false,
      sceneModePicker: false,
      navigationHelpButton: false,
      animation: false,
      timeline: false,
      fullscreenButton: false,
      infoBox: false,
      selectionIndicator: false,
      skyAtmosphere: false,
    });

    viewer.scene.backgroundColor = Cesium.Color.BLACK;

    // Load Moon 3D terrain tileset
    try {
      var tileset = await Cesium.Cesium3DTileset.fromIonAssetId(2684829, { enableCollision: true });
      viewer.scene.primitives.add(tileset);
    } catch(err) {
      console.error('Moon terrain error:', err);
    }

    viewer.camera.setView({
      destination: Cesium.Cartesian3.fromDegrees(0, 0, 8000000),
      orientation: { heading: 0, pitch: Cesium.Math.toRadians(-90), roll: 0 }
    });

    addMoonReferences(viewer);
    addSurfaceMarkers(viewer, 'moon');

    // Directional light
    viewer.scene.light = new Cesium.DirectionalLight({
      direction: new Cesium.Cartesian3(0.8, -0.2, -0.5),
      intensity: 2.0
    });

    loadingEl.classList.add('hidden');

  } else if (domain === 'mars') {
    loadingText.textContent = 'Loading NASA Mars Terrain...';
    console.log('[SM] Creating Mars viewer...');

    // Mars ellipsoid
    Cesium.Ellipsoid.default = (Cesium.Ellipsoid.MARS) ? Cesium.Ellipsoid.MARS : new Cesium.Ellipsoid(3396200, 3396200, 3376200);

    viewer = new Cesium.Viewer('cesiumContainer', {
      globe: false,
      baseLayerPicker: false,
      geocoder: false,
      homeButton: false,
      sceneModePicker: false,
      navigationHelpButton: false,
      animation: false,
      timeline: false,
      fullscreenButton: false,
      infoBox: false,
      selectionIndicator: false,
      skyAtmosphere: false,
    });

    viewer.scene.backgroundColor = Cesium.Color.BLACK;

    // Load Mars 3D terrain tileset (Cesium Ion asset 3644333)
    // NASA MGS MOLA + ESA Mars Express blended DEM + Viking colorized mosaic
    try {
      var marsTileset = await Cesium.Cesium3DTileset.fromIonAssetId(3644333, {
        enableCollision: true
      });
      viewer.scene.primitives.add(marsTileset);
      console.log('[SM] Mars terrain loaded OK');
    } catch(err) {
      console.error('[SM] Mars terrain error:', err);
      document.getElementById('loading').innerHTML =
        '<p style="color:#ff6644;font-size:11px">Mars terrain load failed<br>' +
        '<span style="color:#889;font-size:10px">Go to <a href="https://ion.cesium.com/assetdepot" target="_blank" style="color:#64b4ff">ion.cesium.com/assetdepot</a>, ' +
        'search "Cesium Mars" and add it to your assets.</span></p>';
    }

    viewer.camera.setView({
      destination: Cesium.Cartesian3.fromDegrees(70, 0, 15000000),
      orientation: { heading: 0, pitch: Cesium.Math.toRadians(-90), roll: 0 }
    });

    addMarsReferences(viewer);
    addSurfaceMarkers(viewer, 'mars');

    // Warm directional light for Mars
    viewer.scene.light = new Cesium.DirectionalLight({
      direction: new Cesium.Cartesian3(0.8, -0.2, -0.5),
      intensity: 2.0
    });

    loadingEl.classList.add('hidden');
  }

  // Common setup
  var controller = viewer.scene.screenSpaceCameraController;
  controller.minimumZoomDistance = 100;

  // Moon & Mars: lock camera to orbit the body (no free-look/translate)
  if (domain === 'moon' || domain === 'mars') {
    controller.enableLook = false;
    controller.enableTranslate = false;
  }

  // Custom zoom for all domains (works better on Mac trackpad)
  setupVerticalZoom(viewer, domain);
  setupZoomBar(viewer, domain);

  // Click handler
  var handler = new Cesium.ScreenSpaceEventHandler(viewer.scene.canvas);
  handler.setInputAction(function(click) {
    var picked = viewer.scene.pick(click.position);
    if (Cesium.defined(picked) && Cesium.defined(picked.id) &&
        Cesium.defined(picked.id.properties) &&
        Cesium.defined(picked.id.properties.siteIndex)) {
      var name = picked.id.properties.siteIndex.getValue();
      var site = SITES.find(function(s) { return s.name === name; });
      if (site) {
        showSiteDetail(site);
        flyToSite(viewer, site);
        highlightSiteBtn(site.name);
      }
    }
  }, Cesium.ScreenSpaceEventType.LEFT_CLICK);

  currentViewer = viewer;
  return viewer;
}

// ================================================================
// LEO: Orbital rings on Earth
// ================================================================
function addLeoOrbits(viewer) {
  var leoSites = sitesByDomain.leo;

  leoSites.forEach(function(site, idx) {
    var score01 = site.score / 100;
    var raan = idx * 60;
    var positions = computeOrbitPositions(site.altitude_km, site.inclination_deg || site.lat, raan, 360);
    var color = Cesium.Color.fromCssColorString('#64b4ff').withAlpha(0.25 + score01 * 0.5);

    // Orbit ring
    viewer.entities.add({
      polyline: {
        positions: positions,
        width: 1.5 + score01 * 3,
        material: new Cesium.PolylineGlowMaterialProperty({
          glowPower: 0.12,
          color: color,
        }),
      },
    });

    // Satellite marker — store position for flyTo
    var markerIdx = Math.floor(idx * 60 + 30);
    var markerPos = positions[Math.min(markerIdx, positions.length - 1)];
    // Convert to cartographic so we can fly to it later
    var markerCarto = Cesium.Cartographic.fromCartesian(markerPos);
    site._markerLon = Cesium.Math.toDegrees(markerCarto.longitude);
    site._markerLat = Cesium.Math.toDegrees(markerCarto.latitude);
    site._markerAlt = markerCarto.height;

    viewer.entities.add({
      name: site.name,
      position: markerPos,
      point: {
        pixelSize: 8 + score01 * 8,
        color: color.withAlpha(0.9),
        outlineColor: Cesium.Color.WHITE.withAlpha(0.7),
        outlineWidth: site.domainRank <= 3 ? 2 : 1,
        disableDepthTestDistance: Number.POSITIVE_INFINITY,
        scaleByDistance: new Cesium.NearFarScalar(1e5, 2.0, 5e7, 0.5)
      },
      label: {
        text: '#' + site.domainRank + ' ' + site.name + ' (' + Math.round(site.score) + ')',
        font: site.domainRank <= 3 ? '600 12px Space Mono, monospace' : '11px Space Mono, monospace',
        fillColor: Cesium.Color.fromCssColorString('#64b4ff'),
        outlineColor: Cesium.Color.BLACK,
        outlineWidth: 4,
        style: Cesium.LabelStyle.FILL_AND_OUTLINE,
        pixelOffset: new Cesium.Cartesian2(0, -20),
        disableDepthTestDistance: Number.POSITIVE_INFINITY,
        scaleByDistance: new Cesium.NearFarScalar(1e5, 1.2, 5e7, 0.35),
      },
      properties: { siteIndex: site.name }
    });
  });

  // Reference info
  updateRefInfo('leo');
}

function computeOrbitPositions(altitudeKm, inclinationDeg, raanDeg, numPoints) {
  var positions = [];
  var R = (6371 + altitudeKm) * 1000;
  var i = inclinationDeg * Math.PI / 180;
  var omega = raanDeg * Math.PI / 180;

  for (var n = 0; n <= numPoints; n++) {
    var theta = (n / numPoints) * 2 * Math.PI;
    var x_orb = R * Math.cos(theta);
    var y_orb = R * Math.sin(theta);
    var x = x_orb * Math.cos(omega) - y_orb * Math.sin(omega) * Math.cos(i);
    var y = x_orb * Math.sin(omega) + y_orb * Math.cos(omega) * Math.cos(i);
    var z = y_orb * Math.sin(i);
    positions.push(new Cesium.Cartesian3(x, y, z));
  }
  return positions;
}

// ================================================================
// MOON: Site markers + reference objects
// ================================================================
function addSurfaceMarkers(viewer, domain) {
  var sites = sitesByDomain[domain];
  var domainColor = DOMAIN_COLORS[domain];

  sites.forEach(function(site, idx) {
    var c = site.color;
    var cesColor = new Cesium.Color(c.r/255, c.g/255, c.b/255, 0.9);

    viewer.entities.add({
      name: site.name,
      position: Cesium.Cartesian3.fromDegrees(site.lon, site.lat, 1500),
      point: {
        pixelSize: site.domainRank <= 3 ? 12 : 8,
        color: cesColor,
        outlineColor: Cesium.Color.WHITE.withAlpha(0.9),
        outlineWidth: site.domainRank <= 3 ? 2.5 : 1.5,
        scaleByDistance: new Cesium.NearFarScalar(5e2, 2.0, 2e6, 0.5)
      },
      label: {
        text: '#' + site.domainRank + '  ' + site.name + '  (' + Math.round(site.score) + ')',
        font: site.domainRank <= 3 ? '600 12px Space Mono, monospace' : '11px Space Mono, monospace',
        fillColor: Cesium.Color.fromCssColorString(domainColor),
        outlineColor: Cesium.Color.BLACK,
        outlineWidth: 4,
        style: Cesium.LabelStyle.FILL_AND_OUTLINE,
        pixelOffset: new Cesium.Cartesian2(0, -22),
        scaleByDistance: new Cesium.NearFarScalar(5e2, 1.4, 2e6, 0.4),
        distanceDisplayCondition: new Cesium.DistanceDisplayCondition(0, 1.5e6)
      },
      properties: { siteIndex: site.name }
    });

    // Ground ring (only for Moon which has a globe)
    if (domain === 'moon') {
      viewer.entities.add({
        position: Cesium.Cartesian3.fromDegrees(site.lon, site.lat, 0),
        ellipse: {
          semiMajorAxis: site.domainRank <= 3 ? 12000 : 8000,
          semiMinorAxis: site.domainRank <= 3 ? 12000 : 8000,
          material: new Cesium.ColorMaterialProperty(new Cesium.Color(c.r/255, c.g/255, c.b/255, 0.15)),
          height: 0,
          outline: false
        }
      });
    }
  });
}

function addMoonReferences(viewer) {
  var MOON_R = 1737400;
  var refAlt = 3000000;

  // Sun
  viewer.entities.add({
    name: 'Sun', position: Cesium.Cartesian3.fromDegrees(-75, 0, refAlt),
    point: { pixelSize: 28, color: Cesium.Color.fromCssColorString('#ffdd44'), outlineColor: Cesium.Color.fromCssColorString('#ffeeaa'), outlineWidth: 4, disableDepthTestDistance: Number.POSITIVE_INFINITY, scaleByDistance: new Cesium.NearFarScalar(1e5, 2.5, 1e7, 1.0) },
    label: { text: 'Sun \u2022 1 AU \u2022 1,361 W/m\u00b2', font: '12px Space Mono', fillColor: Cesium.Color.fromCssColorString('#ccaa44'), outlineColor: Cesium.Color.BLACK, outlineWidth: 4, style: Cesium.LabelStyle.FILL_AND_OUTLINE, pixelOffset: new Cesium.Cartesian2(0, -34), disableDepthTestDistance: Number.POSITIVE_INFINITY, scaleByDistance: new Cesium.NearFarScalar(1e5, 1.2, 1e7, 0.5) }
  });

  // Earth
  viewer.entities.add({
    name: 'Earth', position: Cesium.Cartesian3.fromDegrees(75, 0, refAlt),
    point: { pixelSize: 30, color: Cesium.Color.fromCssColorString('#4488cc'), outlineColor: Cesium.Color.fromCssColorString('#88bbff'), outlineWidth: 4, disableDepthTestDistance: Number.POSITIVE_INFINITY, scaleByDistance: new Cesium.NearFarScalar(1e5, 2.0, 5e6, 0.8) },
    label: { text: 'Earth \u2022 384,400 km', font: '12px Space Mono', fillColor: Cesium.Color.fromCssColorString('#88aacc'), outlineColor: Cesium.Color.BLACK, outlineWidth: 4, style: Cesium.LabelStyle.FILL_AND_OUTLINE, pixelOffset: new Cesium.Cartesian2(0, -36), disableDepthTestDistance: Number.POSITIVE_INFINITY, scaleByDistance: new Cesium.NearFarScalar(1e5, 1.2, 5e6, 0.5) }
  });

  // Poles
  ['North', 'South'].forEach(function(pole) {
    var lat = pole === 'North' ? 90 : -90;
    viewer.entities.add({
      name: pole + ' Pole',
      position: Cesium.Cartesian3.fromDegrees(0, lat, 5000),
      label: { text: pole + ' Pole', font: '600 13px Space Mono', fillColor: Cesium.Color.fromCssColorString('#aaccee'), outlineColor: Cesium.Color.BLACK, outlineWidth: 5, style: Cesium.LabelStyle.FILL_AND_OUTLINE, pixelOffset: new Cesium.Cartesian2(0, pole === 'North' ? -14 : 14), verticalOrigin: pole === 'North' ? Cesium.VerticalOrigin.BOTTOM : Cesium.VerticalOrigin.TOP, scaleByDistance: new Cesium.NearFarScalar(1e4, 1.2, 8e6, 0.35), distanceDisplayCondition: new Cesium.DistanceDisplayCondition(0, 12e6) },
      point: { pixelSize: 6, color: Cesium.Color.fromCssColorString('#aaccee'), outlineColor: Cesium.Color.WHITE, outlineWidth: 1, scaleByDistance: new Cesium.NearFarScalar(1e4, 1.5, 8e6, 0.4) }
    });
  });

  updateRefInfo('moon');
}

function addMarsReferences(viewer) {
  updateRefInfo('mars');
}

// ================================================================
// REFERENCE INFO CARDS
// ================================================================
function updateRefInfo(domain) {
  var container = document.getElementById('ref-info');
  var color = DOMAIN_COLORS[domain];

  if (domain === 'leo') {
    container.innerHTML = '<div class="ref-card"><h4 style="color:' + color + '">LEO Environment</h4>' +
      '<div class="ref-stat">Altitude <span>400\u20131,200 km</span></div>' +
      '<div class="ref-stat">Latency to ground <span>1\u201310 ms</span></div>' +
      '<div class="ref-stat">Starship $/kg <span>~$100</span></div>' +
      '<div class="ref-stat">Orbital period <span>90\u2013110 min</span></div></div>' +
      '<div class="ref-card"><h4 style="color:' + color + '">Advantages</h4>' +
      '<div class="ref-stat">Vacuum cooling <span>Free radiative</span></div>' +
      '<div class="ref-stat">Solar power <span>Near-constant</span></div>' +
      '<div class="ref-stat">Bandwidth <span>10 Gbps optical</span></div></div>';
  } else if (domain === 'moon') {
    container.innerHTML = '<div class="ref-card"><h4 style="color:' + color + '">Earth \u2192 Moon</h4>' +
      '<div class="ref-stat">Distance <span>384,400 km</span></div>' +
      '<div class="ref-stat">Light delay <span>1.28 sec</span></div>' +
      '<div class="ref-stat">Starship $/kg <span>~$400</span></div>' +
      '<div class="ref-stat">Transit time <span>~3 days</span></div></div>' +
      '<div class="ref-card"><h4 style="color:' + color + '">Solar Power</h4>' +
      '<div class="ref-stat">Irradiance <span>1,361 W/m\u00b2</span></div>' +
      '<div class="ref-stat">South pole peak <span>~92% sunlit</span></div>' +
      '<div class="ref-stat">Cold sink <span>40K in PSR</span></div></div>';
  } else if (domain === 'mars') {
    container.innerHTML = '<div class="ref-card"><h4 style="color:' + color + '">Earth \u2192 Mars</h4>' +
      '<div class="ref-stat">Distance <span>55\u2013401M km</span></div>' +
      '<div class="ref-stat">Light delay <span>3\u201322 min</span></div>' +
      '<div class="ref-stat">Starship $/kg <span>~$800</span></div>' +
      '<div class="ref-stat">Transit time <span>~7 months</span></div></div>' +
      '<div class="ref-card"><h4 style="color:' + color + '">Mars Environment</h4>' +
      '<div class="ref-stat">Solar flux <span>586 W/m\u00b2</span></div>' +
      '<div class="ref-stat">Atmosphere <span>CO\u2082 ~0.6 kPa</span></div>' +
      '<div class="ref-stat">Surface temp <span>130\u2013305 K</span></div></div>';
  }
}

// ================================================================
// VERTICAL ZOOM (exact copy from Moonbase)
// ================================================================
function setupVerticalZoom(viewer, domain) {
  // Disable Cesium's default zoom so our custom one takes over
  viewer.scene.screenSpaceCameraController.zoomEventTypes = [];
  var canvas = viewer.scene.canvas;
  var maxH = domain === 'leo' ? 50000000 : domain === 'mars' ? 20000000 : 6000000;

  // Mouse wheel + Mac trackpad two-finger scroll
  canvas.addEventListener('wheel', function(e) {
    e.preventDefault();
    var camera = viewer.camera;
    var cp = camera.positionCartographic;
    if (!cp) return;

    // Mac trackpad pinch sends ctrlKey + wheel; two-finger scroll sends regular wheel
    // Both produce deltaY — handle them the same way
    var delta = e.deltaY;
    // Trackpad pinch gestures have smaller deltaY, scale them up
    if (e.ctrlKey) delta *= 3;

    var factor = delta > 0 ? 1.10 : 0.90;
    var newH = Math.max(200, Math.min(maxH, cp.height * factor));
    var lon = Cesium.Math.toDegrees(cp.longitude);
    var lat = Cesium.Math.toDegrees(cp.latitude);
    camera.setView({
      destination: Cesium.Cartesian3.fromDegrees(lon, lat, newH),
      orientation: { heading: camera.heading, pitch: camera.pitch, roll: 0 }
    });
  }, { passive: false });
}

function setupZoomBar(viewer, domain) {
  var slider = document.getElementById('zoom-slider');
  var MIN_H = 200, MAX_H = domain === 'leo' ? 50000000 : domain === 'mars' ? 20000000 : 6000000;

  function heightToSlider(h) {
    return ((Math.log(h) - Math.log(MIN_H)) / (Math.log(MAX_H) - Math.log(MIN_H))) * 100;
  }
  function sliderToHeight(val) {
    return Math.exp(Math.log(MIN_H) + (val / 100) * (Math.log(MAX_H) - Math.log(MIN_H)));
  }

  viewer.scene.preRender.addEventListener(function() {
    var cp = viewer.camera.positionCartographic;
    if (cp) slider.value = heightToSlider(cp.height);
  });

  slider.oninput = function() {
    var newH = sliderToHeight(parseFloat(slider.value));
    var cp = viewer.camera.positionCartographic;
    if (!cp) return;
    viewer.camera.setView({
      destination: Cesium.Cartesian3.fromDegrees(Cesium.Math.toDegrees(cp.longitude), Cesium.Math.toDegrees(cp.latitude), newH),
      orientation: { heading: viewer.camera.heading, pitch: viewer.camera.pitch, roll: 0 }
    });
  };

  document.getElementById('zoom-in').onclick = function() {
    var cp = viewer.camera.positionCartographic;
    if (!cp) return;
    var newH = Math.max(MIN_H, cp.height * 0.5);
    slider.value = heightToSlider(newH);
    slider.oninput();
  };
  document.getElementById('zoom-out').onclick = function() {
    var cp = viewer.camera.positionCartographic;
    if (!cp) return;
    var newH = Math.min(MAX_H, cp.height * 2);
    slider.value = heightToSlider(newH);
    slider.oninput();
  };
}

// ================================================================
// DOMAIN SWITCHING
// ================================================================
async function switchDomain(domain) {
  currentDomain = domain;

  // Update tabs
  document.querySelectorAll('.domain-tab').forEach(function(tab) {
    tab.className = 'domain-tab';
    if (tab.dataset.domain === domain) tab.classList.add('active-' + domain);
  });

  // Update panel color
  var panelTitle = document.getElementById('panel-title');
  panelTitle.style.color = DOMAIN_COLORS[domain];
  panelTitle.textContent = DOMAIN_ICONS[domain] + ' ' + DOMAIN_LABELS[domain];

  // Create viewer for this domain
  await createViewer(domain);

  // Update site list
  updateSiteList(domain);

  // Panel stays collapsed until user clicks a site
  document.getElementById('panel-open').classList.add('visible');
}

// ================================================================
// FLY TO SITE
// ================================================================
function flyToSite(viewer, site) {
  if (site.domain === 'leo') {
    // Fly to the actual satellite marker position
    var lon = site._markerLon || 0;
    var lat = site._markerLat || 0;
    var currentH = viewer.camera.positionCartographic ? viewer.camera.positionCartographic.height : 35000000;
    var overviewH = Math.max(currentH, 25000000);

    // Step 1: rotate globe to center on marker at overview height
    viewer.camera.flyTo({
      destination: Cesium.Cartesian3.fromDegrees(lon, lat, overviewH),
      orientation: { heading: 0, pitch: Cesium.Math.toRadians(-90), roll: 0 },
      duration: 1.5,
      easingFunction: Cesium.EasingFunction.QUADRATIC_IN_OUT,
      complete: function() {
        // Step 2: zoom in vertically toward the orbit
        viewer.camera.flyTo({
          destination: Cesium.Cartesian3.fromDegrees(lon, lat, 12000000),
          orientation: { heading: 0, pitch: Cesium.Math.toRadians(-90), roll: 0 },
          duration: 2.0,
          easingFunction: Cesium.EasingFunction.QUADRATIC_IN_OUT
        });
      }
    });
  } else {
    // Two-step: rotate then zoom (same as Moonbase)
    var currentH = viewer.camera.positionCartographic ? viewer.camera.positionCartographic.height : 8000000;
    var rotateH = Math.max(currentH, 2000000);

    viewer.camera.flyTo({
      destination: Cesium.Cartesian3.fromDegrees(site.lon, site.lat, rotateH),
      orientation: { heading: 0, pitch: Cesium.Math.toRadians(-90), roll: 0 },
      duration: 1.5,
      easingFunction: Cesium.EasingFunction.QUADRATIC_IN_OUT,
      complete: function() {
        viewer.camera.flyTo({
          destination: Cesium.Cartesian3.fromDegrees(site.lon, site.lat, 50000),
          orientation: { heading: 0, pitch: Cesium.Math.toRadians(-90), roll: 0 },
          duration: 2.0,
          easingFunction: Cesium.EasingFunction.QUADRATIC_IN_OUT
        });
      }
    });
  }
}

function flyOverview() {
  if (!currentViewer) return;
  if (currentDomain === 'leo') {
    currentViewer.camera.flyTo({ destination: Cesium.Cartesian3.fromDegrees(0, 20, 25000000), orientation: { heading: 0, pitch: Cesium.Math.toRadians(-90), roll: 0 }, duration: 2 });
  } else if (currentDomain === 'moon') {
    currentViewer.camera.flyTo({ destination: Cesium.Cartesian3.fromDegrees(0, 0, 8000000), orientation: { heading: 0, pitch: Cesium.Math.toRadians(-90), roll: 0 }, duration: 2 });
  } else {
    currentViewer.camera.flyTo({ destination: Cesium.Cartesian3.fromDegrees(70, 0, 15000000), orientation: { heading: 0, pitch: Cesium.Math.toRadians(-90), roll: 0 }, duration: 2 });
  }
}

// ================================================================
// SITE LIST
// ================================================================
function updateSiteList(domain) {
  var container = document.getElementById('site-list');
  var sites = sitesByDomain[domain] || [];
  var color = DOMAIN_COLORS[domain];

  container.innerHTML = sites.map(function(s, i) {
    var scoreColor = s.score >= 70 ? '#4eda8a' : s.score >= 50 ? '#fbbf24' : '#e8844a';
    return '<button class="site-btn ' + (i===0?'active':'') + '" onclick="selectSite(\'' + s.name.replace(/'/g, "\\'") + '\', this)">' +
      '<span class="rank">#' + (i+1) + '</span>' + s.name +
      '<span class="score-badge" style="background:' + scoreColor + '22;color:' + scoreColor + '">' + Math.round(s.score) + '</span></button>';
  }).join('');
}

function selectSite(name, btn) {
  var site = SITES.find(function(s) { return s.name === name; });
  if (!site) return;
  highlightSiteBtn(name);
  showSiteDetail(site);
  if (currentViewer) flyToSite(currentViewer, site);
  // Open panel
  document.getElementById('panel').classList.remove('collapsed');
  document.getElementById('panel-open').classList.remove('visible');
}

function highlightSiteBtn(name) {
  document.querySelectorAll('.site-btn').forEach(function(b) {
    b.classList.toggle('active', b.textContent.includes(name));
  });
}

// ================================================================
// DETAIL PANEL
// ================================================================
function showSiteDetail(site) {
  var d = site.domain;
  var color = DOMAIN_COLORS[d];
  var body = document.getElementById('panel-body');

  var coords = '';
  if (d === 'leo') {
    coords = 'Alt: ' + site.altitude_km + ' km \u00b7 Inc: ' + (site.inclination_deg||0) + '\u00b0 \u00b7 Period: ' + (site.orbital_period_min||0).toFixed(1) + ' min';
  } else {
    var ns = site.lat < 0 ? 'S' : 'N';
    var ew = site.lon < 0 ? 'W' : 'E';
    coords = Math.abs(site.lat).toFixed(1) + '\u00b0' + ns + ', ' + Math.abs(site.lon).toFixed(1) + '\u00b0' + ew + ' \u00b7 ' + site.region.replace(/_/g, ' ');
  }

  var scoresHtml = '';
  SCORE_DIMS.forEach(function(dim) {
    var val = site.scores[dim[1]] || 0;
    scoresHtml += '<div class="score-row"><span class="score-label">' + dim[0] + '</span>' +
      '<div class="score-bar-bg"><div class="score-bar-fill" style="width:0%;background:' + dim[2] + '" data-target="' + val + '"></div></div>' +
      '<span class="score-value">' + Math.round(val) + '</span></div>';
  });

  var tags = '';
  (site.highlights || []).forEach(function(h) { tags += '<span class="tag tag-good">\u2713 ' + h + '</span> '; });
  (site.risks || []).forEach(function(r) { tags += '<span class="tag tag-risk">\u26a0 ' + r + '</span> '; });

  var cb = site.cost_breakdown;
  var costPerKgLabel = { leo: '$100/kg to LEO', moon: '$400/kg to Moon', mars: '$800/kg to Mars' }[d] || '';

  body.innerHTML =
    '<h3>' + site.name + '</h3>' +
    '<div class="coords">' + coords + '</div>' +
    '<div class="description">' + site.description + '</div>' +
    '<div class="total-score" style="border-color:' + color + '22">' +
      '<div class="number" style="color:' + color + '">' + Math.round(site.score) + '</div>' +
      '<div class="label">Suitability Score</div></div>' +
    '<canvas id="radar-canvas" width="270" height="180"></canvas>' +
    scoresHtml +
    '<div style="margin-top:8px">' + tags + '</div>' +
    '<div class="cost-section">' +
      '<h2 style="font-size:10px;color:' + color + ';letter-spacing:2px;margin-bottom:8px">COST BREAKDOWN (10yr TCO)</h2>' +
      '<div class="cost-row"><span class="cost-label">Launch (' + cb.num_launches + ' Starship)</span><span class="cost-value">' + formatCost(cb.launch) + '</span></div>' +
      '<div class="cost-row"><span class="cost-label">Hardware (rad-hard)</span><span class="cost-value">' + formatCost(cb.hardware) + '</span></div>' +
      '<div class="cost-row"><span class="cost-label">Solar + Power</span><span class="cost-value">' + formatCost(cb.solar) + '</span></div>' +
      '<div class="cost-row"><span class="cost-label">Communication</span><span class="cost-value">' + formatCost(cb.comm) + '</span></div>' +
      '<div class="cost-row"><span class="cost-label">Operations</span><span class="cost-value">' + formatCost(cb.ops) + '</span></div>' +
      '<div class="cost-row total"><span class="cost-label">Total</span><span class="cost-value">' + formatCost(site.cost) + '</span></div>' +
      '<div style="margin-top:6px;font-size:9px;color:#556">Payload: ' + Math.round(cb.total_mass_kg).toLocaleString() + ' kg \u00b7 @' + costPerKgLabel + '</div>' +
    '</div>';

  // Animate score bars
  requestAnimationFrame(function() {
    document.querySelectorAll('.score-bar-fill').forEach(function(bar) {
      bar.style.width = bar.dataset.target + '%';
    });
  });

  // Radar chart
  drawRadar(site);
}

// ================================================================
// RADAR CHART
// ================================================================
function drawRadar(site) {
  var canvas = document.getElementById('radar-canvas');
  if (!canvas) return;
  var ctx = canvas.getContext('2d');
  var w = canvas.width, h = canvas.height;
  var cx = w / 2, cy = h / 2, maxR = 65;
  ctx.clearRect(0, 0, w, h);

  var dims = ['power','cooling','communication','terrain','resource','radiation','cost'];
  var labels = ['Power','Cooling','Comm','Terrain','Resource','Rad','Cost'];
  var n = dims.length;
  var color = DOMAIN_COLORS[site.domain];

  // Grid
  for (var ring = 1; ring <= 4; ring++) {
    ctx.beginPath();
    for (var i = 0; i <= n; i++) {
      var angle = (i / n) * Math.PI * 2 - Math.PI / 2;
      var rr = maxR * ring / 4;
      var x = cx + rr * Math.cos(angle);
      var y = cy + rr * Math.sin(angle);
      i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
    }
    ctx.strokeStyle = 'rgba(255,255,255,0.06)';
    ctx.lineWidth = 1;
    ctx.stroke();
  }

  // Axes + labels
  for (var i = 0; i < n; i++) {
    var angle = (i / n) * Math.PI * 2 - Math.PI / 2;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx + maxR * Math.cos(angle), cy + maxR * Math.sin(angle));
    ctx.strokeStyle = 'rgba(255,255,255,0.08)';
    ctx.stroke();

    var lr = maxR + 18;
    ctx.fillStyle = '#667';
    ctx.font = '9px Space Mono, monospace';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(labels[i], cx + lr * Math.cos(angle), cy + lr * Math.sin(angle));
  }

  // Data polygon
  ctx.beginPath();
  for (var i = 0; i <= n; i++) {
    var idx = i % n;
    var angle = (idx / n) * Math.PI * 2 - Math.PI / 2;
    var val = (site.scores[dims[idx]] || 0) / 100;
    var x = cx + maxR * val * Math.cos(angle);
    var y = cy + maxR * val * Math.sin(angle);
    i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
  }

  // Parse color for fill
  ctx.fillStyle = color + '22';
  ctx.fill();
  ctx.strokeStyle = color;
  ctx.lineWidth = 2;
  ctx.stroke();

  // Data points
  for (var i = 0; i < n; i++) {
    var angle = (i / n) * Math.PI * 2 - Math.PI / 2;
    var val = (site.scores[dims[i]] || 0) / 100;
    ctx.beginPath();
    ctx.arc(cx + maxR * val * Math.cos(angle), cy + maxR * val * Math.sin(angle), 3, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
  }
}

// ================================================================
// PANEL CONTROLS
// ================================================================
function togglePanel() {
  var panel = document.getElementById('panel');
  panel.classList.toggle('collapsed');
  document.getElementById('panel-open').classList.toggle('visible', panel.classList.contains('collapsed'));
}
function openPanel() {
  document.getElementById('panel').classList.remove('collapsed');
  document.getElementById('panel-open').classList.remove('visible');
}

// Draggable ref-info cards
(function() {
  var el = document.getElementById('ref-info');
  var dragging = false, startX, startY, origX, origY;

  el.addEventListener('mousedown', function(e) {
    dragging = true;
    startX = e.clientX;
    startY = e.clientY;
    origX = el.offsetLeft;
    origY = el.offsetTop;
    el.classList.add('dragging');
    e.preventDefault();
  });

  document.addEventListener('mousemove', function(e) {
    if (!dragging) return;
    el.style.left = (origX + e.clientX - startX) + 'px';
    el.style.top = (origY + e.clientY - startY) + 'px';
  });

  document.addEventListener('mouseup', function() {
    if (dragging) {
      dragging = false;
      el.classList.remove('dragging');
    }
  });
})();

</script>
</body>
</html>'''
