# Plan (post hoc, written and pushed before computing): Paper 1 harmonised comparator and primary family

Context: the P10 manuscript v37 is split into two papers (cold panel C:/review_p10/cold_overnight_0911/TRIAGE.md, M3/M4).
Paper 1 is the single-network paper (IU.MAKZ, II.KURK, KZ network, AK network). This plan fixes, before any number is
computed, the post-hoc re-analysis that Paper 1 reports in its main tables. Nothing here changes a pre-specified verdict;
pre-specified verdicts are reported with their registered comparator (P3 at 7.5 dB).

## 1. One threshold procedure for every policy (M3)
Rule (4) of the manuscript applied on the WHOLE development set (results/stage1_v3/episodes.csv) to every tuned dismissal
threshold. Known from registry v4-P10 (P10X-03): P1t 8.0 dB, P2 10.5 dB, P3 8.0 dB, CG theta_D 0.16. CG-D and c = 0.5 keep
theta_D of CG. This plan recomputes them and stops if they differ.

## 2. Primary comparator P3-2t (M3)
Two-threshold abstaining rule: DISMISS if no neighbour YES and valid SNR < t_D; ALERT if any YES and SNR >= t_A; otherwise
ESCALATE. t_D = the one-procedure P3 threshold of item 1. t_A is chosen on the development episodes only: the value in
{t_D, t_D + 0.5, ..., 30} dB whose number of escalated development episodes is closest to that of CG at its frozen
thresholds (theta_D 0.16, theta_A 0.60); ties go to the lower t_A. Because the dismissal condition of P3-2t equals that of
P3 at t_D, its dismissals equal those of P3 at 8.0 dB (Table B2 of v37); only alerts and escalations depend on t_A.

## 3. Test sets and outputs
Extended IU.MAKZ and II.KURK (2025-01-01 to 2026-06-30), 2024 IU.MAKZ and II.KURK, KZ network (2024-01-08 to 2025-09-30),
AK network (2024-01-08 to 2025-06-30, catalogue labels), and the AK analyst labels (CONFIRMED / REJECTED,
results/ground_truth/episodes_labelled.csv.gz). Policies: P1, P1t 8.0, P3 7.5 (registered), P3-2t, CG (c = 1), CG c = 0.5,
CG-D (frozen development tables, mapped by role as in the original scorers). Per set: dismissed associated alarms (all and
on outage days of the nearest neighbour, < 10% valid), unassociated alerts, escalations per day. Contrasts X - P3-2t for
X in {CG, c = 0.5, CG-D}: dismissed share of associated (published paired day bootstrap, 2000, seed 7, margin 3 points);
unassociated alerts per day and escalations per day (same day bootstrap, 2000, seed 7). AK analyst labels: dismissed share of
CONFIRMED and alert share of REJECTED, X - P3-2t. Reproduction checks: the scorer must reproduce the published frozen counts
of CG, CG-D and P3 (7.5) on every set (Tables 6-12 of v37) before any P3-2t number is written; a mismatch stops the run.

## 4. Primary confirmatory family of Paper 1 (M4)
The pre-specified non-inferiority and outage hypotheses with their registered comparators: E1 (outage days, CG vs P1,
extended IU.MAKZ), E3 (CG vs P3 7.5), K3 (CG vs P3 7.5, II.KURK), D1 at IU.MAKZ and D1 at II.KURK (CG-D vs P3 7.5, 2024).
One-sided p from the published day bootstrap: for margin hypotheses p = (#resamples with difference >= 3 + 1)/(B + 1);
for E1 p = (#resamples with CG - P1 outage dismissed share >= 0 + 1)/(B + 1), resampling outage days. Holm at alpha 0.025
over the five. Every other hypothesis of Paper 1 is reported as secondary or exploratory.

Script: analysis/paper1_harmonised.py. Output: results/paper1/harmonised.json. Reported whatever the outcome.

## Addendum (09.11.2026, before the enlarged Holm adjustment was computed; the unadjusted p values were already known)
Paper 1's single primary family is enlarged to the registry v4-P10 rows (criteria-governed-cross-domain,
plan/HYPOTHESIS_REGISTRY_V4_P10.md) that concern this paper: P10X-03a (E3 under one threshold procedure), P10X-05a/b/c
(chance-corrected CG, c = 0.5, CG-D minus P3 at the 3-point margin, estimator A) and P10X-06a (delta changes no
reviewed-associated dismissal; exact count, p := 0 if zero). Holm over 10 members (E1, E3, K3, D1 x2, P10X-03a, 05a, 05b,
05c, 06a), one-sided alpha 0.025. P10X-04 (chance-YES) is descriptive; P10X-01/02 (equal-budget frontier) belong to the
multi-network paper. Script analysis/paper1_family_holm.py; output results/paper1/primary_family.json.

## Addendum 2 (09.11.2026, after cold round 2, written and pushed before computing)
(a) The primary confirmatory family of Paper 1 is restored to the five pre-specified members (E1, E3, K3, D1 x2; Holm as in
section 4 above). The registry v4-P10 rows are reported as a separate post hoc family with the Holm values of the registry
itself (holm.json, eight rows). (b) Budget-matched comparator for the discounted rule: P3-2t-c05 with t_D = 8.0 dB and t_A
the value in {8.0, ..., 30} dB whose development escalation count is closest to that of CG c = 0.5 at its frozen thresholds
(ties to the lower t_A); contrasts c = 0.5 - P3-2t-c05 and CG-D - P3-2t-c05 on all six sets with the same day bootstrap.
(c) Outage days of the extended IU.MAKZ test: CG - P3-2t and c = 0.5 - P3-2t dismissed share of associated outage alarms
with the outage-day bootstrap of E1 (2000, seed 7). Script analysis/paper1_matched_c05.py; output results/paper1/matched_c05.json.

## Addendum 3 (09.11.2026, after cold round 3, pushed before computing)
Rule (4) applied to each criteria-governed variant on its own development actions (c = 1, c = 0.5, CG-D; theta grid as in (4)),
then the six frozen test sets replayed at those per-variant thresholds: dismissed share of associated alarms, X - P3-2t (8.0/10.0),
published day bootstrap, margin 3 points. Post hoc, descriptive. Script analysis/paper1_pervariant_theta.py; output
results/paper1/pervariant_theta.json.
