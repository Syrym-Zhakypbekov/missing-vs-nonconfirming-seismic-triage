"""Shared loader of the round 1 revision analyses (PLAN_REVISION_R1_2026-12-03.md).
Functions are taken from analysis/paper1_harmonised.py as text (that module runs its whole analysis on import)."""
import os, json, glob, re
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); R = os.path.join(ROOT, "results")
OUT = os.path.join(R, "revision_r1"); os.makedirs(OUT, exist_ok=True)
_src = open(os.path.join(ROOT, "analysis", "paper1_harmonised.py"), encoding="utf-8").read().split("# ---------- development")[0]
_src = _src.replace("ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ", "")
exec(compile(_src, "paper1_harmonised(head)", "exec"))
E_ = os.path.join(R, "extended")
_rerun = {os.path.basename(d).replace("outA_", "out_"): d for d in glob.glob(os.path.join(E_, "vm_2025_rerun", "outA_*"))}
SETS = {
    "extended IU.MAKZ": ([_rerun.get(os.path.basename(d), d) for d in sorted(glob.glob(os.path.join(E_, "vm_2025", "out_*")))] + [os.path.join(E_, "kaggle_2026h1")], "MAKZ"),
    "extended II.KURK": (sorted(glob.glob(os.path.join(R, "kurk_ext", "outK_*"))), "KURK"),
    "2024 IU.MAKZ": (sorted(glob.glob(os.path.join(R, "y2024", "out24_MAKZ_*"))), "MAKZ"),
    "2024 II.KURK": (sorted(glob.glob(os.path.join(R, "y2024", "out24_KURK_*"))), "KURK"),
    "KZ network": (sorted(glob.glob(os.path.join(R, "kz", "outKZ_20*"))), "MAKZ"),
    "AK network": (sorted(glob.glob(os.path.join(R, "ak", "outAK_20*"))), "MAKZ")}
EXPECT = {"extended IU.MAKZ": {"P3": 38, "CG": 98, "CG-D": 38}, "extended II.KURK": {"P3": 49, "CG": 228}, "2024 IU.MAKZ": {"P3": 11, "CG": 34, "CG-D": 17},
          "2024 II.KURK": {"P3": 13, "CG": 101, "CG-D": 30}, "KZ network": {"P3": 17, "CG": 102, "CG-D": 36}, "AK network": {"P3": 3, "CG": 33, "CG-D": 5}}


def get(name):
    dirs, tref = SETS[name]
    ep, av, dist = load(dirs)
    act, assoc, days, outage, *_ = actions(ep, av, dist, tref, (8.0, 10.0))
    for p, n in EXPECT[name].items():
        g = int(((act[p] == "D") & assoc).sum()); assert g == n, (name, p, g, n)
    return ep, av, dist, tref, act, assoc, days, outage


def save(f, obj):
    json.dump(obj, open(os.path.join(OUT, f), "w", encoding="utf-8"), indent=1, default=str); print("written", f)
