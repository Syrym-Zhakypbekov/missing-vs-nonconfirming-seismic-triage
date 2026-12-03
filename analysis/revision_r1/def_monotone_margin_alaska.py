"""Plan sections D (R3.6 monotonicity), E (R3.7 margins), F (R3.9 Alaska). Post hoc."""
import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

GRID = np.round(np.arange(0, 60.001, 0.01), 2); RANK = {"D": 0, "E": 1, "A": 2}


def nb_order(ep, dist): return sorted([c[2:] for c in ep.columns if c.startswith("n_")], key=lambda k: dist.get(k, 1e9))


def ranks(pattern, NBR, tref):
    W = dict(zip(NBR, W_RANK)); b = pd.cut(pd.Series(GRID), BINS, labels=LAB).astype(str).to_numpy()
    num = W_SNR * np.clip(GRID / 30, 0, 1); den = np.full(len(GRID), W_SNR)
    for k, s in zip(NBR, pattern):
        if s == "YES": num = num + W[k]; den = den + W[k]
        elif s == "NO": den = den + W[k] * np.array([TAB[tref][k].get(x, {"p": 0.5})["p"] for x in b])
    dd = den >= DELTA; D = np.where(dd, num / den, np.nan); r = np.ones(len(GRID), int); r[dd & (D >= THETA_A)] = 2; r[dd & (D <= THETA_D)] = 0; return r


res = {"plan": "sections D, E, F (post hoc)", "D": {}, "E": {}, "F": {}}
PRE = {("extended IU.MAKZ", "CG", "P3"): "E3", ("extended II.KURK", "CG", "P3"): "K3", ("2024 IU.MAKZ", "CG-D", "P3"): "D1", ("2024 II.KURK", "CG-D", "P3"): "D1",
       ("KZ network", "CG", "P3"): "N3", ("KZ network", "CG-D", "P3"): "N5", ("AK network", "CG", "P3"): "R3", ("AK network", "CG-D", "P3"): "R5", ("AK network", "CG c=0.5", "P3"): "R6"}


def ratio_boot(days, assoc, a, b):
    ud, inv = np.unique(days, return_inverse=True); c = lambda w: np.bincount(inv, w.astype(float), len(ud)); x = c((a == "D") & assoc); y = c((b == "D") & assoc)
    rng = np.random.default_rng(SEED); v = []
    for _ in range(NB):
        ix = rng.integers(0, len(ud), len(ud)); v.append((x[ix].sum() + .5) / (y[ix].sum() + .5))
    return {"counts": [int(x.sum()), int(y.sum())], "ratio": round(float((x.sum() + .5) / (y.sum() + .5)), 2), "ci95": [round(float(np.percentile(v, q)), 2) for q in (2.5, 97.5)]}


for name in SETS:
    ep, av, dist, tref, act, assoc, days, out = get(name); NBR = nb_order(ep, dist); nd = int(av.day.nunique())
    snr = ep.snr_db.to_numpy(float); ok = np.isfinite(snr); pats = list(zip(*[ep[f"n_{k}"].astype(str) for k in NBR]))
    inrev = np.zeros(len(ep), bool); mono = act["CG-D"].copy(); cache = {}; differs = 0
    for i, p in enumerate(pats):
        if not ok[i]: continue
        if p not in cache:
            r = ranks(p, NBR, tref); cache[p] = (r, np.maximum.accumulate(r))
        r, cm = cache[p]; j = int(np.clip(np.floor(round(snr[i], 6) / 0.01), 0, len(GRID) - 1))
        base = RANK[act["CG-D"][i]]; low = cm[j - 1] if j > 0 else base
        if low > base: inrev[i] = True; mono[i] = "DEA"[low]
    npat = sum(bool((np.diff(r) < 0).any()) for r, _ in cache.values())
    D = {"patterns_seen": len(cache), "patterns_with_reversal": int(npat), "episodes": len(ep), "in_reversal": int(inrev.sum()), "share_pct": round(100 * float(inrev.mean()), 2),
         "assoc_in_reversal": int((inrev & assoc).sum()), "changes": {f"{x}->{y}": int(((act['CG-D'] == x) & (mono == y)).sum()) for x in "DEA" for y in "DEA" if x != y}}
    for nm, a in (("CG-D", act["CG-D"]), ("CG-Dm", mono)):
        D[nm] = {"dismissed_assoc": int(((a == "D") & assoc).sum()), "unassoc_alerts": int(((a == "A") & ~assoc).sum()), "esc_per_day": round(float((a == "E").sum()) / nd, 2),
                 "vs_P3": published_boot(days, assoc, a, act["P3"]), "vs_P3_2t": published_boot(days, assoc, a, act["P3-2t"])}
    res["D"][name] = D; print("D", name, {k: D[k] for k in ("patterns_seen", "patterns_with_reversal", "in_reversal", "share_pct", "assoc_in_reversal", "changes")}, [D[x]["dismissed_assoc"] for x in ("CG-D", "CG-Dm")], flush=True)
    res["E"][name] = {}
    for x in ("CG", "CG c=0.5", "CG-D"):
        for y in ("P3", "P3-2t"):
            b = published_boot(days, assoc, act[x], act[y]); u = b["ci95_pp"][1]; ra = ratio_boot(days, assoc, act[x], act[y])
            res["E"][name][f"{x} - {y}"] = {"pre_specified": PRE.get((name, x, y), ""), "assoc": int(assoc.sum()), **b, "met": {str(m): bool(u < m) for m in (3, 2, 1)}, **{"ratio_" + k: v for k, v in ra.items()}, "ratio_met_2": bool(ra["ci95"][1] < 2)}
            e = res["E"][name][f"{x} - {y}"]; print("E", name, x, y, e["pre_specified"], b["diff_pp"], b["ci95_pp"], e["met"], ra["counts"], ra["ratio"], ra["ci95"], flush=True)

g = pd.read_csv(os.path.join(R, "ground_truth", "episodes_labelled.csv.gz")); g["day"] = g.t_on_utc.str[:10]
gav = pd.concat([pd.read_csv(os.path.join(d, "availability.csv")) for d in SETS["AK network"][0]]).drop_duplicates("day"); gd = {"MK31": 29.4, "KURK": 537.6, "WUS": 642.7}
ga, gas, *_ = actions(g, gav, gd, "MAKZ", (8.0, 10.0)); conf = (g["gt"] == "CONFIRMED").to_numpy()
assert int(((ga["CG"] == "D") & conf).sum()) == 169 and int(((ga["P3"] == "D") & conf).sum()) == 21
print("columns", list(g.columns)); pat = g.n_MK31.astype(str).str[0] + g.n_KURK.astype(str).str[0] + g.n_WUS.astype(str).str[0]
magc = next((c for c in g.columns if "mag" in c.lower()), None)
for nm, m in (("all CONFIRMED", conf), ("CG dismissed", conf & (ga["CG"] == "D")), ("P3 dismissed", conf & (ga["P3"] == "D"))):
    F = {"n": int(m.sum()), "proxy_associated": int((gas & m).sum()), "pattern_MK31_KURK_WUS": pat[m].value_counts().to_dict(),
         "snr_quantiles": [round(float(x), 2) for x in g.snr_db[m].quantile([.1, .5, .9])]}
    if magc: F["magnitude"] = pd.cut(g[magc][m], [-9, 1, 2, 99], right=False, labels=["<1", "1-2", ">=2"]).astype(str).value_counts().to_dict()
    res["F"][nm] = F; print("F", nm, F)
save("def_monotone_margin_alaska.json", res)
