"""Rebuild the RQ1 table and text; verify and reference the existing Figure 15."""

import csv
import math
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
ENDPOINT = Path("tables/12_endpoint_2025_vs_2019_annual.csv")
ANNUAL = Path("tables/02_annual_counts_and_composition.csv")
MONTHLY = Path("data/monthly_panel_independent.csv")
SUPPLEMENT = Path(".")
FIGURE = Path("figures/15_arrivals_change_waterfall")
BASE, COMP = 2019, 2025
YEARS = (BASE, COMP)
LABELS = {
    "arrivals": "Total visitor trips",
    "same_day": "Same-day visitor trips",
    "overnight": "Overnight visitor trips",
}
KEYS = tuple(LABELS)
TABLE_NAME = "rq1_2019_vs_2025_composition.csv"
SOURCE = "Statistics and Census Service (DSEC), Macao"


def rows(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def integer(value):
    number = Decimal(value)
    require(number.is_finite() and number == number.to_integral_value(), f"Expected an integer: {value}")
    return int(number)


def share(counts, key):
    return 100 * counts[key] / counts["arrivals"]


def load_and_check():
    endpoint, annual, monthly = (rows(path) for path in (ENDPOINT, ANNUAL, MONTHLY))
    counts, changes = {}, {}
    for year in YEARS:
        annual_match = [row for row in annual if integer(row["year"]) == year]
        require(len(annual_match) == 1, f"Table 02: expected one annual row for {year}")
        counts[year] = {key: integer(annual_match[0][key]) for key in KEYS}
        values = counts[year]
        require(values["arrivals"] > 0 and min(values.values()) >= 0, f"Invalid counts for {year}")
        require(values["same_day"] + values["overnight"] == values["arrivals"], f"Annual sum mismatch for {year}")
        require(math.isclose(float(annual_match[0]["same_day_share_pct"]), share(values, "same_day"),
                             rel_tol=0, abs_tol=1e-8), f"Table 02: same-day share mismatch for {year}")
        year_months = [row for row in monthly if integer(row["year"]) == year]
        require(sorted(integer(row["month"]) for row in year_months) == list(range(1, 13)),
                f"Expected one observation for each month of {year}")
        for row in year_months:
            gap = integer(row["arrivals"]) - integer(row["same_day"]) - integer(row["overnight"])
            require(gap == integer(row["arrivals_identity_gap"]) == 0,
                    f"Monthly identity mismatch for {year}-{row['month']}")
        for key in KEYS:
            require(sum(integer(row[key]) for row in year_months) == values[key],
                    f"Monthly aggregation disagrees with Table 02: {year} {key}")
    for key in KEYS:
        match = [row for row in endpoint if row["metric"] == key
                 and integer(row["baseline_year"]) == BASE and integer(row["comparison_year"]) == COMP]
        require(len(match) == 1, f"Table 12: expected one endpoint row for {key}")
        row = match[0]
        b, c = counts[BASE][key], counts[COMP][key]
        changes[key] = c - b
        require(row["unit"] == "visitor trips" and integer(row["baseline_value"]) == b
                and integer(row["comparison_value"]) == c and integer(row["absolute_change"]) == c - b,
                f"Table 12: counts, change or unit mismatch for {key}")
    require(changes["same_day"] + changes["overnight"] == changes["arrivals"], "Net change does not reconcile")
    return counts, changes


def verify_existing_figure(delta):
    # Prefer the supplemental Notebook export over any integrated copy.
    for stem in (SUPPLEMENT / FIGURE, FIGURE):
        png, svg = (stem.with_suffix(ext) for ext in (".png", ".svg"))
        if (ROOT / png).is_file() and (ROOT / svg).is_file():
            break
    else:
        raise FileNotFoundError(f"Expected an existing PNG/SVG pair at {SUPPLEMENT / FIGURE} or {FIGURE}")
    with (ROOT / png).open("rb") as handle:
        require(handle.read(8) == b"\x89PNG\r\n\x1a\n", f"Invalid PNG signature: {png}")
    svg_text = ["".join(node.itertext()).strip() for node in ElementTree.parse(ROOT / svg).getroot().iter()
                if node.tag.rsplit("}", 1)[-1] == "text"]
    expected = [f"{delta[k] / 1_000_000:+.2f}M" for k in ("same_day", "overnight", "arrivals")]
    observed = [label.replace("−", "-") for label in svg_text if label.startswith(("+", "−", "-"))]
    require(observed == expected, f"Figure 15 SVG labels differ: expected {expected}; got {observed}")
    return png, svg, expected


def composition_rows(base, comp, delta):
    for key in KEYS:
        a, b = share(base, key), share(comp, key)
        yield LABELS[key], base[key], a, comp[key], b, delta[key], b - a


def write_table(table):
    with (OUT / TABLE_NAME).open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["Visitor category", "2019 trips", "2019 share (%)", "2025 trips", "2025 share (%)",
                         "Change in trips (2025 - 2019)", "Change in share (percentage points)"])
        for label, n0, s0, n1, s1, dn, ds in table:
            writer.writerow([label, n0, f"{s0:.2f}", n1, f"{s1:.2f}", dn, f"{ds:.2f}"])


def write_results(base, comp, delta, table, png, svg):
    net_pct = 100 * delta["arrivals"] / base["arrivals"]
    _, _, s0, _, s1, _, ds = table[1]
    _, _, o0, _, o1, _, do = table[2]
    text = [
        "## Results",
        "",
        f"In the supplementary annual comparison, total visitor trips to Macao rose from {base['arrivals']:,} in 2019 "
        f"to {comp['arrivals']:,} in 2025, an increase of {delta['arrivals']:,} trips ({net_pct:.2f}%). "
        f"The increase of {delta['same_day']:,} same-day trips more than offset the decline of "
        f"{abs(delta['overnight']):,} overnight trips (Figure 15). The same-day share rose from {s0:.2f}% to {s1:.2f}% "
        f"(+{ds:.2f} percentage points), while the overnight share fell from {o0:.2f}% to {o1:.2f}% "
        f"(−{abs(do):.2f} percentage points). Thus, total arrivals exceeded the 2019 level, but overnight trips remained below it.",
        "",
        "## Visitor composition table",
        "",
        "| Visitor category | 2019 trips | 2019 share | 2025 trips | 2025 share | Change in trips | Change in share (pp) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for label, n0, s0, n1, s1, dn, ds in table:
        trip_change = f"{dn:+,}".replace("-", "−")
        pp = f"{ds:+.2f}".replace("-", "−") if ds else "0.00"
        text.append(f"| {label} | {n0:,} | {s0:.2f}% | {n1:,} | {s1:.2f}% | {trip_change} | {pp} |")
    text.extend([
        "",
        "*Note:* Shares are calculated from annual trip counts using the total for the same year. Changes in share are calculated before rounding. "
        f"Source: {SOURCE}; project Tables 02 and 12, cross-checked against the validated monthly panel.",
        "",
        "## Figure 15 caption",
        "",
        "**Contributions of same-day and overnight trips to the change in Macao visitor arrivals, 2019–2025.** "
        "The waterfall shows changes relative to 2019, not annual visitor totals. In exact counts, "
        f"{delta['same_day']:+,} same-day trips and −{abs(delta['overnight']):,} overnight trips sum to "
        f"{delta['arrivals']:+,} trips. Bar labels are rounded to two decimals in millions of visits. "
        f"Source: {SOURCE}, annual visitor arrivals, project Table 12.",
        "",
        f"Existing Figure 15 exports: [PNG](../{png.as_posix()}) · [SVG](../{svg.as_posix()}).",
    ])
    (OUT / "rq1_results_and_caption.md").write_text("\n".join(text) + "\n", encoding="utf-8")


def write_handoff(base, comp, delta, png, svg, labels):
    lines = [
        "RQ1 annual visitor composition | Team 05 handoff",
        "",
        "Scope: annual endpoint supplement only. Keep the 2017–2019 vs 2023–2025 same-month comparison as the primary analysis.",
        "",
        "Generation steps:",
        "  1. Extract arrivals, same_day and overnight from Table 02 for 2019 and 2025. Validate the two annual rows against the monthly panel (12 unique months per year); confirm the two visitor types sum to total trips.",
        "  2. For each type, divide the annual trip count by total trips in the same year and multiply by 100; do not average monthly shares. Subtract the unrounded 2019 share from the unrounded 2025 share; round the reported percentages and percentage-point changes to two decimals.",
        "  3. Compute 2025 minus 2019 in trips and check against Table 12. Export the table and use the exact counts and shares in the English Results.",
        "  4. Reuse the supplemental Notebook's original Figure 15, a change waterfall with 2019 as the zero-change reference. The figure does not show the two annual totals; the table and Results provide them.",
        "",
        "Run from the Team05-Final-Analysis root:",
        "  py -3.12 rq1-composition/reproduce_rq1_composition.py",
        "  Or: python rq1-composition/reproduce_rq1_composition.py",
        "  Standard library only; reads the three source files and both figure formats without modifying them. No plotting or Notebook execution.",
        "",
        "Use these files (paths relative to the project root):",
        f"  Table: rq1-composition/{TABLE_NAME}",
        "  Report-ready table, Results and Figure 15 caption: rq1-composition/rq1_results_and_caption.md",
        f"  Figure 15 PNG: {png.as_posix()}",
        f"  Figure 15 SVG: {svg.as_posix()}",
        "  Reproduction script: rq1-composition/reproduce_rq1_composition.py",
        "  Earlier rq1_visitor_composition_waterfall.* files are not part of this handoff and are not rebuilt.",
        "",
        "Checks: PASS",
        f"  2019: {base['same_day']:,} + {base['overnight']:,} = {base['arrivals']:,} trips.",
        f"  2025: {comp['same_day']:,} + {comp['overnight']:,} = {comp['arrivals']:,} trips.",
        f"  Change: {delta['same_day']:+,} − {abs(delta['overnight']):,} = {delta['arrivals']:+,} trips.",
        "  All six year-by-category counts match across Tables 02 and 12 and the monthly sums (all gaps: 0 trips).",
        "  All 24 endpoint months are present once and reconcile individually (12 per year; all gaps: 0 trips).",
        "  Figure 15: " + ", ".join(labels) + " match the Table 12 changes at chart precision (millions of visits).",
        "  The script checks the SVG labels and the PNG file signature; the PNG labels were checked visually for handoff.",
        "",
        "Inputs: " + "; ".join(path.as_posix() for path in (ENDPOINT, ANNUAL, MONTHLY)),
    ]
    (OUT / "rq1_handoff.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("PASS: 24 endpoint months, both annual tables, and existing Figure 15 labels reconcile.")
    print(f"Net change: {delta['arrivals']:+,} visitor trips")
    print(f"Outputs: {OUT}")


def main():
    counts, delta = load_and_check()
    base, comp = counts[BASE], counts[COMP]
    png, svg, labels = verify_existing_figure(delta)
    table = list(composition_rows(base, comp, delta))
    write_table(table)
    write_results(base, comp, delta, table, png, svg)
    write_handoff(base, comp, delta, png, svg, labels)


if __name__ == "__main__":
    main()
