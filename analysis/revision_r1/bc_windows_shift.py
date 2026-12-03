"""Plan sections B (R3.3, matching window) and C (R3.4, shifted triggers) on 2023 IU.MAKZ, the only runs with stored trigger times. Post hoc."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from obspy.taup import TauPyModel

NB3 = ["MK31", "KURK", "WUS"]; Q = ["2023-01-01", "2023-04-01", "2023-07-01", "2023-10-01", "2024-01-01"]
NET = sys.argv[1] if len(sys.argv) > 1 else "IU_MAKZ"; RUN = os.path.join(R, "tdh2023_p1", "runs", NET); model = TauPyModel("iasp91")
chunks = []
for a, b in zip(Q[:-1], Q[1:]):
    d = os.path.join(RUN, "out_" + a)
    if not os.path.exists(os.path.join(d, "triggers.csv")): continue   # AK third quarter 2023 was not completed
    ep = pd.read_csv(os.path.join(d, "episodes.csv")); tr = pd.read_csv(os.path.join(d, "triggers.csv"))
    av = pd.read_csv(os.path.join(d, "availability.csv")).set_index("day"); meta = json.load(open(os.path.join(d, "triggers_meta.json")))
    chunks.append((a, pd.Timestamp(a, tz="UTC").timestamp(), pd.Timestamp(b, tz="UTC").timestamp(), ep, {k: np.sort(tr[tr.role == k].t_on.to_numpy()) for k in NB3}, av, meta))
DKM = {k: chunks[0][6]["yes_window"][k]["distance_km"] for k in NB3}
taup = {k: min(x.time for x in model.get_travel_times(0, DKM[k] / 111.195, ["p", "P", "Pn", "Pg"])) for k in NB3}
WIN = {"v=5.5": {k: DKM[k] / 5.5 + 5 for k in NB3}, "v=6.5": {k: DKM[k] / 6.5 + 5 for k in NB3}, "v=8.0": {k: DKM[k] / 8.0 + 5 for k in NB3}, "T(d)": {k: taup[k] + 5 for k in NB3}}


def hit(starts, t, w):
    if not len(starts): return np.zeros(len(t), bool)
    j = np.searchsorted(starts, t - w); return (j < len(starts)) & (starts[np.minimum(j, len(starts) - 1)] <= t + w)


res = {"plan": "sections B and C (post hoc)", "distance_km": DKM, "half_window_s": {v: {k: round(x, 1) for k, x in d.items()} for v, d in WIN.items()}}
# ---- B
allep = pd.concat([c[3] for c in chunks], ignore_index=True); allav = pd.concat([c[5].reset_index() for c in chunks]).drop_duplicates("day"); B = {}
for v in WIN:
    parts = []
    for a, t0, t1, ep, tr, av, meta in chunks:
        e = ep.copy()
        for k in NB3:
            y = hit(tr[k], e.t_on.to_numpy(), WIN[v][k]); e["n_" + k] = np.where(y, "YES", np.where(ep["cov_" + k] >= 0.9, "NO", "MISSING"))
        parts.append(e)
    e = pd.concat(parts, ignore_index=True); e["day"] = e.t_on_utc.str[:10]
    act, assoc, days, out, *_ = actions(e, allav, DKM, "MAKZ", (8.0, 10.0)); nd = int(allav.day.nunique())
    agree = {k: round(float((e["n_" + k] == allep["n_" + k]).mean()), 5) for k in NB3}
    B[v] = {"agreement_with_stored": agree, "yes_share": {k: round(float((e["n_" + k] == "YES").mean()), 4) for k in NB3}, "assoc": int(assoc.sum()), "episodes": len(e)}
    for p in ("CG", "CG c=0.5", "CG-D", "P3", "P3-2t"):
        x = act[p]; B[v][p] = {"dismissed_assoc": int(((x == "D") & assoc).sum()), "unassoc_alerts": int(((x == "A") & ~assoc).sum()), "esc_per_day": round(float((x == "E").sum()) / nd, 2)}
        if p.startswith("CG"): B[v][p]["vs_P3_2t"] = published_boot(days, assoc, x, act["P3-2t"])
    print(v, agree, B[v]["yes_share"], {p: (B[v][p]["dismissed_assoc"], B[v][p]["esc_per_day"]) for p in ("CG", "CG c=0.5", "CG-D", "P3-2t")}, flush=True)
res["B"] = B
# ---- C
SH_D = [k * 86400.0 for k in list(range(-20, 0)) + list(range(1, 21))]; SH_H = [h * 3600.0 for h in range(1, 13)]; C = {}
for v in WIN:
    C[v] = {}
    for k in NB3:
        rec = {"days": [], "chance": [], "pois": [], "obs_un": []};
        for lab, SH in (("days", SH_D), ("hours", SH_H)):
            num = []; D = []; PO = []; OB = []
            for a, t0, t1, ep, tr, av, meta in chunks:
                t = ep.t_on.to_numpy(); L = t1 - t0; day = ep.t_on_utc.str[:10].to_numpy(); good = {d: s >= 0.9 for d, s in av[f"{k}_valid_share"].items()}
                g0 = np.array([good.get(x, False) for x in day]); h = np.zeros(len(t)); n = np.zeros(len(t))
                lam = len(tr[k]) / (av[f"{k}_valid_share"].sum() * 86400)
                for s in SH:
                    src = t0 + (t - s - t0) % L
                    gs = np.array([good.get(x, False) for x in pd.to_datetime(src, unit="s").strftime("%Y-%m-%d")])
                    m = g0 & gs & (src > t0 + 200) & (src < t1 - 200)
                    h += hit(tr[k], src, WIN[v][k]) * m; n += m
                u = n > 0; num.append(h[u] / n[u]); D.append(day[u]); PO.append(np.full(u.sum(), 1 - np.exp(-2 * lam * WIN[v][k])))
                OB.append(np.where(ep.assoc_event.to_numpy()[u] < 0, hit(tr[k], t[u], WIN[v][k]), np.nan))
            x = np.concatenate(num); d_ = np.concatenate(D); po = np.concatenate(PO); ob = np.concatenate(OB)
            ud, inv = np.unique(d_, return_inverse=True); sx = np.bincount(inv, x); sp = np.bincount(inv, po); c = np.bincount(inv)
            rng = np.random.default_rng(7); bs = []; bd = []
            for _ in range(1000):
                ix = rng.integers(0, len(ud), len(ud)); bs.append(sx[ix].sum() / c[ix].sum()); bd.append((sx[ix].sum() - sp[ix].sum()) / c[ix].sum())
            rec_ = {"episodes": int(len(x)), "days": int(len(ud)), "chance_yes": round(float(x.mean()), 4), "ci95": [round(float(np.percentile(bs, q)), 4) for q in (2.5, 97.5)],
                    "poisson": round(float(po.mean()), 4), "chance_minus_poisson": round(float(x.mean() - po.mean()), 4),
                    "diff_ci95": [round(float(np.percentile(bd, q)), 4) for q in (2.5, 97.5)], "observed_yes_unassoc": round(float(np.nanmean(ob)), 4)}
            C[v].setdefault(k, {})[lab] = rec_
            if v in ("v=5.5", "T(d)"): print("C", v, k, lab, rec_, flush=True)
res["C"] = C
save("bc_windows_shift.json" if NET == "IU_MAKZ" else f"bc_windows_shift_{NET}.json", res)
