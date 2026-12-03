"""Plan section A (R3.2): cluster-capped neighbour weights at II.KURK; unchanged at IU.MAKZ by construction. Post hoc."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

CLUSTER = {"KURK": [("MAKZ", "MK31")], "MAKZ": []}   # neighbour pairs < 50 km (MAKZ-MK31 24 km; KURK-WUS and MK31-KURK > 400 km)
RHO = [0, 0.25, 0.5, 0.75, 1]


def rule(ep, dist, tref, qkind, rho, cluster):
    NBR = sorted([c[2:] for c in ep.columns if c.startswith("n_")], key=lambda k: dist.get(k, 1e9)); W = dict(zip(NBR, W_RANK))
    snr = ep.snr_db.fillna(0).to_numpy(); ok = ep.snr_db.notna().to_numpy()
    S = {k: ep[f"n_{k}"].astype(str).to_numpy() for k in NBR}
    b = pd.cut(pd.Series(np.where(ok, snr, np.nan)), BINS, labels=LAB).astype(str).to_numpy()
    val = {k: np.isin(S[k], ["YES", "NO"]) for k in NBR}
    w = {k: np.full(len(ep), W[k]) for k in NBR}
    for grp in cluster:
        tot = sum(W[k] * val[k] for k in grp); mx = np.max([W[k] * val[k] for k in grp], axis=0)
        s = np.where(tot > 0, (mx + (1 - rho) * (tot - mx)) / np.where(tot > 0, tot, 1), 1.0)
        for k in grp: w[k] = w[k] * s
    num = np.zeros(len(ep)); den = np.zeros(len(ep))
    for k in NBR:
        qn = 1.0 if qkind == "CG" else 0.5 if qkind == "CG c=0.5" else np.array([TAB[tref][k].get(x, {"p": 0.5})["p"] if x in LAB else 0.5 for x in b])
        q = np.where(S[k] == "NO", qn, (S[k] == "YES").astype(float))
        num += w[k] * (S[k] == "YES") * q; den += w[k] * q
    num += W_SNR * np.clip(snr / 30, 0, 1) * ok; den += W_SNR * ok
    dd = den >= DELTA; D = np.where(dd, num / np.where(den > 0, den, 1), np.nan)
    a = np.full(len(ep), "E", dtype=object); a[dd & (D >= THETA_A)] = "A"; a[dd & (D <= THETA_D)] = "D"; return a


res = {"plan": "PLAN_REVISION_R1_2026-12-03.md section A (post hoc)"}
for name in ("extended II.KURK", "2024 II.KURK", "extended IU.MAKZ", "2024 IU.MAKZ"):
    ep, av, dist, tref, act, assoc, days, out = get(name); nd = int(av.day.nunique()); ref = name.split(".")[-1]; r = {"assoc": int(assoc.sum()), "n": len(ep)}
    for qk in ("CG", "CG c=0.5", "CG-D"):
        for rho in (RHO if ref == "KURK" else [1]):
            a = rule(ep, dist, tref, qk, rho, CLUSTER[ref])
            if rho == 0 or ref == "MAKZ": assert (a == act[qk]).all(), (name, qk)
            r[f"{qk} rho={rho}"] = {"dismissed_assoc": int(((a == "D") & assoc).sum()), "unassoc_alerts": int(((a == "A") & ~assoc).sum()),
                                    "esc_per_day": round(float((a == "E").sum()) / nd, 2),
                                    "vs_P3": published_boot(days, assoc, a, act["P3"]), "vs_P3_2t": published_boot(days, assoc, a, act["P3-2t"])}
    for p in ("P3", "P3-2t"):
        a = act[p]; r[p] = {"dismissed_assoc": int(((a == "D") & assoc).sum()), "unassoc_alerts": int(((a == "A") & ~assoc).sum()), "esc_per_day": round(float((a == "E").sum()) / nd, 2)}
    res[name] = r
    for k, v in r.items():
        if isinstance(v, dict): print(name, k, v["dismissed_assoc"], v["unassoc_alerts"], v["esc_per_day"], v.get("vs_P3", {}).get("diff_pp"), v.get("vs_P3", {}).get("ci95_pp"))
save("a_dependence.json", res)
