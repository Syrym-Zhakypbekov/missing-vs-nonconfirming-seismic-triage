"""Plan section F, missing part: magnitudes of the CONFIRMED events (the labelled ledger has no magnitude column). Descriptive, post hoc."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
g = pd.read_csv(os.path.join(R, "ground_truth", "episodes_labelled.csv.gz")); c = pd.read_csv(os.path.join(R, "ground_truth", "labels", "comcat_current.csv"))
idc = "id" if "id" in c.columns else [x for x in c.columns if "id" in x.lower()][0]; mc = [x for x in c.columns if x.lower().startswith("mag")][0]
m = g.gt_event.map(c.drop_duplicates(idc).set_index(idc)[mc]); g["m"] = pd.to_numeric(m); conf = g["gt"] == "CONFIRMED"; out = {"matched": int(m[conf].notna().sum()), "confirmed": int(conf.sum())}
for nm, s in (("all CONFIRMED", conf), ("CG dismissed", conf & (g.act_CG == "DISMISS")), ("P3 dismissed", conf & (g.act_P3 == "DISMISS")), ("CG dismissed, proxy-associated", conf & (g.act_CG == "DISMISS") & (g.assoc_event >= 0))):
    b = pd.cut(pd.to_numeric(g.m[s]), [-9, 1, 1.5, 2, 3, 99], right=False, labels=["<1", "1-1.5", "1.5-2", "2-3", ">=3"]).astype(object).fillna("unknown").value_counts().to_dict()
    out[nm] = {"n": int(s.sum()), "mag": b, "median": round(float(g.m[s].median()), 2)}; print(nm, out[nm])
for lo, hi in ((-9, 1), (1, 2), (2, 99)):
    s = conf & (g.m >= lo) & (g.m < hi); out[f"share dismissed {lo}..{hi}"] = {"n": int(s.sum()), "CG": int((s & (g.act_CG == "DISMISS")).sum()), "P3": int((s & (g.act_P3 == "DISMISS")).sum())}; print(lo, hi, out[f"share dismissed {lo}..{hi}"])
save("f_alaska_magnitude.json", out)
