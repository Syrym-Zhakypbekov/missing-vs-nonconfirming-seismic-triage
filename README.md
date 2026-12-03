# Missing versus non-confirming neighbour evidence in sparse seismic alarm triage

Code, pre-specified plans, per-episode decision records and result files for the manuscript

> Zhakypbekov, S.; Bykov, A.; Abzhanova, A.; Imanbekova, T.; Lavrov, E.; Shaikemelova, A.; Mametova, R. Missing versus Non-Confirming Neighbour Evidence in Sparse Seismic Alarm Triage: A Criteria-Governed Rule Tested at Kazakhstan and Alaska Stations.

Archive: https://doi.org/10.5281/zenodo.24781527. `MANIFEST_PAPER1.md` maps the tables and figures to scripts and result files.

Run from the repository root with Python 3.12 and `pip install -r requirements.txt`:

| Part of the paper | Command |
|---|---|
| Comparisons, primary family, main tables | `python analysis/paper1_harmonised.py` |
| Matched operating point | `python analysis/paper1_matched_c05.py` |
| Per-variant thresholds | `python analysis/paper1_pervariant_theta.py` |
| Chance confirmation, uniform-rate estimate | `python src/p10x/chanceyes.py` |
| 2023 catalogue labels (download) | `python analysis/tdh2023_p1/labels.py` |
| 2023 test | `python analysis/tdh2023_p1/score.py` |
| Analyses added in the revision | scripts in `analysis/revision_r1/` |

The raw ISC and USGS catalogue copies are not redistributed. `j_addendum3.py` and `f_alaska_magnitude.py` need them: run `analysis/tdh2023_p1/labels.py` and `analysis/ground_truth_v2.py` first. The stress test of Appendix C uses episode files of a separate multi-network study that are not part of this repository; its result files are included.

The plans and pre-registrations are unchanged copies. Post hoc analyses are named post hoc in the paper.

Code: MIT. Results: CC BY 4.0.
