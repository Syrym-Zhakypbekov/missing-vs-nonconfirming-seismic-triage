"""Addendum 2: controls of the cluster cap at II.KURK (matched-escalation uniform scaling; placebo clusters)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import a_dependence as A
from common import *

def uniform(ep, dist, tref, f, td=THETA_D):
    NBR = sorted([c[2:] for c in ep.columns if c.startswith("n_")], key=lambda k: dist.get(k, 1e9)); W = dict(zip(NBR, W_RANK))
    snr = ep.snr_db.fillna(0).to_numpy(); ok = ep.snr_db.notna().to_numpy(); num = np.zeros(len(ep)); den = np.zeros(len(ep))
    for k in NBR:
        S = ep[f"n_{k}"].astype(str).to_numpy(); v = np.isin(S, ["YES", "NO"]); num += f * W[k] * (S == "YES"); den += f * W[k] * v
    num += W_SNR * np.clip(snr / 30, 0, 1) * ok; den += W_SNR * ok; dd = den >= DELTA; D = np.where(dd, num / np.where(den > 0, den, 1), np.nan)
    a = np.full(len(ep), "E", dtype=object); a[dd & (D >= THETA_A)] = "A"; a[dd & (D <= td)] = "D"; return a

res = {}
for name in ("extended II.KURK", "2024 II.KURK"):
    ep, av, dist, tref, act, assoc, days, out = get(name); nd = int(av.day.nunique()); res[name] = {}
    cap = A.rule(ep, dist, tref, "CG", 1, [("MAKZ", "MK31")]); target = int((cap == "E").sum())
    grid = np.round(np.arange(0.40, 1.0001, 0.005), 3); f = min(grid, key=lambda x: abs(int((uniform(ep, dist, tref, x) == "E").sum()) - target))
    cand = {"frozen": act["CG"], "real cluster cap": cap, f"uniform f={f} (matched escalations)": uniform(ep, dist, tref, f), "uniform f=0.667": uniform(ep, dist, tref, 2/3),
            "placebo MAKZ+WUS": A.rule(ep, dist, tref, "CG", 1, [("MAKZ", "WUS")]), "placebo MK31+WUS": A.rule(ep, dist, tref, "CG", 1, [("MK31", "WUS")])}
    for k, a in cand.items():
        res[name][k] = {"dismissed_assoc": int(((a == "D") & assoc).sum()), "unassoc_alerts": int(((a == "A") & ~assoc).sum()), "esc": int((a == "E").sum()), "vs_P3": published_boot(days, assoc, a, act["P3"])}
        if k not in ("frozen", "real cluster cap"): res[name][k]["real_cap_minus_this"] = published_boot(days, assoc, cap, a)
        x = res[name][k]; print(name, "|", k, x["dismissed_assoc"], x["unassoc_alerts"], x["esc"], x["vs_P3"]["diff_pp"], x["vs_P3"]["ci95_pp"], x.get("real_cap_minus_this", {}).get("diff_pp"), x.get("real_cap_minus_this", {}).get("ci95_pp"), flush=True)
save("h_controls.json", res)
