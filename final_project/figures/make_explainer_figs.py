"""Concept figures for Concept_Explainer.md (both topics).
Topic 1 figures use real NOAA GSOD data (Aparri 98232099999, NAIA 98429099999) and data_audit/results.
Topic 2 figures are labelled illustrations (synthetic data), not measured spectra.
Usage: python -I make_explainer_figs.py <gsod_dir with raw/<year>/<id>.csv>
Writes PNGs to figures/explainer/.
"""
import sys, pathlib
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Rectangle
from scipy.stats import norm, chi2
from sklearn.mixture import GaussianMixture
from sklearn.ensemble import IsolationForest
from sklearn.neural_network import MLPRegressor

GDIR = pathlib.Path(sys.argv[1])
HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "explainer"
OUT.mkdir(exist_ok=True)
RES = HERE.parent / "data_audit" / "results"

BLUE, ORANGE, VIOLET = "#2a78d6", "#eb6834", "#8a3ffc"
INK, INK2, MUTED, SURF, GRID, PALE = "#0b0b0b", "#52514e", "#898781", "#fcfcfb", "#e8e7e3", "#c9c7c1"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
                     "axes.edgecolor": MUTED, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "figure.facecolor": SURF, "axes.facecolor": SURF, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titlesize": 11, "axes.titleweight": "bold",
                     "axes.titlelocation": "left"})
rng = np.random.default_rng(7)
F2C = lambda f: (f - 32) * 5 / 9


def save(fig, name):
    fig.savefig(OUT / name, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)


def load(sid):
    fs = sorted((GDIR / "raw").glob(f"*/{sid}.csv"))
    df = pd.concat([pd.read_csv(f, usecols=["DATE", "TEMP", "DEWP"]) for f in fs if f.stat().st_size])
    df = df[(df.TEMP < 9999) & (df.DEWP < 9999)].copy()
    df["DATE"] = pd.to_datetime(df.DATE)
    df["doy"] = df.DATE.dt.dayofyear.clip(upper=365)
    df["T"], df["Td"] = F2C(df.TEMP), F2C(df.DEWP)  # GSOD stores Fahrenheit
    return df[df.DATE.dt.year <= 2010].reset_index(drop=True)


def window(df, k, half=15):
    dist = np.minimum(abs(df.doy - k), 365 - abs(df.doy - k))
    return df[dist <= half]


def zpair(w):
    return ((w["T"] - w["T"].mean()) / w["T"].std()).values, ((w.Td - w.Td.mean()) / w.Td.std()).values


aparri, naia = load("98232099999"), load("98429099999")

# ---------- T1-A: seasonal normal and z-scores (Aparri) ----------
fig, axes = plt.subplots(2, 1, figsize=(9, 6.2), sharex=True)
days = np.arange(1, 366)
for ax, col, lab in ((axes[0], "T", "Temperature (°C)"), (axes[1], "Td", "Dewpoint (°C)")):
    stats = np.array([[window(aparri, k)[col].mean(), window(aparri, k)[col].std()] for k in days])
    ax.scatter(aparri.doy, aparri[col], s=3, color=PALE, alpha=0.5, lw=0, label="one day, 1991–2010")
    ax.fill_between(days, stats[:, 0] - 2 * stats[:, 1], stats[:, 0] + 2 * stats[:, 1], color=BLUE, alpha=0.10,
                    lw=0, label="normal range (±2 SD) for that time of year")
    ax.plot(days, stats[:, 0], color=BLUE, lw=2, label="seasonal mean (±15-day window)")
    ax.set_ylabel(lab)
    ax.grid(axis="y", color=GRID, lw=0.8)
# one example day: hottest mid-May day, shown as a z-score
w = window(aparri, 135)
ex = w.loc[w["T"].idxmax()]
m, sd = w["T"].mean(), w["T"].std()
axes[0].scatter([ex.doy], [ex["T"]], s=60, color=ORANGE, zorder=5, edgecolor=SURF, lw=1.5)
axes[0].annotate(f"{ex.DATE:%d %b %Y}: {ex['T']:.1f} °C\nmid-May mean {m:.1f} °C, SD {sd:.1f}\n"
                 f"z = ({ex['T']:.1f} − {m:.1f}) / {sd:.1f} = {(ex['T'] - m) / sd:+.1f}",
                 (ex.doy, ex["T"]), (ex.doy + 45, 32.3), fontsize=9, color=INK,
                 arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
axes[0].set_ylim(top=35.5)
axes[0].set_title("Aparri, 1991–2010: what counts as normal changes with the season")
axes[0].legend(loc="lower center", fontsize=8, frameon=False, ncol=3)
axes[1].set_xlabel("Day of year")
axes[1].set_xticks([1, 91, 182, 274, 365], ["1 Jan", "1 Apr", "1 Jul", "1 Oct", "31 Dec"])
save(fig, "t1_a_seasonal_zscore.png")

# ---------- T1-B: coupling differs by station ----------
qc = pd.read_csv(RES / "ph_quickcheck.csv").set_index("station")
fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.8), sharex=True, sharey=True)
for ax, df, name, key in ((axes[0], naia, "Manila (NAIA)", "Ninoy Aquino Intl"), (axes[1], aparri, "Aparri", "Aparri")):
    zt, zd = zpair(window(df, 135))
    r = np.corrcoef(zt, zd)[0, 1]
    ax.scatter(zt, zd, s=10, color=BLUE, alpha=0.45, lw=0)
    ax.axhline(0, color=GRID, lw=0.8); ax.axvline(0, color=GRID, lw=0.8)
    cpl = qc.loc[key, "coupling"] if key in qc.index else np.nan
    ax.set_title(f"{name}\nmid-May correlation {r:+.2f}\nyear-round coupling {cpl:.2f}", fontsize=10)
    ax.set_xlabel("temperature z-score")
    ax.set_xlim(-4, 4); ax.set_ylim(-4, 4); ax.set_aspect("equal")
axes[0].set_ylabel("dewpoint z-score")
fig.suptitle("Coupling: how strongly temperature and humidity move together\n"
             "(each dot = one mid-May day, 1991–2010)", x=0.02, y=1.06, ha="left", fontsize=11)
save(fig, "t1_b_coupling.png")

# ---------- T1-C: Euclidean vs Mahalanobis distance ----------
rho = 0.8
C = np.array([[1, rho], [rho, 1]])
P = rng.multivariate_normal([0, 0], C, 1500)
md = lambda x, y: np.sqrt((x**2 - 2 * rho * x * y + y**2) / (1 - rho**2))
gx, gy = np.meshgrid(np.linspace(-4, 4, 300), np.linspace(-4, 4, 300))
fig, ax = plt.subplots(figsize=(6.4, 6.0))
ax.scatter(P[:, 0], P[:, 1], s=6, color=PALE, lw=0)
cs = ax.contour(gx, gy, md(gx, gy), levels=[1, 2, 3], colors=BLUE, linewidths=1.4)
ax.clabel(cs, fmt=lambda v: f"Mahalanobis {v:.0f}", fontsize=8)
ax.add_patch(plt.Circle((0, 0), 2.5, fill=False, ls="--", color=ORANGE, lw=1.4))
A, B = np.array([1.77, 1.77]), np.array([1.77, -1.77])
for pt, lab, off in ((A, "A", (0.2, 0.25)), (B, "B", (0.2, -0.45))):
    ax.scatter(*pt, s=70, color=INK, zorder=5, edgecolor=SURF, lw=1.5)
    ax.text(pt[0] + off[0], pt[1] + off[1], f"{lab}: straight-line distance 2.5\n    Mahalanobis {md(*pt):.1f}",
            fontsize=9, color=INK)
ax.text(-3.9, 3.6, "orange dashed circle = same straight-line distance\nblue ellipses = same Mahalanobis distance",
        fontsize=8.5, color=INK2, va="top")
ax.set_xlim(-4, 4); ax.set_ylim(-4, 4); ax.set_aspect("equal")
ax.set_xlabel("temperature z-score"); ax.set_ylabel("dewpoint z-score")
ax.set_title("Same distance from the centre, very different rarity")
save(fig, "t1_c_mahalanobis.png")


# ---------- T1-D: disagreement vs coupling, and why we subtract chance ----------
def sim_disagree(r, n=200_000):
    x = rng.multivariate_normal([0, 0], [[1, r], [r, 1]], n)
    marg = np.abs(x).max(1)
    maha = (x[:, 0]**2 - 2 * r * x[:, 0] * x[:, 1] + x[:, 1]**2) / (1 - r**2)
    a, j = marg > np.quantile(marg, 0.95), maha > np.quantile(maha, 0.95)
    return (a ^ j).sum() / (a | j).sum()


rs = np.linspace(0, 0.9, 19)
curve = np.array([sim_disagree(r) for r in rs])
st = pd.read_csv(RES / "ph_quickcheck.csv")
fig, ax = plt.subplots(figsize=(8.6, 5.0))
ax.plot(rs, curve, color=INK2, lw=2, label="theory: perfectly Gaussian weather")
ax.axhline(curve[0], color=MUTED, lw=1, ls=":")
ax.text(0.005, curve[0] + 0.012, "disagreement at zero coupling = pure chance", fontsize=8.5, color=INK2)
ax.vlines(st.coupling, st.chance, st.observed, color=BLUE, alpha=0.35, lw=1.2)
ax.scatter(st.coupling, st.chance, s=28, facecolor=SURF, edgecolor=MUTED, lw=1.2, zorder=3,
           label="station, after shuffling (chance level)")
ax.scatter(st.coupling, st.observed, s=34, color=BLUE, edgecolor=SURF, lw=1, zorder=4,
           label="station, real data (observed)")
for name in ("Aparri", "Ninoy Aquino Intl", "Iba/Luzon Island"):
    r = st[st.station == name].iloc[0]
    ax.annotate("Manila (NAIA)" if name.startswith("Ninoy") else name.split("/")[0], (r.coupling, r.observed),
                (r.coupling - 0.13, r.observed - 0.09) if name.startswith("Ninoy") else
                (r.coupling + 0.015, r.observed + 0.03), fontsize=8.5, color=INK,
                arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
ax.set_xlabel("temperature–dewpoint coupling (average |correlation| within season)")
ax.set_ylabel("share of flagged days the two rules disagree on")
ax.set_title("Box and ellipse disagree even by chance; we only count the gap above it (vertical lines)")
ax.legend(frameon=False, fontsize=8.5, loc="upper left", bbox_to_anchor=(0, 0.93))
ax.grid(axis="y", color=GRID, lw=0.8)
ax.set_xlim(0, 0.9)
save(fig, "t1_d_chance_excess.png")

# ---------- T1-E: how each model defines "normal" ----------
X = np.vstack([rng.multivariate_normal([-1.0, -0.9], [[0.35, 0.22], [0.22, 0.30]], 450),
               rng.multivariate_normal([1.1, 1.0], [[0.30, 0.15], [0.15, 0.35]], 450)])
X = (X - X.mean(0)) / X.std(0)
grid = np.c_[gx.ravel(), gy.ravel()]


def thresh_contour(ax, score_grid, score_pts, color=BLUE):
    q = np.quantile(score_pts, 0.95)
    ax.contour(gx, gy, score_grid.reshape(gx.shape), levels=[q], colors=color, linewidths=1.6)
    return score_pts > q


def maha_score(Z, mu, S):
    d = Z - mu
    return np.einsum("ij,jk,ik->i", d, np.linalg.inv(S), d)


panels = []
m = np.abs(X).max(1); qm = np.quantile(m, 0.95)
panels.append(("1. Single-variable rule", "flag if either value alone is extreme", ORANGE,
               lambda ax: (ax.add_patch(Rectangle((-qm, -qm), 2 * qm, 2 * qm, fill=False, ec=ORANGE, lw=1.6)), m > qm)[1]))
mu, S = X.mean(0), np.cov(X.T)
panels.append(("2. Gaussian (Mahalanobis)", "one tilted ellipse", BLUE,
               lambda ax: thresh_contour(ax, maha_score(grid, mu, S), maha_score(X, mu, S))))
gm = GaussianMixture(2, random_state=0).fit(X)
panels.append(("3. Gaussian mixture", "several kinds of normal day", BLUE,
               lambda ax: thresh_contour(ax, -gm.score_samples(grid), -gm.score_samples(X))))
iso = IsolationForest(n_estimators=300, random_state=0).fit(X)
panels.append(("4. Isolation Forest", "no shape assumed", BLUE,
               lambda ax: thresh_contour(ax, -iso.score_samples(grid), -iso.score_samples(X))))
ae = MLPRegressor(hidden_layer_sizes=(16, 1, 16), activation="tanh", max_iter=4000, random_state=0).fit(X, X)
err = lambda Z: ((ae.predict(Z) - Z)**2).sum(1)
panels.append(("5. Autoencoder", "bad rebuild = rare", BLUE,
               lambda ax: thresh_contour(ax, err(grid), err(X))))
fig, axes = plt.subplots(2, 3, figsize=(11, 7.4))
for ax, (title, sub, col, draw) in zip(axes.ravel(), panels):
    flagged = draw(ax)
    ax.scatter(*X[~flagged].T, s=5, color=PALE, lw=0)
    ax.scatter(*X[flagged].T, s=12, color=col, lw=0)
    ax.set_title(f"{title}\n{sub}", fontsize=9.5)
# 6: shuffle baseline: break the pairing, keep each variable
ax = axes[1, 2]
Xs = np.c_[X[:, 0], rng.permutation(X[:, 1])]
ax.scatter(*Xs.T, s=5, color=PALE, lw=0)
ax.set_title("6. Shuffle baseline\ncoupling removed = chance", fontsize=9.5)
for a in axes.ravel():
    a.set_xlim(-3.5, 3.5); a.set_ylim(-3.5, 3.5); a.set_aspect("equal"); a.set_xticks([]); a.set_yticks([])
fig.suptitle("Same days, same 5% alert budget, different ideas of “normal” (illustration on synthetic two-season data)",
             x=0.02, ha="left", fontsize=11)
save(fig, "t1_e_models.png")

# ---------- T2-A: leaf spectrum anatomy (illustration) ----------
lam = np.arange(400, 2401)
g = lambda c, w: np.exp(-0.5 * ((lam - c) / w)**2)
sig = lambda c, w: 1 / (1 + np.exp(-(lam - c) / w))


def leaf(water, chl, nir, edge):
    vis = 0.05 + 0.07 * g(550, 30) * chl + 0.05 * (1 - chl)
    base = vis + (nir - vis) * sig(edge, 14)
    swir_drop = 1 - 0.35 * sig(1350, 60)
    absorb = 0.08 * g(970, 30) + 0.1 * g(1200, 40) + 1.0 * g(1450, 55) + 1.9 * g(1940, 65) + 0.5 * g(2450, 120)
    return base * swir_drop * np.exp(-water * absorb)


healthy, stressed = leaf(1.0, 1.0, 0.50, 715), leaf(0.55, 0.7, 0.45, 707)
fig, ax = plt.subplots(figsize=(10, 4.8))
for (a, b, lab) in ((400, 700, "visible\npigments (chlorophyll)"), (700, 1300, "near-infrared\nleaf structure"),
                    (1300, 2400, "shortwave infrared\nwater")):
    ax.axvspan(a, b, color=[GRID, SURF, GRID][[400, 700, 1300].index(a)], lw=0, zorder=0)
    ax.text((a + b) / 2, 0.62, lab, ha="center", fontsize=9, color=INK2)
ax.plot(lam, healthy, color=MUTED, lw=2, label="healthy (watered)")
ax.plot(lam, stressed, color=VIOLET, lw=2, label="drought-stressed")
for b, name in ((670, "NDVI"), (800, "NDVI"), (860, "NDWI"), (1240, "NDWI")):
    ax.axvline(b, color=ORANGE, lw=1.2, ls="-" if name == "NDVI" else "--")
ax.text(735, 0.03, "NDVI\n670 / 800 nm", fontsize=8, color=INK2, ha="center")
ax.text(1050, 0.03, "NDWI\n860 / 1240 nm", fontsize=8, color=INK2, ha="center")
ax.annotate("water absorption:\nstressed leaf reflects more", (1940, stressed[1940 - 400]), (1980, 0.36),
            fontsize=8.5, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
ax.set_xlim(400, 2400); ax.set_ylim(0, 0.68)
ax.set_xlabel("wavelength (nm)"); ax.set_ylabel("reflectance")
ax.set_title("A leaf spectrum: about 2,000 colours. Indices use 2 (orange); our model uses all of them")
ax.legend(frameon=False, loc="upper right", bbox_to_anchor=(1, 0.88), fontsize=9)
ax.text(2395, -0.12, "Illustration of typical leaf spectra shapes, not measured data", ha="right", fontsize=8,
        color=MUTED, transform=ax.transData)
save(fig, "t2_a_spectrum.png")

# ---------- T2-B: one-class idea in PCA space (illustration) ----------
H = rng.multivariate_normal([0, 0], [[1.0, 0.3], [0.3, 0.6]], 80)
mu, S = H.mean(0), np.cov(H.T)
q90 = np.quantile(maha_score(H, mu, S), 0.90)
fig, ax = plt.subplots(figsize=(7.4, 5.6))
ax.contour(gx, gy, maha_score(grid, mu, S).reshape(gx.shape), levels=[q90], colors=BLUE, linewidths=1.8)
ax.scatter(*H.T, s=22, color=MUTED, lw=0, label="healthy control plants (training data)")
for k, (shift, a) in enumerate(((np.array([0.4, -0.3]), 0.35), (np.array([1.3, -1.0]), 0.6), (np.array([2.6, -2.0]), 1.0))):
    pts = rng.multivariate_normal(shift, [[0.25, 0.05], [0.05, 0.2]], 12)
    ax.scatter(*pts.T, s=30, color=VIOLET, alpha=a, lw=0, label=f"stressed plants, {['week 1', 'week 2', 'week 3+'][k]}")
    ax.text(*(pts.mean(0) + [0.35, -0.55]), ["week 1", "week 2", "week 3+"][k], fontsize=9, color=INK)
ax.text(-2.9, 2.2, "blue line = alarm threshold\n10% of healthy plants fall outside it", fontsize=9, color=INK2)
ax.set_xlim(-3.2, 4.2); ax.set_ylim(-3.6, 2.8); ax.set_aspect("equal")
ax.set_xlabel("PCA pattern 1"); ax.set_ylabel("PCA pattern 2")
ax.set_title("Learn “healthy” from controls only, then score how far each plant drifts")
ax.legend(frameon=False, fontsize=8, loc="lower left")
ax.text(4.15, -3.55, "Illustration, synthetic data", ha="right", fontsize=8, color=MUTED)
save(fig, "t2_b_oneclass.png")

# ---------- T2-C: the two parts of the score (illustration) ----------
x = rng.normal(0, 1.4, 120)
Hc = np.c_[x, 0.5 * x + rng.normal(0, 0.12, 120)]
u = np.array([1, 0.5]) / np.linalg.norm([1, 0.5])
fig, ax = plt.subplots(figsize=(7.6, 5.2))
ax.plot([-5 * u[0], 5.6 * u[0]], [-5 * u[1], 5.6 * u[1]], color=BLUE, lw=1.5)
ax.text(-4.3, -2.5, "healthy pattern\n(what PCA keeps)", fontsize=9, color=BLUE)
ax.scatter(*Hc.T, s=12, color=PALE, lw=0)
A, B = np.array([4.8, 2.4]), np.array([0.2, 1.6])
proj = (B @ u) * u
ax.plot([B[0], proj[0]], [B[1], proj[1]], color=ORANGE, ls="--", lw=1.5)
for pt, lab in ((A, "A: far along the healthy pattern\n→ high Mahalanobis distance\n→ low reconstruction error"),
                (B, "B: close to the centre, but off the pattern\n→ low Mahalanobis distance\n→ high reconstruction error (dashed)")):
    ax.scatter(*pt, s=70, color=INK, zorder=5, edgecolor=SURF, lw=1.5)
ax.text(A[0] - 0.2, A[1] + 0.35, "A: far along the healthy pattern\n→ high Mahalanobis distance, low reconstruction error",
        fontsize=8.5, ha="right")
ax.text(B[0] - 0.3, B[1] + 0.35, "B: near the centre but off the pattern\n→ low Mahalanobis distance, high reconstruction error",
        fontsize=8.5, ha="center")
ax.set_xlim(-5, 6); ax.set_ylim(-3.2, 4.2); ax.set_aspect("equal")
ax.set_xticks([]); ax.set_yticks([])
ax.set_title("The score adds two kinds of “unusual”: both A and B get flagged")
ax.text(6, -3.1, "Illustration, synthetic data", ha="right", fontsize=8, color=MUTED)
save(fig, "t2_c_two_parts.png")

# ---------- T2-D: what AUC means (illustration matched to the reported AUCs) ----------
def roc(auc, n=4000):
    d = np.sqrt(2) * norm.ppf(auc)
    h, s = rng.normal(0, 1, n), rng.normal(d, 1, n)
    th = np.linspace(-4, d + 4, 400)
    return h, s, np.array([(h > t).mean() for t in th]), np.array([(s > t).mean() for t in th])


h, s, fpr, tpr = roc(0.87)
_, _, fpr_n, tpr_n = roc(0.76)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.4, 4.4))
bins = np.linspace(-4, 6, 50)
a1.hist(h, bins, color=MUTED, alpha=0.6, label="healthy plants")
a1.hist(s, bins, color=VIOLET, alpha=0.6, label="stressed plants")
a1.axvline(np.quantile(h, 0.9), color=INK2, lw=1.2, ls="--")
a1.text(np.quantile(h, 0.9) + 0.1, a1.get_ylim()[1] * 0.92, "alarm: 10% of\nhealthy flagged", fontsize=8.5)
a1.set_xlabel("stress score"); a1.set_ylabel("plants"); a1.set_yticks([])
a1.set_title("Scores of the two groups overlap a little")
a1.legend(frameon=False, fontsize=8.5, loc="upper left")
a2.plot([0, 1], [0, 1], color=MUTED, ls=":", lw=1.2)
a2.text(0.55, 0.45, "coin flip, AUC 0.5", fontsize=8.5, color=INK2, rotation=38)
a2.plot(fpr, tpr, color=BLUE, lw=2)
a2.plot(fpr_n, tpr_n, color=ORANGE, lw=2)
a2.text(0.18, 0.93, "our score, AUC 0.87", fontsize=9, color=INK)
a2.text(0.36, 0.64, "NDVI, AUC 0.76", fontsize=9, color=INK)
a2.axvline(0.1, color=INK2, lw=1, ls="--")
a2.set_xlabel("share of healthy plants flagged (false alarms)")
a2.set_ylabel("share of stressed plants caught")
a2.set_title("AUC = chance a stressed plant scores above a healthy one")
a2.set_aspect("equal"); a2.set_xlim(0, 1); a2.set_ylim(0, 1.02)
fig.text(0.99, -0.02, "Illustration matched to the greenhouse AUCs (0.87 score, 0.76 NDVI); not the real score data",
         ha="right", fontsize=8, color=MUTED)
save(fig, "t2_d_auc.png")
