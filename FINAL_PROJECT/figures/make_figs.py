import sys, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
BLUE, ORANGE, RED = "#2a78d6", "#eb6834", "#e34948"
INK, INK2, MUTED, SURF, GRID = "#0b0b0b", "#52514e", "#898781", "#fcfcfb", "#e8e7e3"
HL = "#e3eefc"  # light blue highlight for "new" boxes
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
                     "axes.edgecolor": MUTED, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2,
                     "figure.facecolor": SURF, "axes.facecolor": SURF})


def box(ax, x, y, w, h, title, body, new=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=HL if new else "white", ec=BLUE if new else MUTED, lw=1.6 if new else 1))
    ax.text(x + 0.12, y + h - 0.18, title, weight="bold", va="top", fontsize=10)
    ax.text(x + 0.12, y + h - 0.55, body, va="top", fontsize=8.5, color=INK2, linespacing=1.4)


def arrow(ax, a, b):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=12, color=MUTED, lw=1.2))


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w * 1.0); ax.set_ylim(0, h * 1.0); ax.axis("off")
    return fig, ax


# Fig 1: leaf pipeline
fig, ax = canvas(11, 5.2)
ax.text(0.1, 5.0, "Topic 1 pipeline: learn 'healthy' per species and day, then score every leaf",
        weight="bold", fontsize=12, va="top")
W, H = 3.2, 1.55
box(ax, 0.1, 2.9, W, H, "1. Healthy control leaves", "one species, one measurement day\n~2,000 wavelengths, 400-2400 nm\nno stress labels used")
box(ax, 3.85, 2.9, W, H, "2. Preprocess", "log reflectance, 10 nm bins\ncentre on that day's healthy mean\nfull band + water-band (SWIR) set")
box(ax, 7.6, 2.9, W, H, "3. Learn 'normal' (one-class)", "PCA + Mahalanobis + recon. error\nIsolation Forest   [new]\nAutoencoder   [new]", new=True)
box(ax, 7.6, 0.6, W, H, "4. Score every trial leaf", "distance from healthy reference\naverage leaves per plant\nrank plants / varieties")
box(ax, 3.85, 0.6, W, H, "5. Evaluate (labels used here only)", "AUC vs NDVI and NDWI\nwhole-plant / whole-plot shuffles\ncorrected p-values   [new]", new=True)
box(ax, 0.1, 0.6, W, H, "6. Calibrate the alarm", "threshold set on held-out\nhealthy plants   [new]\nreport detection at 10% false alarms", new=True)
arrow(ax, (3.3, 3.67), (3.85, 3.67)); arrow(ax, (7.05, 3.67), (7.6, 3.67))
arrow(ax, (9.2, 2.9), (9.2, 2.15)); arrow(ax, (7.6, 1.37), (7.05, 1.37)); arrow(ax, (3.85, 1.37), (3.3, 1.37))
ax.text(0.1, 0.25, "Blue boxes = added or changed in this proposal.", fontsize=8.5, color=INK2)
fig.savefig(OUT / "fig1_leaf_pipeline.png", dpi=170, bbox_inches="tight"); plt.close(fig)


# Fig 2: leaf early results (two panels, each one AUC axis)
def style(ax, ylim):
    ax.set_ylim(*ylim); ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.axhline(0.5, color=MUTED, ls="--", lw=1)


fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2))
wk = ["days 0-3", "days 8-14", "days 15-21", "days 22-37"]
ours, ndvi = [0.48, 0.56, 0.60, 0.87], [0.59, 0.68, 0.60, 0.76]
x = range(len(wk))
style(a1, (0.3, 1.0))
a1.plot(x, ndvi, "-o", color=ORANGE, lw=2, ms=8, mec=SURF, mew=2, label="NDVI (2-band index)")
a1.plot(x, ours, "-o", color=BLUE, lw=2, ms=8, mec=SURF, mew=2, label="Healthy-reference score")
a1.annotate("0.87", (3, 0.87), xytext=(6, 4), textcoords="offset points", color=INK, weight="bold")
a1.annotate("NDVI earlier", (1, 0.68), xytext=(-20, 10), textcoords="offset points", color=INK2, fontsize=8.5)
a1.set_xticks(list(x), wk); a1.set_ylabel("AUC (0.5 = coin flip)")
a1.set_title("Greenhouse drought, 7 species, 128 plants", loc="left", fontsize=10.5, weight="bold")
a1.legend(frameon=False, loc="upper left", fontsize=8.5)

tr = ["Less rain\nonly", "+1.7 °C", "+3.4 °C", "+3.4 °C and\nless rain"]
o2, nd = [0.51, 0.58, 0.58, 0.65], [0.54, 0.56, 0.62, 0.62]
style(a2, (0.3, 1.0))
xs = list(range(len(tr)))
a2.bar([i - 0.17 for i in xs], [v - 0.3 for v in nd], 0.32, bottom=0.3, color=ORANGE, label="NDWI (leaf-water index)")
a2.bar([i + 0.17 for i in xs], [v - 0.3 for v in o2], 0.32, bottom=0.3, color=BLUE, label="Healthy-reference score")
a2.text(3.17, 0.665, "0.65", ha="center", weight="bold", fontsize=9)
a2.set_xticks(xs, tr); a2.set_ylabel("AUC vs ambient plots")
a2.set_title("Open-air field trial, 5 tree species, 3 summers", loc="left", fontsize=10.5, weight="bold")
a2.legend(frameon=False, loc="upper left", fontsize=8.5)
fig.tight_layout(); fig.savefig(OUT / "fig2_leaf_results.png", dpi=170, bbox_inches="tight"); plt.close(fig)


# Fig 3: climate pipeline
fig, ax = canvas(11, 5.2)
ax.text(0.1, 5.0, "Topic 2 pipeline: same alert budget, two definitions, credit only what beats chance",
        weight="bold", fontsize=12, va="top")
box(ax, 0.1, 2.9, W, H, "1. Daily weather, 1991-2024", "31 Philippine stations, NOAA [new]\n+ 12 global cities as contrast\ntemp, dewpoint [new], wind, rain", new=True)
box(ax, 3.85, 2.9, W, H, "2. Seasonal standardise", "normal = same date window\n(7 or 31 days), baseline 1991-2010\ntest period 2011-2024 kept unseen")
box(ax, 7.6, 2.9, W, H, "3. Flag 5% of baseline days", "marginal rule (each variable)\nGaussian, mixture model\nIsolation Forest, autoencoder [new]", new=True)
box(ax, 7.6, 0.6, W, H, "4. Compare on test years", "share of flagged days the\nrules disagree on\n+ flag rate per rule  [new]", new=True)
box(ax, 3.85, 0.6, W, H, "5. Subtract chance", "within-season shuffle null [new]\nbootstrap intervals\nexcess = observed - chance", new=True)
box(ax, 0.1, 0.6, W, H, "6. Cost curve and verdict", "excess vs temp-humidity coupling\n'index adequate' or\n'joint definition needed'")
arrow(ax, (3.3, 3.67), (3.85, 3.67)); arrow(ax, (7.05, 3.67), (7.6, 3.67))
arrow(ax, (9.2, 2.9), (9.2, 2.15)); arrow(ax, (7.6, 1.37), (7.05, 1.37)); arrow(ax, (3.85, 1.37), (3.3, 1.37))
ax.text(0.1, 0.25, "Blue boxes = added or changed in this proposal.", fontsize=8.5, color=INK2)
fig.savefig(OUT / "fig3_climate_pipeline.png", dpi=170, bbox_inches="tight"); plt.close(fig)


# Fig 4: climate early result, dumbbell (values read from the validation-phase figure, approx.)
cities = [("Singapore", .37, .645), ("Nairobi, KE", .30, .453), ("Sao Paulo, BR", .373, .471),
          ("Phoenix, US", .452, .518), ("Cairo, EG", .462, .522), ("Mumbai, IN", .296, .392),
          ("Reykjavik, IS", .472, .541), ("Manila, PH", .30, .373), ("Moscow, RU", .376, .268),
          ("Madrid, ES", .29, .254), ("Sydney, AU", .394, .36), ("London, UK", .293, .235)]
fig, ax = plt.subplots(figsize=(9, 5.2))
for i, (c, ch, ob) in enumerate(reversed(cities)):
    col = BLUE if ob > ch else RED
    ax.plot([ch, ob], [i, i], color=GRID, lw=3, solid_capstyle="round", zorder=1)
    ax.scatter(ch, i, s=60, facecolor=SURF, edgecolor=MUTED, lw=1.5, zorder=2)
    ax.scatter(ob, i, s=70, color=col, edgecolor=SURF, lw=1.5, zorder=3)
    ax.text(max(ch, ob) + 0.01, i, f"{ob - ch:+.2f}", va="center", fontsize=8.5, color=INK2)
ax.set_yticks(range(len(cities)), [c for c, _, _ in reversed(cities)])
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.tick_params(axis="y", length=0); ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
ax.set_xlim(0.2, 0.72); ax.set_xlabel("Share of flagged days the two rules disagree on")
ax.set_title("Validation phase: joint rule adds signal only where temperature and humidity are coupled\n"
             "Cities ordered from strongest to weakest coupling", loc="left", fontsize=10.5, weight="bold")
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([], [], marker="o", ls="", mfc=SURF, mec=MUTED, ms=8, label="chance level (shuffle null)"),
                   Line2D([], [], marker="o", ls="", color=BLUE, ms=8, label="observed: joint rule adds signal"),
                   Line2D([], [], marker="o", ls="", color=RED, ms=8, label="observed: adds nothing")],
          frameon=False, loc="lower right", fontsize=8.5)
fig.tight_layout(); fig.savefig(OUT / "fig4_climate_results.png", dpi=170, bbox_inches="tight"); plt.close(fig)

# Fig 5: Philippine stations, simplified local check (from data_audit/results/ph_quickcheck.csv)
import csv
ph = list(csv.DictReader(open(sys.argv[2])))
fig, ax = plt.subplots(figsize=(9, 5))
for r in ph:
    c, e = float(r["coupling"]), float(r["excess"])
    ax.scatter(c, e, s=70, color=BLUE if e > 0 else RED, edgecolor=SURF, lw=1.5, zorder=3)
for nm, dx, dy in [("Aparri", -8, 8), ("Iba/Luzon Island", 6, 0), ("Baguio", 6, -10), ("Mactan Cebu Intl", 6, 4),
                   ("Ninoy Aquino Intl", 6, -4), ("Francisco Bangoy Intl", -40, 10), ("Dipolog", 6, 2)]:
    r = next(x for x in ph if x["station"] == nm)
    lab = {"Iba/Luzon Island": "Iba", "Mactan Cebu Intl": "Cebu", "Ninoy Aquino Intl": "Manila (NAIA)",
           "Francisco Bangoy Intl": "Davao"}.get(nm, nm)
    ax.annotate(lab, (float(r["coupling"]), float(r["excess"])), xytext=(dx, dy), textcoords="offset points", fontsize=8.5, color=INK2)
ax.axhline(0, color=MUTED, ls="--", lw=1)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.grid(color=GRID, lw=0.8); ax.set_axisbelow(True)
ax.set_xlabel("Temperature-dewpoint coupling (|correlation| within season)")
ax.set_ylabel("Extra disagreement above chance")
ax.set_title("Local check on 31 Philippine NOAA stations, 1991-2024 (simplified, preliminary)\n"
             "The joint rule adds more where temperature and dewpoint move together", loc="left", fontsize=10.5, weight="bold")
fig.tight_layout(); fig.savefig(OUT / "fig5_ph_local_check.png", dpi=170, bbox_inches="tight"); plt.close(fig)
print("ok")
