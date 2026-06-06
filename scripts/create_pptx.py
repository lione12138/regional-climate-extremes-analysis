"""Create an editable 9-slide PowerPoint version of the presentation."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
SLIDE_DIR = ROOT / "presentation" / "slides"
FIG = ROOT / "outputs" / "figures"
MAP = ROOT / "outputs" / "maps"

BLUE = RGBColor(30, 100, 200)
YELLOW = RGBColor(255, 210, 0)
INK = RGBColor(32, 32, 32)
MUTED = RGBColor(95, 95, 95)
PALE = RGBColor(233, 240, 250)
WHITE = RGBColor(255, 255, 255)
LINE = RGBColor(218, 222, 230)


def textbox(slide, x, y, w, h, text, size=18, bold=False, color=INK, align=None):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    p = tf.paragraphs[0]
    if align:
        p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = "Arial"
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    return box


def header(slide, title, section):
    textbox(slide, 0.65, 0.36, 8.8, 0.45, title, 28, True)
    textbox(slide, 10.0, 0.46, 2.35, 0.25, section, 10, True, BLUE, PP_ALIGN.RIGHT)
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(0.96), Inches(11.7), Inches(0.04))
    line.fill.solid()
    line.fill.fore_color.rgb = YELLOW
    line.line.fill.background()


def footer(slide, text):
    textbox(slide, 0.65, 7.06, 8.0, 0.22, text, 9, False, MUTED)


def content_slide(prs, title, section, footer_text):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(slide, title, section)
    footer(slide, footer_text)
    return slide


def metric(slide, x, y, w, h, value, label):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = PALE
    shape.line.color.rgb = LINE
    top = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.08))
    top.fill.solid()
    top.fill.fore_color.rgb = BLUE
    top.line.fill.background()
    textbox(slide, x + 0.14, y + 0.18, w - 0.28, 0.34, value, 23, True, BLUE)
    textbox(slide, x + 0.14, y + 0.64, w - 0.28, h - 0.7, label, 12.5)


def bullet_list(slide, x, y, w, h, items, size=18):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.level = 0
        p.font.name = "Arial"
        p.font.size = Pt(size)
        p.font.color.rgb = INK
        p.space_after = Pt(9)
    return box


def image(slide, path, x, y, w, h):
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def note(slide, x, y, w, h, text):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(255, 247, 204)
    shape.line.color.rgb = YELLOW
    textbox(slide, x + 0.12, y + 0.10, w - 0.24, h - 0.16, text, 12.5)


def flow_node(slide, x, y, w, h, title, lines, fill=WHITE):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = LINE
    top = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.08))
    top.fill.solid()
    top.fill.fore_color.rgb = BLUE
    top.line.fill.background()
    textbox(slide, x + 0.12, y + 0.15, w - 0.24, 0.28, title, 13.5, True, BLUE)
    textbox(slide, x + 0.16, y + 0.55, w - 0.28, h - 0.65, "\n".join(lines), 10.5, False, MUTED)


def table(slide, x, y, w, rows):
    row_h = 0.46
    for i, row in enumerate(rows):
        for j, txt in enumerate(row):
            cw = w / len(row)
            cell = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x + j * cw), Inches(y + i * row_h), Inches(cw), Inches(row_h))
            cell.fill.solid()
            cell.fill.fore_color.rgb = BLUE if i == 0 else WHITE
            cell.line.color.rgb = LINE
            textbox(slide, x + j * cw + 0.08, y + i * row_h + 0.08, cw - 0.16, row_h - 0.1, txt, 11.5, i == 0 or j == len(row) - 1, WHITE if i == 0 else INK)


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    panel = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(4.75), Inches(7.5))
    panel.fill.solid()
    panel.fill.fore_color.rgb = BLUE
    panel.line.fill.background()
    textbox(slide, 0.55, 0.60, 3.8, 0.55, "Ghent University", 22, True, WHITE)
    textbox(slide, 0.55, 5.65, 3.8, 0.72, "CMIP6 daily climate analysis\nHistorical + SSP3-7.0", 15, False, WHITE)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(5.36), Inches(0.86), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = YELLOW
    bar.line.fill.background()
    textbox(slide, 5.3, 1.10, 6.8, 0.35, "Integrated water service adaptation", 14, True, BLUE)
    textbox(slide, 5.3, 1.55, 6.8, 1.40, "Climate Change Signals over Northern Italy", 38, True)
    textbox(slide, 5.3, 3.25, 6.9, 0.72, "Exploratory analysis using MRI-ESM2-0 daily temperature and precipitation.", 18, False, MUTED)
    textbox(slide, 5.3, 4.08, 6.9, 0.72, "Main message: clearest signal is warming; precipitation change appears more through variability and extremes than annual totals.", 16, False, INK)
    textbox(slide, 5.3, 5.15, 6.8, 0.75, "Liuhuang Luo\nRegion: 43-46 N, 10-13 E", 14)

    slide = content_slide(prs, "Task, Data, and Study Region", "01 / Setup", "Historical and scenario experiments are kept conceptually separate")
    bullet_list(slide, 0.85, 1.25, 4.25, 3.0, ["Historical experiment: 1990-2014", "SSP3-7.0: 2071-2100 and 2091-2100", "Model: MRI-ESM2-0, r1i1p1f1, gn grid", "Frequency: daily outputs", "Variables: tas and pr"], 16)
    note(slide, 0.85, 4.65, 4.25, 0.85, "tas = near-surface air temperature; pr = precipitation flux.")
    image(slide, MAP / "study_region_map.png", 5.35, 1.15, 6.8, 5.55)

    slide = content_slide(prs, "Workflow", "02 / Method", "Two outputs: mean-climate change and extreme-precipitation change")
    textbox(slide, 0.75, 1.18, 11.5, 0.35, "From CMIP6 daily outputs to climate indicators for water-service adaptation", 15, False, MUTED)
    flow_node(slide, 0.75, 2.42, 2.20, 1.95, "Data input", [
        "MRI-ESM2-0 daily tas and pr",
        "historical 1990-2014",
        "SSP3-7.0 2071-2100 and 2091-2100",
    ])
    flow_node(slide, 3.38, 2.42, 2.05, 1.95, "Preprocessing", [
        "Unit conversion",
        "Spatial subset: 43-46 N, 10-13 E",
        "Cosine-latitude weighted regional daily series",
    ])
    flow_node(slide, 6.05, 1.62, 2.55, 1.55, "Mean climate analysis", [
        "Compare 1990-2014 and 2091-2100",
        "Annual, monthly and distributional changes",
        "Temperature and precipitation",
    ])
    flow_node(slide, 6.05, 4.05, 2.55, 1.72, "Extreme analysis", [
        "Use 2071-2100 daily precipitation",
        "Extract annual maximum daily precipitation",
        "Fit GEV; estimate 10-year and 20-year return levels",
    ])
    flow_node(slide, 9.65, 2.42, 2.55, 1.95, "Interpretation", [
        "Assess statistical evidence and uncertainty",
        "Keep single-model limits explicit",
        "Translate indicators into water-service implications",
    ], RGBColor(255, 253, 240))
    textbox(slide, 3.00, 3.18, 0.32, 0.25, "→", 20, True, BLUE, PP_ALIGN.CENTER)
    textbox(slide, 5.55, 2.42, 0.34, 0.28, "↗", 20, True, BLUE, PP_ALIGN.CENTER)
    textbox(slide, 5.55, 4.10, 0.34, 0.28, "↘", 20, True, BLUE, PP_ALIGN.CENTER)
    textbox(slide, 8.82, 2.42, 0.34, 0.28, "↘", 20, True, BLUE, PP_ALIGN.CENTER)
    textbox(slide, 8.82, 4.10, 0.34, 0.28, "↗", 20, True, BLUE, PP_ALIGN.CENTER)
    note(slide, 2.5, 6.25, 8.35, 0.50, "The workflow separates mean-climate change from extreme-precipitation change before translating both into adaptation questions.")

    slide = content_slide(prs, "Temperature: Robust Warming Signal", "03 / Results", "Temperature is the least ambiguous signal in this single-model comparison")
    metric(slide, 0.85, 1.25, 3.75, 1.15, "about +3.2 °C", "Annual mean temperature\n13.91 -> 17.11 °C")
    metric(slide, 0.85, 2.62, 3.75, 1.15, "12 / 12 months", "Future period is warmer\nConsistent seasonal signal")
    metric(slide, 0.85, 3.99, 3.75, 1.15, "Clear annual signal", "Annual aggregates support warming; daily distributions are supporting evidence.")
    note(slide, 0.85, 5.52, 3.75, 0.85, "Interpretation: in this single-model analysis, temperature change is the most stable climate signal and may increase evaporative demand and seasonal water-service pressure.")
    image(slide, FIG / "monthly_temperature_climatology.png", 5.05, 1.18, 7.15, 5.35)
    textbox(slide, 5.08, 6.60, 7.05, 0.28, "Monthly mean temperature: historical vs SSP3-7.0 late century. Regional cosine-latitude weighted mean over 43-46 N, 10-13 E.", 8.5, False, MUTED)

    slide = content_slide(prs, "Precipitation: Weak Annual Signal, Relevant Seasonal Structure", "04 / Results", "Weak annual-total signal does not mean weak water-service relevance")
    image(slide, FIG / "monthly_precipitation_climatology.png", 0.75, 1.18, 7.05, 5.20)
    textbox(slide, 0.78, 6.48, 7.0, 0.33, "Monthly precipitation climatology: historical vs SSP3-7.0 late century. Regional cosine-latitude weighted mean over 43-46 N, 10-13 E; annual totals are computed from daily precipitation after unit conversion.", 8.5, False, MUTED)
    metric(slide, 8.25, 1.20, 3.75, 1.25, "+1.3%", "Annual total precipitation\n779 -> 789 mm/year\nNot statistically significant")
    metric(slide, 8.25, 2.70, 3.75, 1.25, "Seasonal structure", "Monthly changes are not uniform; annual totals can hide compensation.")
    metric(slide, 8.25, 4.20, 3.75, 1.25, "Operational meaning", "Risk depends on timing, variability and extremes, not only annual totals.")
    note(slide, 8.25, 5.78, 3.75, 0.72, "Takeaway: precipitation does not show a robust annual-total increase in this single-model analysis. The more relevant signal is how rainfall is redistributed across seasons and extremes.")

    slide = content_slide(prs, "Projected Changes in Precipitation Extremes", "05 / Extremes", "Single-model, short-sample estimates. Return levels are indicative rather than definitive.")
    metric(slide, 0.75, 1.22, 3.25, 1.15, "1. Annual maxima", "Daily precipitation aggregated into annual maximum daily precipitation.")
    metric(slide, 0.75, 2.62, 3.25, 1.15, "2. GEV fit", "GEV fitted separately for 1990-2014 and 2071-2100 using maximum likelihood.")
    metric(slide, 0.75, 4.02, 3.25, 1.15, "3. Return levels", "10-year and 20-year return levels estimated and compared.")
    note(slide, 0.75, 5.42, 3.25, 0.58, "Block maxima approach, single CMIP6 model, regional mean precipitation.")
    note(slide, 0.75, 6.10, 3.25, 0.52, "Key result: 10-year RL 38.3 -> 43.5 mm/day; 20-year RL 42.1 -> 47.1 mm/day.")
    image(slide, FIG / "annual_max_precipitation_boxplot.png", 4.35, 1.18, 7.7, 3.35)
    image(slide, FIG / "gev_return_level_comparison_10-20yr.png", 4.35, 4.77, 7.7, 1.90)

    slide = content_slide(prs, "Confidence and Limitations", "06 / Interpretation", "The main result is also which changes are robust enough to guide interpretation")
    textbox(slide, 0.85, 1.18, 10.7, 0.34, "The signals are not equally robust in a single-model analysis.", 15, False, MUTED)
    flow_node(slide, 0.85, 1.85, 3.55, 2.75, "Robust warming", [
        "High confidence",
        "Annual mean temperature increases clearly.",
        "The warming signal appears across all months and is less sensitive to the statistical method.",
    ])
    flow_node(slide, 4.85, 1.85, 3.55, 2.75, "Possible increase in extremes", [
        "Moderate confidence",
        "Annual maximum precipitation and 10-year / 20-year return levels suggest intensification.",
        "Estimates remain indicative because annual-maximum samples are short.",
    ])
    flow_node(slide, 8.85, 1.85, 3.55, 2.75, "Annual precipitation total", [
        "Low confidence",
        "Annual-total precipitation shows only weak change and is not statistically significant.",
        "Daily precipitation changes should be interpreted through aggregated or extreme metrics rather than raw daily p-values.",
    ], RGBColor(248, 249, 251))
    note(slide, 1.00, 5.12, 11.2, 0.58, "Limitations: single CMIP6 model; short and unequal analysis periods; autocorrelation in daily data; longer return-period estimates not emphasized; no multi-model uncertainty assessment yet.")
    textbox(slide, 1.05, 6.04, 10.9, 0.34, "Next step: extend to a multi-model ensemble and translate climate indicators into water-service stress metrics.", 13.5, True, BLUE)

    slide = content_slide(prs, "From Climate Signals to Water-Service Stress Indicators", "07 / Adaptation", "Implications are first-pass indicators, not final design values")
    flow_node(slide, 0.75, 1.25, 3.65, 4.45, "Warming", [
        "Climate signal:",
        "about +3.2 C annual mean temperature",
        "",
        "Operational pressure:",
        "Higher evaporative demand and seasonal stress",
        "",
        "Adaptation question:",
        "How may demand, losses and drought-period pressure change?",
    ])
    flow_node(slide, 4.85, 1.25, 3.65, 4.45, "Annual precipitation", [
        "Climate signal:",
        "+1.3%, not statistically significant",
        "",
        "Operational pressure:",
        "Annual totals alone are insufficient for planning",
        "",
        "Adaptation question:",
        "Which seasonal shifts matter for storage and supply planning?",
    ])
    flow_node(slide, 8.95, 1.25, 3.65, 4.45, "Precipitation extremes", [
        "Climate signal:",
        "Higher 10-year and 20-year return levels",
        "",
        "Operational pressure:",
        "Drainage and combined sewer stress may increase",
        "",
        "Adaptation question:",
        "Which design thresholds become more frequently exceeded?",
    ])
    note(slide, 0.95, 6.08, 11.3, 0.56, "Application focus: the most useful indicators for water-service adaptation are not annual means alone, but demand stress, drainage exceedance and seasonal storage pressure.")

    slide = content_slide(prs, "Conclusion: From Climate Signals to Adaptation Screening", "08 / Close", "Reproducible workflow, cautious interpretation, adaptation-oriented indicators")
    callout = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.85), Inches(1.35), Inches(5.0), Inches(4.55))
    callout.fill.solid()
    callout.fill.fore_color.rgb = BLUE
    callout.line.fill.background()
    textbox(slide, 1.15, 1.72, 4.35, 0.34, "Main conclusion", 17, True, WHITE)
    textbox(slide, 1.15, 2.20, 4.35, 2.75, "In this single-model analysis, warming is the most robust signal.\n\nFor precipitation, adaptation relevance appears more through seasonal structure and possible daily-extreme intensification than through annual totals.", 19, True, WHITE)
    metric(slide, 6.45, 1.28, 5.45, 0.95, "Robust signal", "Annual mean temperature increases by about +3.2 C.")
    metric(slide, 6.45, 2.50, 5.45, 0.95, "Weak annual rainfall signal", "Annual precipitation changes by only +1.3% and is not statistically significant.")
    metric(slide, 6.45, 3.72, 5.45, 0.95, "Indicative extreme signal", "Annual maximum daily precipitation increases by +14.6%, while GEV return levels should be interpreted cautiously.")
    note(slide, 6.45, 5.12, 5.45, 0.62, "Next step: extend to a multi-model ensemble and translate selected climate indicators into water-service stress metrics.")
    textbox(slide, 6.50, 6.05, 5.35, 0.28, "Scope: reproducible single-model workflow demonstration, not a final robust projection.", 10.5, False, MUTED)

    output = SLIDE_DIR / "climate_analysis_presentation.pptx"
    prs.save(output)
    return output


def main() -> None:
    output = build()
    print(f"Created {output}")


if __name__ == "__main__":
    main()
