"""Coverage audit of NOAA GSOD (AWS Open Data) for Philippine stations, 1991-2024.
Usage: python -I gsod_audit.py <isd-history.csv> <out_dir>
Writes <out_dir>/raw/<year>/<id>.csv and <out_dir>/ph_gsod_coverage.csv
"""
import csv, sys, io, pathlib, urllib.request
from concurrent.futures import ThreadPoolExecutor

hist, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
YEARS = range(1991, 2025)
st = [r for r in csv.DictReader(open(hist)) if r["CTRY"] == "RP"
      and r["BEGIN"][:4] <= "1991" and r["END"][:4] >= "2024"]


def fetch(job):
    sid, y = job
    p = out / "raw" / str(y) / f"{sid}.csv"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        try:
            data = urllib.request.urlopen(f"https://noaa-gsod-pds.s3.amazonaws.com/{y}/{sid}.csv", timeout=60).read()
        except Exception:
            data = b""
        p.write_bytes(data)
    rows = list(csv.DictReader(io.StringIO(p.read_text(errors="ignore")))) if p.stat().st_size else []
    ok = lambda k, miss: sum(1 for r in rows if r.get(k, "").strip() and float(r[k]) < miss)
    return sid, y, len(rows), ok("TEMP", 9999), ok("DEWP", 9999), ok("WDSP", 999)


jobs = [(r["USAF"] + r["WBAN"], y) for r in st for y in YEARS]
with ThreadPoolExecutor(16) as ex:
    res = list(ex.map(fetch, jobs))

total_days = sum(366 if y % 4 == 0 else 365 for y in YEARS)  # 12,419
agg = {}
for sid, y, n, t, d, w in res:
    a = agg.setdefault(sid, [0, 0, 0, 0]); a[0] += n; a[1] += t; a[2] += d; a[3] += w
name = {r["USAF"] + r["WBAN"]: (r["STATION NAME"], r["LAT"], r["LON"]) for r in st}
with open(out / "ph_gsod_coverage.csv", "w", newline="") as f:
    wr = csv.writer(f)
    wr.writerow(["station_id", "name", "lat", "lon", "days_present", "temp_pct", "dewp_pct", "wdsp_pct"])
    for sid, (n, t, d, w) in sorted(agg.items(), key=lambda kv: -kv[1][2]):
        wr.writerow([sid, *name[sid], n, round(100 * t / total_days, 1), round(100 * d / total_days, 1), round(100 * w / total_days, 1)])
assert total_days == 12419
print("stations", len(agg), "files", len(res))
