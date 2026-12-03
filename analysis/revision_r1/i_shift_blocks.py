"""Addendum 2 point 3: shifted triggers without wrap-around, spread over shifts and quarters, calendar-week block bootstrap. 2023 IU.MAKZ and AK."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
NB3 = ["MK31", "KURK", "WUS"]; Q = ["2023-01-01", "2023-04-01", "2023-07-01", "2023-10-01", "2024-01-01"]; res = {}


def hit(s, t, w):
    if not len(s): return np.zeros(len(t), bool)
    j = np.searchsorted(s, t - w); return (j < len(s)) & (s[np.minimum(j, len(s) - 1)] <= t + w)


for NET in ("IU_MAKZ", "AK"):
    res[NET] = {}
    for k in NB3:
        X, D, P, QN, SH = [], [], [], [], {s: [0, 0] for s in list(range(-20, 0)) + list(range(1, 21))}; low = []
        for a, b in zip(Q[:-1], Q[1:]):
            d = os.path.join(R, "tdh2023_p1", "runs", NET, "out_" + a)
            if not os.path.exists(os.path.join(d, "triggers.csv")): continue
            ep = pd.read_csv(os.path.join(d, "episodes.csv")); tr = pd.read_csv(os.path.join(d, "triggers.csv")); av = pd.read_csv(os.path.join(d, "availability.csv")).set_index("day")
            w = json.load(open(os.path.join(d, "triggers_meta.json")))["yes_window"][k]["window_s"]; s = np.sort(tr[tr.role == k].t_on.to_numpy()); ref = np.sort(ep.t_on.to_numpy())
            un = s[~hit(ref, s, w)]; t0, t1 = (pd.Timestamp(x, tz="UTC").timestamp() for x in (a, b)); t = ep.t_on.to_numpy(); day = ep.t_on_utc.str[:10].to_numpy()
            good = {x: v >= 0.9 for x, v in av[f"{k}_valid_share"].items()}; g0 = np.array([good.get(x, False) for x in day]); h = np.zeros(len(t)); n = np.zeros(len(t)); hl = np.zeros(len(t))
            for kk in SH:
                src = t - kk * 86400.0; m = g0 & (src > t0 + 200) & (src < t1 - 200)
                gs = np.array([good.get(x, False) for x in pd.to_datetime(src, unit="s").strftime("%Y-%m-%d")]); m &= gs
                v = hit(s, src, w); h += v * m; n += m; hl += hit(un, src, w) * m; SH[kk][0] += int((v & m).sum()); SH[kk][1] += int(m.sum())
            u = n > 0; lam = len(s) / (av[f"{k}_valid_share"].sum() * 86400); X.append(h[u] / n[u]); low.append(hl[u] / n[u]); D.append(day[u]); P.append(np.full(u.sum(), 1 - np.exp(-2 * lam * w)))
            QN.append((a, float((h[u] / n[u]).mean()), float(1 - np.exp(-2 * lam * w))))
        x, p, l = map(np.concatenate, (X, P, low)); wk = pd.to_datetime(np.concatenate(D)).to_period("W").astype(str); uw, inv = np.unique(wk, return_inverse=True)
        sx, sp, sl, c = (np.bincount(inv, v) for v in (x, p, l, np.ones(len(x)))); rng = np.random.default_rng(7); B = []
        for _ in range(1000):
            ix = rng.integers(0, len(uw), len(uw)); B.append((sx[ix].sum() / c[ix].sum(), (sx[ix].sum() - sp[ix].sum()) / c[ix].sum()))
        B = np.array(B); sh = [v[0] / v[1] for v in SH.values() if v[1]]
        res[NET][k] = {"decoupled_yes": round(float(x.mean()), 4), "ci95_week_blocks": [round(float(np.percentile(B[:, 0], q)), 4) for q in (2.5, 97.5)], "poisson": round(float(p.mean()), 4),
                       "minus_poisson_ci95": [round(float(np.percentile(B[:, 1], q)), 4) for q in (2.5, 97.5)], "lower_bound_unmatched_triggers": round(float(l.mean()), 4),
                       "range_over_shifts": [round(min(sh), 4), round(max(sh), 4)], "quarters(shift,poisson)": [(a, round(u, 3), round(v, 3)) for a, u, v in QN], "weeks": int(len(uw))}
        print(NET, k, res[NET][k], flush=True)
save("i_shift_blocks.json", res)
