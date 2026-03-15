#!/usr/bin/env python3
"""Generate Space Machine presentation in Goldman Sachs style (matching Moonbase format)."""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

# Colors
NAVY = RGBColor(0x00, 0x20, 0x5B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x1A, 0x1A, 0x1A)
GRAY = RGBColor(0x6E, 0x6E, 0x6E)
LIGHT_BG = RGBColor(0xF5, 0xF5, 0xF5)

# Slide dimensions (widescreen 13.33" x 7.5")
SLIDE_W = 12192000
SLIDE_H = 6858000

# Layout constants
MARGIN_L = 914400
CONTENT_L = 1014400
CONTENT_W = 10000000
TITLE_Y = 548640
TITLE_H = 600000
UNDERLINE_Y = 1188720
FOOTER_Y = 6400000
FOOTER_H = 458000
FOOTER_TEXT_Y = 6450000
TOP_BAR_H = 137160

FOOTER_STR = "Space Machine  |  SemiAnalysis x FluidStack Hackathon 2026"


def add_bars(slide):
    """Add top and bottom navy bars + footer text."""
    # Top bar
    shape = slide.shapes.add_shape(1, 0, 0, SLIDE_W, TOP_BAR_H)
    shape.fill.solid()
    shape.fill.fore_color.rgb = NAVY
    shape.line.fill.background()

    # Bottom bar
    shape = slide.shapes.add_shape(1, 0, FOOTER_Y, SLIDE_W, FOOTER_H)
    shape.fill.solid()
    shape.fill.fore_color.rgb = NAVY
    shape.line.fill.background()

    # Footer text
    txBox = slide.shapes.add_textbox(MARGIN_L, FOOTER_TEXT_Y, 10363200, 350000)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = FOOTER_STR
    run.font.size = Pt(10)
    run.font.color.rgb = WHITE


def add_title(slide, text):
    """Add slide title with underline."""
    txBox = slide.shapes.add_textbox(MARGIN_L, TITLE_Y, 9144000, TITLE_H)
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = text
    run.font.size = Pt(32)
    run.font.bold = True
    run.font.color.rgb = NAVY

    # Underline bar
    shape = slide.shapes.add_shape(1, MARGIN_L, UNDERLINE_Y, 2743200, 25400)
    shape.fill.solid()
    shape.fill.fore_color.rgb = NAVY
    shape.line.fill.background()


def add_text(slide, text, left, top, width, height,
             size=18, bold=False, color=BLACK, align=PP_ALIGN.LEFT):
    """Add a text box."""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return txBox


def add_box(slide, text, left, top, width, height,
            fill_color=NAVY, text_color=WHITE, size=14, bold=True):
    """Add a colored rectangle with text."""
    shape = slide.shapes.add_shape(1, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.fill.background()
    tf = shape.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    run = tf.paragraphs[0].add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = text_color
    return shape


def add_multiline(slide, lines, left, top, width, line_height,
                  size=18, color=BLACK, bold=False):
    """Add multiple text lines."""
    for i, line in enumerate(lines):
        add_text(slide, line, left, top + i * line_height, width, line_height,
                 size=size, color=color, bold=bold)


# ================================================================
# CREATE PRESENTATION
# ================================================================
prs = Presentation()
prs.slide_width = SLIDE_W
prs.slide_height = SLIDE_H

blank_layout = prs.slide_layouts[6]  # Blank layout

# ================================================================
# SLIDE 1: Title
# ================================================================
slide = prs.slides.add_slide(blank_layout)
slide.background.fill.solid()
slide.background.fill.fore_color.rgb = WHITE
add_bars(slide)

add_text(slide, "SPACE MACHINE", MARGIN_L, 2200000, 10363200, 800000,
         size=56, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

# Divider
shape = slide.shapes.add_shape(1, 4696000, 3100000, 2800000, 25000)
shape.fill.solid()
shape.fill.fore_color.rgb = NAVY
shape.line.fill.background()

add_text(slide, "Multi-Domain AI Infrastructure Site Selection",
         MARGIN_L, 3300000, 10363200, 500000,
         size=22, color=NAVY, align=PP_ALIGN.CENTER)

add_text(slide, "LEO  ·  Moon  ·  Mars",
         MARGIN_L, 3900000, 10363200, 400000,
         size=18, color=GRAY, align=PP_ALIGN.CENTER)

# Footer override for title slide
txBox = slide.shapes.add_textbox(MARGIN_L, FOOTER_TEXT_Y, 10363200, 350000)
tf = txBox.text_frame
run = tf.paragraphs[0].add_run()
run.text = "Troy  |  SemiAnalysis x FluidStack Hackathon  |  March 2026"
run.font.size = Pt(11)
run.font.color.rgb = WHITE

# ================================================================
# SLIDE 2: The Problem
# ================================================================
slide = prs.slides.add_slide(blank_layout)
slide.background.fill.solid()
slide.background.fill.fore_color.rgb = WHITE
add_bars(slide)
add_title(slide, "The Problem")

add_text(slide, "AI infrastructure is approaching Earth's physical limits.",
         CONTENT_L, 1500000, CONTENT_W, 500000,
         size=22, bold=True, color=BLACK)

bullets = [
    "•   Data centers consume 4%+ of US electricity — doubling every 3 years",
    "•   Cooling accounts for 40% of data center energy costs (PUE ~1.4)",
    "•   Power grid constraints blocking new builds in Virginia, Dublin, Singapore",
    "•   SemiAnalysis tracks 5,000+ facilities — land and power are the bottleneck",
]
add_multiline(slide, bullets, CONTENT_L, 2200000, CONTENT_W, 450000,
              size=18, color=BLACK)

add_box(slide, "When Earth runs out of power and land, where does the next rack go?",
        MARGIN_L, 4400000, 10363200, 800000,
        fill_color=NAVY, text_color=WHITE, size=20, bold=True)

# ================================================================
# SLIDE 3: Three Domains
# ================================================================
slide = prs.slides.add_slide(blank_layout)
slide.background.fill.solid()
slide.background.fill.fore_color.rgb = WHITE
add_bars(slide)
add_title(slide, "Three Domains, One Engine")

# Three big number cards
domains = [
    ("🛰️ LEO", "Near-term\n$100/kg · 1–10ms"),
    ("🌕 Moon", "Mid-term\n$400/kg · 1.28s"),
    ("🔴 Mars", "Long-term\n$800/kg · 3–22min"),
]
for i, (label, desc) in enumerate(domains):
    x = 1357900 + i * 3250000
    add_box(slide, label, x, 1882905, 2900000, 700000,
            fill_color=NAVY, text_color=WHITE, size=36, bold=True)
    add_box(slide, desc, x, 2582905, 2900000, 700000,
            fill_color=LIGHT_BG, text_color=BLACK, size=15, bold=False)

details = [
    "•   LEO: Vacuum cooling, near-constant solar, Starlink mesh relay, lowest launch cost",
    "•   Moon: 40K cold sink (free cooling), 92% polar solar, confirmed water ice (LCROSS 2009)",
    "•   Mars: CO₂ atmosphere aids cooling, subsurface water, 586 W/m² solar flux",
]
add_multiline(slide, details, CONTENT_L, 3800000, CONTENT_W, 420000,
              size=16, color=BLACK)

add_text(slide, "22 candidate sites  •  7 scoring dimensions  •  Physics-based TCO model",
         CONTENT_L, 5200000, CONTENT_W, 350000,
         size=16, bold=False, color=NAVY)

# ================================================================
# SLIDE 4: 7 Evaluation Dimensions
# ================================================================
slide = prs.slides.add_slide(blank_layout)
slide.background.fill.solid()
slide.background.fill.fore_color.rgb = WHITE
add_bars(slide)
add_title(slide, "7 Evaluation Dimensions")

# Table header
cols = [
    (MARGIN_L, 500000, "#"),
    (MARGIN_L + 500000, 3200000, "Dimension"),
    (MARGIN_L + 3700000, 4500000, "Formula"),
    (MARGIN_L + 8200000, 2200000, "Data Source"),
]
for x, w, label in cols:
    add_box(slide, label, x, 1400000, w, 450000,
            fill_color=NAVY, text_color=WHITE, size=14, bold=True)

# Table rows
rows = [
    ("1", "Solar Power", "solar_flux × availability × 100", "LRO/LOLA, MOLA"),
    ("2", "Cooling", "εσA(T⁴_hot − T⁴_cold) + convective", "Diviner, Mars climate"),
    ("3", "Communication", "earth_comm_availability × 100", "Geometric + relay"),
    ("4", "Terrain", "(1 − surface_difficulty) × 100", "LOLA DEM, HiRISE"),
    ("5", "Resources", "resource_proximity × 100", "LCROSS, MRO radar"),
    ("6", "Radiation", "(1 − exposure) × 100", "CRaTER, Mars RAD"),
    ("7", "Cost (TCO)", "9-component 10yr model", "Starship economics"),
]
row_h = 430000
for i, (num, dim, formula, source) in enumerate(rows):
    y = 1850000 + i * row_h
    if i % 2 == 0:
        shape = slide.shapes.add_shape(1, MARGIN_L, y, 10400000, row_h)
        shape.fill.solid()
        shape.fill.fore_color.rgb = LIGHT_BG
        shape.line.fill.background()
    add_text(slide, num, CONTENT_L, y, 400000, row_h, size=16, bold=True, color=NAVY)
    add_text(slide, dim, CONTENT_L + 500000, y, 3000000, row_h, size=16, bold=True, color=BLACK)
    add_text(slide, formula, CONTENT_L + 3700000, y, 4300000, row_h, size=14, color=BLACK)
    add_text(slide, source, CONTENT_L + 8200000, y, 2100000, row_h, size=12, color=GRAY)

# Formula bar
add_box(slide, "Final Score = Σ(score_i × weight_i) / Σ(weight_i)  —  weights vary by workload type",
        MARGIN_L, 5200000, 10400000, 500000,
        fill_color=NAVY, text_color=WHITE, size=14, bold=True)

# ================================================================
# SLIDE 5: Cross-Domain Comparison
# ================================================================
slide = prs.slides.add_slide(blank_layout)
slide.background.fill.solid()
slide.background.fill.fore_color.rgb = WHITE
add_bars(slide)
add_title(slide, "Cross-Domain Comparison")

# Header row
headers = [
    (MARGIN_L, 3500000, ""),
    (MARGIN_L + 3500000, 2200000, "🛰️ LEO"),
    (MARGIN_L + 5700000, 2200000, "🌕 Moon"),
    (MARGIN_L + 7900000, 2500000, "🔴 Mars"),
]
for x, w, label in headers:
    if label:
        add_box(slide, label, x, 1500000, w, 400000,
                fill_color=NAVY, text_color=WHITE, size=16, bold=True)

comp_rows = [
    ("Best Site", "Starlink-Adjacent", "Connecting Ridge", "Arcadia Planitia"),
    ("Score", "78 / 100", "74 / 100", "56 / 100"),
    ("Est. TCO (10yr)", "$261M", "$330M", "$1.2B+"),
    ("Latency", "1–10 ms", "1.28 sec", "3–22 min"),
    ("Cooling Score", "60", "93", "70"),
    ("Launch $/kg", "$100", "$400", "$800"),
]
for i, (label, leo, moon, mars) in enumerate(comp_rows):
    y = 1950000 + i * 420000
    if i % 2 == 0:
        shape = slide.shapes.add_shape(1, MARGIN_L, y, 10400000, 420000)
        shape.fill.solid()
        shape.fill.fore_color.rgb = LIGHT_BG
        shape.line.fill.background()
    add_text(slide, label, CONTENT_L, y, 3400000, 420000, size=15, bold=True, color=BLACK)
    add_text(slide, leo, CONTENT_L + 3500000, y, 2100000, 420000, size=15, color=BLACK)
    add_text(slide, moon, CONTENT_L + 5700000, y, 2100000, 420000, size=15, color=BLACK)
    add_text(slide, mars, CONTENT_L + 7900000, y, 2400000, 420000, size=15, color=BLACK)

add_text(slide, "LEO wins on cost & latency  •  Moon wins on cooling & resources  •  Mars is strategic long-term",
         CONTENT_L, 4700000, CONTENT_W, 350000, size=16, bold=True, color=NAVY)

# ================================================================
# SLIDE 6: Why Not Just Earth?
# ================================================================
slide = prs.slides.add_slide(blank_layout)
slide.background.fill.solid()
slide.background.fill.fore_color.rgb = WHITE
add_bars(slide)
add_title(slide, "Why Not Just Earth?")

add_text(slide, "SemiAnalysis and FluidStack have solved Earth-side infrastructure.",
         CONTENT_L, 1500000, CONTENT_W, 400000, size=22, bold=True, color=BLACK)
add_text(slide, "Space Machine answers: what comes AFTER Earth?",
         CONTENT_L, 1950000, CONTENT_W, 400000, size=18, color=GRAY)

# Two columns
add_box(slide, "Earth Limits", MARGIN_L, 2600000, 5000000, 450000,
        fill_color=LIGHT_BG, text_color=BLACK, size=16, bold=True)
add_box(slide, "Space Advantages", MARGIN_L + 5200000, 2600000, 5200000, 450000,
        fill_color=NAVY, text_color=WHITE, size=16, bold=True)

earth_items = [
    "PUE ~1.3–1.6 (40% cooling cost)",
    "Grid capacity bottleneck",
    "NIMBYism, permitting delays",
    "Climate risk (floods, heat)",
    "Single-planet failure risk",
]
space_items = [
    "PUE ~1.0 (vacuum = free cooling)",
    "Unlimited solar, no grid needed",
    "No neighbors, no permits",
    "Geologically stable",
    "Off-planet disaster recovery",
]
for i, (e, s) in enumerate(zip(earth_items, space_items)):
    y = 3100000 + i * 380000
    add_text(slide, e, CONTENT_L, y, 4800000, 380000, size=15, color=GRAY)
    add_text(slide, s, CONTENT_L + 5200000, y, 5000000, 380000, size=15, bold=True, color=BLACK)

add_box(slide, '"SemiAnalysis tells us WHERE on Earth. Space Machine tells us WHERE after Earth."',
        MARGIN_L, 5200000, 10363200, 600000,
        fill_color=NAVY, text_color=WHITE, size=18, bold=True)

# ================================================================
# SLIDE 7: Live Demo
# ================================================================
slide = prs.slides.add_slide(blank_layout)
slide.background.fill.solid()
slide.background.fill.fore_color.rgb = WHITE
add_bars(slide)
add_title(slide, "Live Demo")

add_box(slide, "$ python run.py", MARGIN_L, 1600000, 10400000, 700000,
        fill_color=NAVY, text_color=WHITE, size=36, bold=True)

bullets = [
    "•   3D interactive Earth with LEO orbital rings (CesiumJS + Bing Maps)",
    "•   3D Moon with NASA LRO terrain (1m polar resolution)",
    "•   3D Mars with NASA MOLA + Viking colorized imagery",
    "•   Click any site → two-step fly-to → 7-dimension scoring panel",
    "•   Radar chart + 10-year TCO cost breakdown per site",
]
add_multiline(slide, bullets, CONTENT_L, 2700000, CONTENT_W, 450000,
              size=20, color=BLACK)

add_box(slide, "--domain leo    --type batch_training    --budget 5e9",
        MARGIN_L, 5100000, 10400000, 600000,
        fill_color=LIGHT_BG, text_color=BLACK, size=14, bold=False)

# ================================================================
# SLIDE 8: Architecture
# ================================================================
slide = prs.slides.add_slide(blank_layout)
slide.background.fill.solid()
slide.background.fill.fore_color.rgb = WHITE
add_bars(slide)
add_title(slide, "Architecture")

# Three columns
arch_cols = [
    ("Core Engine", ["models.py", "sites.py (22 sites)", "physics.py (3 domains)", "scoring.py"]),
    ("Data Sources", ["NASA LRO/LOLA", "NASA MOLA/Viking", "NASA MRO HiRISE", "Starship economics"]),
    ("Visualization", ["CesiumJS 3D Earth", "CesiumJS Moon Terrain", "CesiumJS Mars Terrain", "Orbit polylines"]),
]
for col, (header, items) in enumerate(arch_cols):
    x = 1096000 + col * 3400000
    add_box(slide, header, x, 1500000, 3200000, 500000,
            fill_color=NAVY, text_color=WHITE, size=18, bold=True)
    for row, item in enumerate(items):
        y = 2000000 + row * 500000
        if row % 2 == 0:
            shape = slide.shapes.add_shape(1, x, y, 3200000, 500000)
            shape.fill.solid()
            shape.fill.fore_color.rgb = LIGHT_BG
            shape.line.fill.background()
        add_text(slide, item, x + 100000, y, 3000000, 500000, size=14, color=BLACK)

add_text(slide, "Stack: Python 3 + CesiumJS + NASA APIs  •  All formulas auditable  •  Same inputs = same outputs",
         CONTENT_L, 4500000, CONTENT_W, 400000, size=16, color=NAVY)

# ================================================================
# SLIDE 9: Closing
# ================================================================
slide = prs.slides.add_slide(blank_layout)
slide.background.fill.solid()
slide.background.fill.fore_color.rgb = WHITE
add_bars(slide)

add_text(slide, "SPACE MACHINE", MARGIN_L, 2200000, 10363200, 800000,
         size=56, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

shape = slide.shapes.add_shape(1, 4696000, 3100000, 2800000, 25000)
shape.fill.solid()
shape.fill.fore_color.rgb = NAVY
shape.line.fill.background()

add_text(slide, '"You solved Dirt to Decode on Earth.\nWe extended it to the stars."',
         MARGIN_L, 3400000, 10363200, 700000,
         size=18, color=GRAY, align=PP_ALIGN.CENTER)

add_text(slide, "From Power to Prefill — across LEO, Moon, and Mars.",
         MARGIN_L, 4400000, 10363200, 400000,
         size=20, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

# Footer override
txBox = slide.shapes.add_textbox(MARGIN_L, FOOTER_TEXT_Y, 10363200, 350000)
tf = txBox.text_frame
run = tf.paragraphs[0].add_run()
run.text = "Troy  |  SemiAnalysis x FluidStack Hackathon  |  March 2026"
run.font.size = Pt(11)
run.font.color.rgb = WHITE

# ================================================================
# SAVE
# ================================================================
output = "/Users/yanweicheng/Desktop/加密创业项目/Hackathon/space machine/Space_Machine_Demo.pptx"
prs.save(output)
print(f"Saved to {output}")
