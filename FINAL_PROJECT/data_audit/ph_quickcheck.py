"""Simplified local re-check of Topic 2 on Philippine GSOD stations.
Marginal (square) rule vs joint (Mahalanobis) rule on seasonal z-scores of
temperature and dewpoint, both calibrated to flag 5% of baseline days (1991-2010),
compared on 2011-2024. Chance level = same pipeline after shuffling dewpoint
across years within each calendar month (removes T-Td dependence, keeps season).
Usage: python -I ph_quickcheck.py <gsod_dir> <out_csv>
"""
import sys, pathlib
import numpy as np, pandas as pd

gdir, out = pathlib.Path(sys.argv[1]), sys.argv[2]
cov = pd.read_csv(gdir / "ph_gsod_coverage.csv", dtype={"station_id": str})
cov = cov[cov.dewp_pct >= 90]
rng = np.random.default_rng(0)
BUDGET, HALF = 0.05, 15


def load(sid):
    fs = sorted((gdir / "raw").glob(f"*/{sid}.csv"))
    df = pd.concat([pd.read_csv(f, usecols=["DATE", "TEMP", "DEWP"]) for f in fs if f.stat().st_size])
    df = df[(df.TEMP < 9999) & (df.DEWP < 9999)].copy()
    df["DATE"] = pd.to_datetime(df.DATE)
    df["doy"] = df.DATE.dt.dayofyear.clip(upper=365)
    df["base"] = df.DATE.dt.year <= 2010
    return df.reset_index(drop=True)


def zscores(df, t, d):
    """Seasonal z-scores and window correlation from baseline days within +/-15 doy."""
    zt, zd, rho = np.empty(len(df)), np.empty(len(df)), np.empty(len(df))
    doy, base = df.doy.values, df.base.values
    for k in range(1, 366):
        dist = np.minimum(abs(doy - k), 365 - abs(doy - k))
        ref = base & (dist <= HALF)
        idx = doy == k
        mt, st, md, sd = t[ref].mean(), t[ref].std(), d[ref].mean(), d[ref].std()
        zt[idx], zd[idx] = (t[idx] - mt) / st, (d[idx] - md) / sd
        rho[idx] = np.corrcoef(t[ref], d[ref])[0, 1]
    return zt, zd, rho


def disagreement(df, t, d):
    zt, zd, rho = zscores(df, t, d)
    marg = np.maximum(abs(zt), abs(zd))
    maha = (zt**2 - 2 * rho * zt * zd + zd**2) / (1 - rho**2)
    b = df.base.values
    a = marg > np.quantile(marg[b], 1 - BUDGET)
    j = maha > np.quantile(maha[b], 1 - BUDGET)
    a, j = a[~b], j[~b]
    return (a ^ j).sum() / max((a | j).sum(), 1), np.mean(abs(rho[b])), a.mean(), j.mean()


def shuffled_dewp(df):
    d = df.DEWP.values.copy()
    for m in range(1, 13):
        for part in (df.base.values, ~df.base.values):
            idx = np.where((df.DATE.dt.month.values == m) & part)[0]
            d[idx] = d[rng.permutation(idx)]
    return d


rows = []
for r in cov.itertuples():
    df = load(r.station_id)
    obs, coupling, fa, fj = disagreement(df, df.TEMP.values, df.DEWP.values)
    null = np.mean([disagreement(df, df.TEMP.values, shuffled_dewp(df))[0] for _ in range(10)])
    rows.append([r.name.title(), r.lat, round(coupling, 3), round(obs, 3), round(null, 3),
                 round(obs - null, 3), round(fa, 3), round(fj, 3), len(df)])
    print(rows[-1], flush=True)

res = pd.DataFrame(rows, columns=["station", "lat", "coupling", "observed", "chance", "excess",
                                  "test_flag_rate_marginal", "test_flag_rate_joint", "days"])
res.sort_values("coupling", ascending=False).to_csv(out, index=False)
assert res.days.min() > 10000
print("rank corr coupling vs excess:", round(res.coupling.corr(res.excess, method="spearman"), 2))
print("positive excess:", (res.excess > 0).sum(), "of", len(res))
