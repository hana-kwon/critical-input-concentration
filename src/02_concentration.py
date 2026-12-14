"""Removal simulation and Figure 1: how concentrated is each critical input in one supplier country?

For each input group, in the year before its first export control, remove the largest exporter and report
  (A) the share of world imports lost, excluding the removed country's own imports, and
  (B) the number of importing countries that would lose half or more of their imports.

Input : data/interim/baci_critical_2017_2024.csv.gz (from src/01_extract_baci.py)
Output: outputs/concentration_summary.csv, outputs/figure1_concentration.{pdf,png}

Run   : python src/02_concentration.py                  # recompute from the BACI extract and check the numbers
        python src/02_concentration.py --from-summary   # redraw the figure from outputs/concentration_summary.csv
"""
import argparse
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[1]
FLOWS = ROOT / "data" / "interim" / "baci_critical_2017_2024.csv.gz"
OUT = ROOT / "outputs"
SUMMARY = OUT / "concentration_summary.csv"

# BACI country codes of the exporters that come out on top; Taiwan appears in BACI as "Other Asia, nes" (490).
NAMES = {156: "China", 410: "Korea", 392: "Japan", 104: "Myanmar", 490: "Taiwan"}
# Published values: (percent of world imports lost, importers losing half or more, importers).
PUBLISHED = [(64, 104, 210), (57, 37, 172), (34, 5, 204), (31, 12, 85), (30, 2, 177), (26, 1, 138), (25, 1, 201), (17, 2, 211)]


def removal_simulation(flows: pd.DataFrame, groups: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for g in groups.itertuples():
        x = flows[(flows.group == g.group) & (flows.t == int(g.base_year))]
        top = int(x.groupby("i").v.sum().idxmax())          # largest exporter in the base year
        y = x[x.j != top]                                     # drop the removed country's own imports
        share = y[y.i == top].v.sum() / y.v.sum()
        imp = y.groupby("j").v.sum()
        dep = y[y.i == top].groupby("j").v.sum().reindex(imp.index, fill_value=0) / imp
        rows.append(dict(group=g.group, base_year=int(g.base_year), label=g.label, removed=NAMES.get(top, str(top)),
                         share_lost=share, n_half=int((dep >= 0.5).sum()), n_importers=int((imp > 0).sum())))
    return pd.DataFrame(rows)


def draw(R: pd.DataFrame) -> None:
    serif = "Times New Roman" if any("Times New Roman" in f.name for f in font_manager.fontManager.ttflist) else "serif"
    plt.rcParams.update({"font.family": serif, "font.size": 10, "axes.titlesize": 11, "axes.titlelocation": "left",
                         "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6,
                         "xtick.major.width": 0.6, "ytick.major.size": 0, "pdf.fonttype": 42})
    blue = "#0072B2"  # Okabe-Ito blue
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.5, 3.4), layout="constrained", gridspec_kw={"width_ratios": [1.6, 1]})
    y = list(range(len(R)))[::-1]
    a1.barh(y, 100 * R.share_lost, color=blue, height=0.6)
    for yy, r in zip(y, R.itertuples()):
        a1.text(100 * r.share_lost + 1.5, yy, f"{100 * r.share_lost:.0f}% ({r.removed})", va="center", fontsize=8.5)
    a1.set_yticks(y)
    a1.set_yticklabels([f"{r.label} [{r.base_year}]" for r in R.itertuples()], fontsize=8.5)
    a1.set_xlim(0, 100)
    a1.set_xlabel("Share of world imports lost (percent)")
    a1.set_title("A. Removing the largest exporter", fontweight="normal")
    a2.barh(y, R.n_half, color=blue, height=0.6)
    for yy, r in zip(y, R.itertuples()):
        a2.text(r.n_half + 2, yy, f"{r.n_half} of {r.n_importers}", va="center", fontsize=8.5)
    a2.set_yticks([])
    a2.set_xlim(0, 135)
    a2.set_xlabel("Importers losing half or more")
    a2.set_title("B. Importers exposed", fontweight="normal")
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / "figure1_concentration.pdf")
    fig.savefig(OUT / "figure1_concentration.png", dpi=300)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-summary", action="store_true", help="redraw from outputs/concentration_summary.csv")
    ap.add_argument("--no-check", action="store_true", help="skip the comparison with the published numbers")
    args = ap.parse_args()

    if args.from_summary:
        R = pd.read_csv(SUMMARY)
    else:
        groups = pd.read_csv(ROOT / "config" / "hs_groups.csv", dtype=str)
        R = removal_simulation(pd.read_csv(FLOWS), groups)
        if not args.no_check:
            got = [(round(100 * a), b, c) for a, b, c in zip(R.share_lost, R.n_half, R.n_importers)]
            assert got == PUBLISHED, f"numbers differ from the published figure: {got}"
            print("all 8 groups match the published figure")
        R.to_csv(SUMMARY, index=False)
    draw(R)
    print(R.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
