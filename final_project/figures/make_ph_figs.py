"""Two explainer figures for the Philippine heat-humidity topic.
fig6: the core idea on real Aparri data (box rule vs joint rule, same 5% budget).
fig7: station map coloured by temperature-dewpoint coupling.
Usage: python -I make_ph_figs.py <gsod_dir with raw/<year>/98232099999.csv and phl.geo.json> <out_dir>
"""
import sys, json, pathlib
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

gdir, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
RES = pathlib.Path(__file__).resolve().parent.parent / "data_audit" / "results"
BLUE, ORANGE = "#2a78d6", "#eb6834"
INK, INK2, MUTED, SURF, GRID = "#0b0b0b", "#52514e", "#898781", "#fcfcfb", "#e8e7e3"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
                     "axes.edgecolor": MUTED, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2,
                     "figure.facecolor": SURF, "axes.facecolor": SURF})

# ---- fig6: Aparri, baseline years, +/-15 days around 15 May ----
df = pd.concat([pd.read_csv(f, usecols=["DATE", "TEMP", "DEWP"]) for f in sorted((gdir / "raw").glob("*/98232099999.csv"))])
df = df[(df.TEMP < 9999) & (df.DEWP < 9999)]
doy = pd.to_datetime(df.DATE).dt.day_of_year
df = df[abs(doy - 135) <= 15]
zt = ((df.TEMP - df.TEMP.mean()) / df.TEMP.std()).values
zd = ((df.DEWP - df.DEWP.mean()) / df.DEWP.std()).values
rho = np.corrcoef(zt, zd)[0, 1]
marg = np.maximum(abs(zt), abs(zd))
maha = (zt**2 - 2 * rho * zt * zd + zd**2) / (1 - rho**2)
mq, jq = np.quantile(marg, 0.95), np.quantile(maha, 0.95)
a, j = marg > mq, maha > jq
groups = [(~a & ~j, "normal under both rules", "#c9c7c1", 14),
          (a & j, "flagged by both", INK2, 22),
          (a & ~j, "flagged only by the single-variable rule", ORANGE, 30),
          (j & ~a, "missed by the single-variable rule,\ncaught by the joint rule", BLUE, 30)]
assert sum(m.sum() for m, *_ in groups) == len(zt)

fig, ax = plt.subplots(figsize=(7.6, 6.4))
for m, lab, c, s in groups:
    ax.scatter(zt[m], zd[m], s=s, c=c, edgecolors=SURF, linewidths=0.6, label=f"{lab} ({m.sum()})", zorder=3)
lim = max(abs(zt).max(), abs(zd).max()) + 0.3
ax.add_patch(plt.Rectangle((-mq, -mq), 2 * mq, 2 * mq, fill=False, ec=ORANGE, lw=2, ls="--", zorder=2))
w, v = np.linalg.eigh(np.array([[1, rho], [rho, 1]]))
t = np.linspace(0, 2 * np.pi, 300)
ell = v @ (np.sqrt(w * jq)[:, None] * np.vstack([np.cos(t), np.sin(t)]))
ax.plot(ell[0], ell[1], color=BLUE, lw=2, zorder=2)
ax.text(lim - 0.1, -lim + 0.15, "orange box = single-variable rule:\nflag if either value is extreme", color=INK2, fontsize=8.5, ha="right", va="bottom")
ax.text(-lim + 0.1, lim - 0.15, "blue ellipse = joint rule:\nflag if the combination is unusual", color=INK2, fontsize=8.5, ha="left", va="top")
ax.axhline(0, color=GRID, lw=0.8, zorder=1); ax.axvline(0, color=GRID, lw=0.8, zorder=1)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_aspect("equal")
ax.set_xlabel("temperature (standard deviations from normal for the season)")
ax.set_ylabel("dewpoint / humidity (standard deviations from normal)")
ax.set_title(f"Aparri, Cagayan: {len(zt)} days in late April to May, 1991-2010\n"
             "Both rules flag the same 5% of days, but not the same days",
             loc="left", fontsize=10.5, weight="bold")
ax.legend(loc="upper left", fontsize=8, frameon=False, bbox_to_anchor=(0, -0.12), ncol=2)
fig.tight_layout(); fig.savefig(OUT / "fig6_idea_aparri.png", dpi=170, bbox_inches="tight"); plt.close(fig)
print(f"fig6: n={len(zt)} rho={rho:.2f} joint-only={int((j & ~a).sum())} marg-only={int((a & ~j).sum())}")

# ---- fig7: station map ----
cov = pd.read_csv(RES / "ph_gsod_coverage.csv")
qc = pd.read_csv(RES / "ph_quickcheck.csv")
kept = cov[cov.dewp_pct >= 90].copy()
kept["coupling"] = kept.name.str.title().map(dict(zip(qc.station, qc.coupling)))
assert len(kept) == 31 and kept.coupling.notna().all()
drop = cov[cov.dewp_pct < 90]

fig, ax = plt.subplots(figsize=(6.4, 8))
geo = json.loads((gdir / "phl.geo.json").read_text())["features"][0]["geometry"]
polys = geo["coordinates"] if geo["type"] == "MultiPolygon" else [geo["coordinates"]]
for p in polys:
    xy = np.array(p[0]); ax.fill(xy[:, 0], xy[:, 1], fc="#efeee9", ec="#c9c7c1", lw=0.8, zorder=1)
ax.scatter(drop.lon, drop.lat, s=28, facecolors="none", edgecolors=MUTED, lw=1,
           label=f"{len(drop)} stations dropped (< 90% complete)", zorder=2)
sc = ax.scatter(kept.lon, kept.lat, s=70, c=kept.coupling, cmap="Blues", vmin=0.1, vmax=0.9,
                edgecolors=INK2, lw=0.6, label=f"{len(kept)} stations used", zorder=3)
for nm, lab, dx in [("APARRI", "Aparri 0.83", 0.25), ("NINOY AQUINO INTL", "Manila (NAIA) 0.27", -0.25),
                    ("ZAMBOANGA INTL", "Zamboanga", 0.25)]:
    r = kept[kept.name == nm]
    if len(r):
        ax.annotate(lab, (r.lon.iloc[0], r.lat.iloc[0]), xytext=(r.lon.iloc[0] + dx, r.lat.iloc[0]),
                    ha="left" if dx > 0 else "right", va="center", fontsize=9, color=INK)
cb = fig.colorbar(sc, ax=ax, shrink=0.5, pad=0.02)
cb.set_label("temperature-humidity coupling\n(darker = joint rule matters more)", fontsize=8.5)
ax.set_xlim(116.5, 127.5); ax.set_ylim(4.5, 21.2); ax.set_aspect("equal")
ax.set_xlabel("longitude"); ax.set_ylabel("latitude")
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.legend(loc="lower left", fontsize=8.5, frameon=False)
ax.set_title("NOAA stations in the Philippines, 1991-2024", loc="left", fontsize=10.5, weight="bold")
fig.tight_layout(); fig.savefig(OUT / "fig7_station_map.png", dpi=170, bbox_inches="tight"); plt.close(fig)
print("fig7: kept", len(kept), "dropped", len(drop))
