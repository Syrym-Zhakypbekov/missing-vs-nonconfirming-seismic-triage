# Plan of the revision analyses, sensors-4736407 round 1 (3 December 2026)

All analyses below are POST HOC: the results of every test set were known when this plan was written. They answer review points R3.2, R3.3,
R3.4, R3.6, R3.7 and R3.9. No frozen verdict (E3, K3, N3, G1, ...) changes. Everything below is reported, whatever it shows. Deviations go
to the end of this file with the date. Common: frozen weights 0.25 / 0.20 / 0.15 by distance rank, SNR weight 0.40, delta 0.45, theta_A 0.60,
theta_D 0.16; comparators P3 (7.5 dB) and P3-2t (8.0 / 10.0 dB); paired day bootstrap of `analysis/paper1_harmonised.py` (2000, seed 7).
Output: `results/revision_r1/*.json`, written by `analysis/revision_r1/*.py`.

## A. Dependence inside the decision (R3.2)
Neighbours less than 50 km apart form a cluster (geometry only; no outcome used). For a cluster with valid members (YES or NO) of weights
w_1..w_m the members' weights are multiplied by s = [max w + (1 - rho)(sum w - max w)] / sum w. rho = 0 is the frozen rule, rho = 1 caps the
cluster at its largest single weight. Values 0, 0.25, 0.5, 0.75, 1; rho = 1 is the primary variant, for c = 1, c = 0.5 and CG-D. No threshold is
re-tuned. Sets: extended II.KURK (IU.MAKZ and IM.MK31, 24 km) and 2024 II.KURK. At IU.MAKZ no two neighbours are within 50 km, so the rule is
unchanged there by construction; this is asserted in code. Reported: dismissed associated, unassociated alerts, escalations per day, difference
to P3 and to P3-2t. Expectation stated before computing: the excess falls, K3 still fails.

## B. Matching window (R3.3)
Data: 2023 IU.MAKZ (four quarters, trigger times stored). Window half-width d/v + 5 s for v = 5.5 (frozen), 6.5, 8.0 km/s, and
T(d) + 5 s, T = first-arrival iasp91 time (TauP, surface source) at the inter-station distance (bound of the arrival-time difference when the
travel-time curve is concave). A state is recomputed from the stored triggers: YES if a trigger is in the window; otherwise NO if the stored
coverage of the 5.5 km/s window is at least 0.9, else MISSING (the coverage of a narrower window is not stored: approximation). Check: v = 5.5 must
reproduce the stored states; the agreement is reported. Reported per variant: share of YES per neighbour, actions of CG, c = 0.5, CG-D, P3, P3-2t,
difference to P3-2t for catalogue-associated alarms. Full-year 2023 only; nothing is claimed for other periods.

## C. Chance confirmation by shifted triggers (R3.4)
Data as B. For each neighbour the trigger list is shifted by k whole days, k = -20..-1, 1..20, circularly inside each quarter (keeps the time of
day). For every reference episode: is there a shifted trigger in its frozen window? Only episodes whose day and whose source day both have a
daily valid share of the neighbour of at least 0.9 are used. Chance YES = mean over shifts; 95% interval by resampling days (1000, seed 7).
Compared with 1 - exp(-2 lambda w) on the same days (lambda per quarter) and with the observed YES share of unassociated episodes. Sensitivity: shifts
of 1 h to 12 h in 1-h steps (not preserving the time of day). Also: the same for the windows of B.

## D. Monotonicity of CG-D (R3.6)
Action order D < E < A. An episode is *in a reversal* if, for its pattern of neighbour states, some lower SNR gives a strictly higher action
(grid 0.01 dB, 0 to 60 dB). Count and share, all and associated, per test set. Monotone variant CG-Dm: the action at SNR s is the highest action
over all SNR up to s (never more dismissive than for a weaker signal). Reported with the same contrasts as CG-D. The registered CG-D is unchanged.

## E. Margins (R3.7)
For CG, c = 0.5 and CG-D against P3 and P3-2t in every test set: upper 95% bound of the difference and verdict at 3, 2 and 1 points; ratio of
dismissed associated alarms with +0.5 in both counts and its 95% day-bootstrap interval; verdict at ratio margin 2. Pre-specified tests are marked.

## F. Alaska (R3.9)
The 169 (CG) and 21 (P3) dismissed CONFIRMED episodes by event magnitude (<1, 1-2, 2 and above, unknown), by proxy-associated or not, and by
pattern of neighbour states; same table for all CONFIRMED episodes. Descriptive only.

## Checks before use
Known numbers must be reproduced first (extended II.KURK: CG 228, P3 49 of 1757; extended IU.MAKZ outage 6 / 99 of 149). If not, stop and report.

## Addendum 1 (3 December 2026, after the results of A-F for Kazakhstan were known, before the runs below)
1. Sections B and C are repeated unchanged on the 2023 AK network runs (three stored quarters; roles MK31, KURK, WUS are the AK stations). Reason: a second region, trigger times also stored.
2. Pairwise distances of neighbours in all four networks; if another pair is within 50 km, section A is run there with the same rule.
3. Independent recomputation: a second implementation of A (rho = 1), C (whole days) and D written without reading the first one; counts must agree exactly, shares within 0.002.

## Addendum 2 (3 December 2026, after an independent recomputation agreed with A, C and D and reported two controls for A)
The control idea and its first results come from that recomputation, so nothing here is blind. Repeated in this repository for the record:
1. A-control 1 (uniform): all valid neighbour weights multiplied by the mean of the cluster factor for two valid members, 0.25/0.45 for the pair plus unchanged WUS is NOT used; instead one common factor f for
   the three neighbours, f chosen so that escalations per day equal those of the cap (grid 0.40 to 1.00 in 0.005) = comparison at matched escalations.
2. A-control 2 (placebo clusters): the same cap for the pairs MAKZ+WUS and MK31+WUS (more than 500 km apart).
Reading fixed now: if the controls reduce the excess about as much as the real cluster, the cap acts as a more conservative operating point and does NOT isolate dependence, and the text says so.
3. C: non-wrapped pairs only, spread over shifts and quarters, calendar-week block bootstrap (1000, seed 7) instead of single days.

## Addendum 3 (3 December 2026, after the strict review of the evidence; nothing below has been computed)
1. Coverage bounds (B). For each narrower window the stored valid fraction of the full window (width 2 w0) allows a valid duration between max(0, V - 2(w0 - w1)) and min(2 w1, V), V = cov * 2 w0.
   An episode-neighbour record is ambiguous when it is not YES and the 90% rule can be met and can be missed within these bounds. All ambiguous records are set to NO, then all to MISSING; dismissals and escalations are
   reported for both, 2023 IU.MAKZ and AK, catalogue-associated alarms. The registered reviewed-associated endpoint of 2023 is also recomputed for every window with the original scorer functions, counts at 5.5 km/s must reproduce 13, 5, 5, 5 of 792 and 10, 1, 1, 1 of 763.
2. Chance on one population (C). Decoupled-window YES, Poisson and observed YES are computed on the same unassociated episodes (catalogue), non-wrapped whole-day shifts, calendar-week block bootstrap (1000, seed 7).
3. Margins of the headline reviewed-event contrasts (E): 2023 (CG, c = 0.5, CG-D against P3-2t, both networks) and Alaska CONFIRMED (against P3 and P3-2t): verdicts at 3, 2, 1 points and the ratio with +0.5 and its day-bootstrap interval. Zero-discordance intervals are marked degenerate.
4. IM.MK31 set to MISSING at IU.MAKZ (extended, 2024) for CG, c = 0.5, CG-D, P3, P3-2t: dismissed associated alarms, escalations per day, difference to P3-2t. Reason: MK31 lies 24 km from the reference, so reference and neighbour records are not independent.
   Descriptive: no verdict is attached.
