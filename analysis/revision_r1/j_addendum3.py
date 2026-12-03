"""Addendum 3 of PLAN_REVISION_R1_2026-12-03.md: coverage bounds, chance on one population, headline margins, MK31 missing. Post hoc."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
SC = os.path.join(ROOT, "analysis", "tdh2023_p1", "score.py")
ns = {"__file__": SC, "__name__": "score_head"}
exec(compile(open(SC, encoding="utf-8").read().split("def score_net(")[0], SC, "exec"), ns)
from obspy.taup import TauPyModel
NB3 = ["MK31", "KURK", "WUS"]; Q = ["2023-01-01", "2023-04-01", "2023-07-01", "2023-10-01", "2024-01-01"]; POL = ("CG", "CG c=0.5", "CG-D", "P3-2t"); XS = POL[:3]; model = TauPyModel("iasp91")
res = {"plan": "addendum 3 (post hoc)", "B_bounds": {}, "C_unassoc": {}, "E_headline": {}, "MK31_missing": {}}


def hit(s, t, w):
    if not len(s): return np.zeros(len(t), bool)
    j = np.searchsorted(s, t - w); return (j < len(s)) & (s[np.minimum(j, len(s) - 1)] <= t + w)


def ratio(days, sel, a, b):
    ud, inv = np.unique(days, return_inverse=True); c = lambda w: np.bincount(inv, w.astype(float), len(ud)); x, y = c((a == "D") & sel), c((b == "D") & sel)
    rng = np.random.default_rng(7); v = []
    for _ in range(2000):
        ix = rng.integers(0, len(ud), len(ud)); v.append((x[ix].sum() + .5) / (y[ix].sum() + .5))
    return {"counts": [int(x.sum()), int(y.sum())], "ratio": round(float((x.sum() + .5) / (y.sum() + .5)), 2), "ci95": [round(float(np.percentile(v, q)), 2) for q in (2.5, 97.5)],
            "discordant": int((((a == "D") != (b == "D")) & sel).sum())}


EXP = {"IU_MAKZ": (792, [13, 5, 5, 5]), "AK": (763, [10, 1, 1, 1])}
for NET in ("IU_MAKZ", "AK"):
    e0, av, dist, info = ns["load_net"](NET); days = e0.day.to_numpy(); rev = e0.rev_assoc.to_numpy(bool); nd = int(av.day.nunique())
    act, cat, *_ = ns["actions"](e0, av, dist, "MAKZ", (8.0, 10.0))
    got = [int(((act[p] == "D") & rev).sum()) for p in POL]; assert (int(rev.sum()), got) == EXP[NET], (NET, int(rev.sum()), got)
    trig, DK = {k: [] for k in NB3}, {}
    for a in Q[:-1]:
        d = os.path.join(R, "tdh2023_p1", "runs", NET, "out_" + a)
        if os.path.exists(os.path.join(d, "triggers.csv")):
            tr = pd.read_csv(os.path.join(d, "triggers.csv")); m = json.load(open(os.path.join(d, "triggers_meta.json")))["yes_window"]
            for k in NB3: trig[k].append(tr[tr.role == k].t_on.to_numpy()); DK[k] = m[k]["distance_km"]
    trig = {k: np.sort(np.concatenate(v)) for k, v in trig.items()}; w0 = {k: DK[k] / 5.5 + 5 for k in NB3}; t = e0.t_on.to_numpy()
    tp = {k: min(x.time for x in model.get_travel_times(0, DK[k] / 111.195, ["p", "P", "Pn", "Pg"])) + 5 for k in NB3}
    WIN = {"v=5.5": w0, "v=6.5": {k: DK[k] / 6.5 + 5 for k in NB3}, "v=8.0": {k: DK[k] / 8 + 5 for k in NB3}, "T(d)": tp}; res["B_bounds"][NET] = {}
    for v, W1 in WIN.items():
        out = {}; amb_all = np.zeros(len(e0), bool)
        for mode in ("retained", "ambiguous=NO", "ambiguous=MISSING"):
            e = e0.copy()
            for k in NB3:
                y = hit(trig[k], t, W1[k]); cov = e0["cov_" + k].to_numpy(float); V = cov * 2 * w0[k]
                lo = np.maximum(0, V - 2 * (w0[k] - W1[k])) / (2 * W1[k]); hi = np.minimum(2 * W1[k], V) / (2 * W1[k])
                if v == "v=5.5": lo = hi = cov
                amb = ~y & (lo < 0.9) & (hi >= 0.9); amb_all |= amb
                no = cov >= 0.9 if mode == "retained" else np.where(amb, mode.endswith("NO"), lo >= 0.9)
                e["n_" + k] = np.where(y, "YES", np.where(no, "NO", "MISSING"))
            if v == "v=5.5" and mode == "retained":
                ag = {k: int((e["n_" + k] != e0["n_" + k]).sum()) for k in NB3}; out["disagree_with_stored"] = ag
            ac, *_ = ns["actions"](e, av, dist, "MAKZ", (8.0, 10.0))
            out[mode] = {p: {"dismissed_cat": int(((ac[p] == "D") & cat).sum()), "dismissed_rev": int(((ac[p] == "D") & rev).sum()), "esc_per_day": round(float((ac[p] == "E").sum()) / nd, 3)} for p in POL}
            for p in XS: out[mode][p]["rev_vs_P3_2t"] = published_boot(days, rev, ac[p], ac["P3-2t"]); out[mode][p]["cat_vs_P3_2t"] = published_boot(days, cat, ac[p], ac["P3-2t"])
        out["ambiguous_episodes"] = int(amb_all.sum()); out["ambiguous_cat_assoc"] = int((amb_all & cat).sum()); out["ambiguous_rev_assoc"] = int((amb_all & rev).sum())
        res["B_bounds"][NET][v] = out
        print("B", NET, v, out.get("disagree_with_stored"), "amb", out["ambiguous_episodes"], out["ambiguous_cat_assoc"], out["ambiguous_rev_assoc"], {m: {p: (out[m][p]["dismissed_cat"], out[m][p]["dismissed_rev"]) for p in POL} for m in ("retained", "ambiguous=NO", "ambiguous=MISSING")}, out["retained"]["CG"]["rev_vs_P3_2t"], flush=True)
    res["E_headline"][NET + " 2023 reviewed, vs P3-2t"] = {p: {**published_boot(days, rev, act[p], act["P3-2t"]), **ratio(days, rev, act[p], act["P3-2t"])} for p in XS}
    res["C_unassoc"][NET] = {}
    for k in NB3:
        X, P, O, D = [], [], [], []
        for a, b in zip(Q[:-1], Q[1:]):
            d = os.path.join(R, "tdh2023_p1", "runs", NET, "out_" + a)
            if not os.path.exists(os.path.join(d, "triggers.csv")): continue
            ep = pd.read_csv(os.path.join(d, "episodes.csv")); tr = pd.read_csv(os.path.join(d, "triggers.csv")); s = np.sort(tr[tr.role == k].t_on.to_numpy()); va = pd.read_csv(os.path.join(d, "availability.csv")).set_index("day")[f"{k}_valid_share"]
            good = set(va[va >= 0.9].index); t0, t1 = (pd.Timestamp(x, tz="UTC").timestamp() for x in (a, b)); ep = ep[ep.assoc_event < 0]; tt = ep.t_on.to_numpy(); dd = ep.t_on_utc.str[:10].to_numpy()
            g0 = np.array([x in good for x in dd]); h = np.zeros(len(tt)); n = np.zeros(len(tt))
            sd = pd.to_datetime(s, unit="s").strftime("%Y-%m-%d"); lam = float(np.isin(sd, list(good)).sum()) / (va[va >= 0.9].sum() * 86400)
            for q in list(range(-20, 0)) + list(range(1, 21)):
                src = tt - q * 86400.0; m = g0 & (src > t0 + 200) & (src < t1 - 200) & np.array([x in good for x in pd.to_datetime(src, unit="s").strftime("%Y-%m-%d")]); h += hit(s, src, w0[k]) * m; n += m
            u = n > 0; X.append(h[u] / n[u]); P.append(np.full(u.sum(), 1 - np.exp(-2 * lam * w0[k]))); O.append(hit(s, tt[u], w0[k]).astype(float)); D.append(dd[u])
        x, p, o = map(np.concatenate, (X, P, O)); wk = pd.to_datetime(np.concatenate(D)).to_period("W").astype(str); uw, inv = np.unique(wk, return_inverse=True); cc = np.bincount(inv)
        S = [np.bincount(inv, z) for z in (x, p, o)]; rng = np.random.default_rng(7); B = []
        for _ in range(1000):
            ix = rng.integers(0, len(uw), len(uw)); c = cc[ix].sum(); B.append([S[0][ix].sum() / c, (S[0][ix].sum() - S[1][ix].sum()) / c, (S[2][ix].sum() - S[0][ix].sum()) / c])
        ci = lambda i: [round(float(np.percentile(np.array(B)[:, i], q)), 4) for q in (2.5, 97.5)]
        r = {"n": len(x), "weeks": len(uw), "decoupled_yes": round(float(x.mean()), 4), "ci95": ci(0), "poisson_good_days": round(float(p.mean()), 4), "minus_poisson_ci95": ci(1), "observed_yes": round(float(o.mean()), 4), "observed_minus_decoupled": round(float((o - x).mean()), 4), "obs_minus_dec_ci95": ci(2)}
        res["C_unassoc"][NET][k] = r; print("C", NET, k, r, flush=True)
g = pd.read_csv(os.path.join(R, "ground_truth", "episodes_labelled.csv.gz")); g["day"] = g.t_on_utc.str[:10]
gav = pd.concat([pd.read_csv(os.path.join(d, "availability.csv")) for d in SETS["AK network"][0]]).drop_duplicates("day"); ga, *_ = actions(g, gav, {"MK31": 29.4, "KURK": 537.6, "WUS": 642.7}, "MAKZ", (8.0, 10.0)); conf = (g["gt"] == "CONFIRMED").to_numpy(); gd = g.day.to_numpy()
assert int(((ga["CG"] == "D") & conf).sum()) == 169
for y in ("P3", "P3-2t"): res["E_headline"]["AK CONFIRMED vs " + y] = {p: {**published_boot(gd, conf, ga[p], ga[y]), **ratio(gd, conf, ga[p], ga[y])} for p in XS}
for k, v in res["E_headline"].items():
    for p, r in v.items():
        r["met"] = {str(m): bool(r["ci95_pp"][1] < m) for m in (3, 2, 1)}; r["ratio_met_2"] = bool(r["ci95"][1] < 2); r["degenerate"] = r["discordant"] == 0; print("E", k, p, r["diff_pp"], r["ci95_pp"], r["met"], r["counts"], r["ratio"], r["ci95"], "degenerate" if r["degenerate"] else "", flush=True)
for name in ("extended IU.MAKZ", "2024 IU.MAKZ"):
    ep, av, dist, tref, act, assoc, days, out_ = get(name); nd = int(av.day.nunique()); e = ep.copy(); e["n_MK31"] = "MISSING"; ac, *_ = actions(e, av, dist, tref, (8.0, 10.0)); r = {}
    for lab, A in (("as recorded", act), ("MK31 missing", ac)):
        r[lab] = {p: {"dismissed_assoc": int(((A[p] == "D") & assoc).sum()), "unassoc_alerts": int(((A[p] == "A") & ~assoc).sum()), "esc_per_day": round(float((A[p] == "E").sum()) / nd, 2)} for p in POL + ("P3",)}
        for p in XS: r[lab][p]["vs_P3_2t"] = published_boot(days, assoc, A[p], A["P3-2t"])
    res["MK31_missing"][name] = r; print("MK31", name, {l: {p: (z["dismissed_assoc"], z["esc_per_day"], z.get("vs_P3_2t", {}).get("diff_pp"), z.get("vs_P3_2t", {}).get("ci95_pp")) for p, z in x.items()} for l, x in r.items()}, flush=True)
save("j_addendum3.json", res)
