#!/usr/bin/env python3
"""
Reduce the 26 MB LTspice export to something a repository can hold.

The raw file is C:\\Users\\Administrator\\Desktop\\EENG101\\AutoCad\\rectifier_data.txt
(544,887 samples at 20 us, 200 ms of a 50 Hz half-wave rectifier with an LC
filter). It is not committed: it is 26 MB of solver output for a 4 kB circuit.

This script writes:
  data/rectifier_startup.csv   0-200 ms, 600 points - the envelope
  data/rectifier_steady.csv    180-200 ms, 900 points - one full ripple cycle
  data/rectifier_stats.json    the numbers the sheet quotes

Run:  python gen/reduce_data.py [path-to-raw]
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "AutoCad" / "rectifier_data.txt"

df = pd.read_csv(RAW, sep="\t")
t = df.iloc[:, 0].to_numpy()
vin = df.iloc[:, 1].to_numpy()
vout = df.iloc[:, 2].to_numpy()

# ---------------------------------------------------------------- windows
def window(t0, t1, n):
    grid = np.linspace(t0, t1, n)
    return grid, np.interp(grid, t, vin), np.interp(grid, t, vout)


gs, vs_in, vs_out = window(0.0, 0.200, 600)
gz, vz_in, vz_out = window(0.180, 0.200, 900)

for name, g, a, b in (
    ("rectifier_startup", gs, vs_in, vs_out),
    ("rectifier_steady", gz, vz_in, vz_out),
):
    out = pd.DataFrame({"t_ms": g * 1e3, "v_in": a, "v_out": b})
    out.to_csv(ROOT / "data" / f"{name}.csv", index=False, float_format="%.4f")

# ---------------------------------------------------------------- numbers
steady = t >= 0.150
v = vout[steady]
vdc = float(v.mean())
vpp = float(v.max() - v.min())

# how long the output takes to reach 90 % of its final value
target = 0.9 * vdc
reached = np.argmax(vout >= target)
t_settle = float(t[reached] * 1e3)

# the ripple period, measured directly as the spacing of the output maxima.
# (An FFT on a 50 ms window only resolves 20 Hz, which is too coarse to
#  tell 50 Hz from 60 Hz - so measure the period, don't transform it.)
seg = vout[t >= 0.150]
ts = t[t >= 0.150]
peaks = np.where((seg[1:-1] > seg[:-2]) & (seg[1:-1] > seg[2:]))[0] + 1
if len(peaks) > 2:
    period = float(np.median(np.diff(ts[peaks])))
    f_ripple = round(1.0 / period, 1)
else:
    f_ripple = 0.0

stats = {
    "samples": int(len(df)),
    "raw_mb": round(RAW.stat().st_size / 1e6, 1),
    "v_peak_in": round(float(vin.max()), 2),
    "vdc": round(vdc, 2),
    "vpp": round(vpp, 3),
    "vmax": round(float(v.max()), 2),
    "vmin": round(float(v.min()), 2),
    "settle_ms": round(t_settle, 1),
    "f_ripple": round(f_ripple, 1),
    "ratio": round(vdc / float(vin.max()), 3),
}
(ROOT / "data" / "rectifier_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")

print(json.dumps(stats, indent=2))
