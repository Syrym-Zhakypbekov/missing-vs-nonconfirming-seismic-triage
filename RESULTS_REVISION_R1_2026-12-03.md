# Results of the revision analyses, round 1 (3 December 2026)

Plan: PLAN_REVISION_R1_2026-12-03.md (commit aefe055, pushed before computing). Scripts analysis/revision_r1/, numbers results/revision_r1/.
All POST HOC. The published counts were reproduced by assertion in every script before any new number. Differences are percentage points of dismissed
associated alarms against P3 (7.5 dB) unless said otherwise, 95% paired day bootstrap (2000, seed 7).

## A. Dependence in the formula (R3.2)
| Set | rule | rho = 0 (frozen) | rho = 1 (cluster cap) |
|---|---|---|---|
| extended II.KURK | CG | 228 dismissed, +10.19 [8.72, 11.76] | 103, +3.07 [2.33, 3.89] |
| | c = 0.5 | 69, +1.14 [0.68, 1.67] | 26, -1.31 [-1.90, -0.78] |
| | CG-D | 70, +1.20 [0.71, 1.72] | 26, -1.31 [-1.90, -0.78] |
| 2024 II.KURK | CG | 101, +9.29 [7.48, 11.14] | 56, +4.54 [3.25, 5.84] |
| | c = 0.5, CG-D | 30, +1.80 [1.04, 2.68] | 8, -0.53 [-1.04, -0.11] |

The cap lowers the excess (70% in 2025-26, half in 2024), but the controls of addendum 2 show that this does NOT isolate dependence (see below): the cap acts as a more conservative operating point. More escalations (extended, CG 14.99 -> 19.04 per day, P3-2t 15.24). Upper bound against P3 is 3.89, so non-inferiority is not established; against P3-2t it is 2.77. At IU.MAKZ the rule is
unchanged by construction (asserted). Thresholds were not re-tuned.

## B. Matching window (R3.3), 2023 IU.MAKZ, 1352 catalogue-associated alarms
Half-window at G.WUS 125 s (5.5 km/s), 107 (6.5), 88 (8.0), 94 (travel-time bound). v = 5.5 reproduced every stored state (agreement 1.0). Difference to P3-2t:
CG 1.63 [0.96, 2.36] → 1.92 → 2.00 [1.30, 2.82] (8.0) and 2.00 [1.30, 2.82] (bound); c = 0.5 0.22 [0.00, 0.52] in all four; CG-D 0.30 [0.07, 0.64] in all four. Absolute dismissals rise for every rule
(CG 41 → 51, P3-2t 19 → 24), escalations fall (CG 17.48 → 16.09 per day). No verdict at 3 points changes. Limits: coverage of narrower windows is approximated; one year, one reference.

## C. Shifted triggers (R3.4), 2023 IU.MAKZ
| Neighbour | shifted by whole days | Poisson, same days | observed YES, unassociated |
|---|---|---|---|
| IM.MK31 | 0.007 [0.007, 0.007] | 0.007 | 0.356 |
| II.KURK | 0.062 [0.060, 0.064] | 0.065 | 0.226 |
| G.WUS | **0.477 [0.466, 0.489]** | 0.545 | 0.550 |

Poisson OVERSTATES the chance rate at G.WUS by 0.068 [0.060, 0.076] (triggers are clustered in time); hour shifts give 0.473. The empirical chance share is still 0.48, and the
observed YES share of unassociated episodes exceeds it by only 0.07. This is a window-level rate, not the share of observed YES records that are spurious. The empirical value is better than Poisson; the conclusion that G.WUS confirms by chance often stands. With the travel-time window chance falls to 0.407. The 2024 Poisson 0.478 in the paper is another year and is not comparable number by number.

## D. Monotonicity (R3.6)
| Set | patterns with a reversal / seen | episodes affected | associated affected | dismissed associated CG-D → monotone |
|---|---|---|---|---|
| extended IU.MAKZ | 3 / 18 | 70 (0.38%) | 29 | 38 → 38 |
| extended II.KURK | 4 / 26 | 43 (0.25%) | 7 | 70 → 69 |
| 2024 IU.MAKZ | 2 / 12 | 20 (0.16%) | 1 | 17 → 17 |
| 2024 II.KURK | 3 / 17 | 10 (0.10%) | 0 | 30 → 30 |
| KZ | 0 / 19 | 0 | 0 | 36 → 36 |
| AK | 3 / 26 | 13 (0.08%) | 5 | 5 → 5 |

156 of the episodes in all sets are affected; 136 escalations become alerts and 20 dismissals become escalations. Nothing becomes a dismissal, by construction.

## E. Margins (R3.7)
Pre-specified tests, upper bound of the difference to P3 and verdict at 3 / 2 / 1 points: E3 3.18 no/no/no · K3 11.76 no/no/no · D1 IU.MAKZ 0.89 yes/yes/yes · D1 II.KURK 2.68 yes/**no**/no ·
N3 4.69 no/no/no · N5 1.23 yes/yes/**no** · R3 2.02 yes/**no**/no · R5 0.30 yes/yes/yes · R6 0.34 yes/yes/yes. So D1 II.KURK and R3 depend on the 3-point margin.
Ratio of dismissed associated alarms (+0.5 each), criterion upper bound below 2: met by NONE of the nine pre-specified tests (upper bounds E3 3.51, K3 6.01, D1 2.33 and 3.71,
N3 9.88, N5 3.17, R3 61, R5 and R6 7.00; R5 and R6 rest on 3 to 6 dismissals). Against P3-2t the discounted rules meet 2 points in every set (largest upper bound 1.74, 2024 II.KURK).

## F. Alaska (R3.9)
169 dismissed by CG: 35 below M 1, 124 of M 1-2, 10 of M 2 or more; 13 are proxy-associated. P3: 4, 16, 1. All CONFIRMED: 99, 2049, 1795. Of events of M 2 or more CG dismissed 10 of 1795 (0.56%), P3 1; below M 2
159 of 2148 (7.4%), P3 20 (0.9%). The proxy (M >= 2) cannot see most of the excess. 156 of the 169 have three NOs. Chance matching explains part of it (106.5 of 169 expected; already in §4.10).

## Deviations and notes
- The first start of the scripts stopped on a loader bug (IndentationError) before any number; fixed, rerun. `f_alaska_magnitude.py` was added because the ledger has no magnitude column; its first two runs stopped on an attribute error.
- Section D: an episode counts as affected when a lower SNR on the 0.01-dB grid gives a higher action.
- Section B uses catalogue-associated alarms; the registered 2023 endpoint (reviewed-associated) is not recomputed.
- The marks of pre-specified tests follow the registrations read on 3.12 (N3, N5, R3, R5, R6) and §3.6 (E3, K3, D1).

## Addendum 1: AK 2023 (second region), three stored quarters
- C: chance YES by whole-day shifts / Poisson / observed YES in unassociated episodes: AK.L22K (29 km) 0.008 / 0.008 / 0.194; AK.COLD (536 km) 0.066 [0.063, 0.068] / 0.067 / 0.077; AK.E22K (641 km) 0.048 [0.044, 0.052] / 0.052 / 0.055.
  Poisson is close there; the large chance rate and the Poisson error are specific to G.WUS (25,299 triggers in one quarter). The two distant AK stations confirm unassociated alarms hardly more often than by chance.
- B: CG dismisses 18, 18, 19, 19 catalogue-associated alarms for 5.5, 6.5, 8.0 km/s and the travel-time bound; c = 0.5, CG-D and P3-2t 3 in all four. States at 5.5 km/s reproduced exactly.
- Neighbour pairs: KZ neighbours lie hundreds of km apart and AK.COLD-AK.E22K about 120 km (coordinates in the registrations), so II.KURK is the only set with a pair under 50 km. Computed by hand from the registrations.

## Addendum 2: controls of A (post hoc)
Independent second implementation (no access to the scripts or results of this folder): A, C (whole days) and D agree with the numbers above.
Cluster cap rho = 1, CG, at II.KURK against (i) uniform scaling of all neighbour weights at matched escalations, (ii) caps on pairs more than 500 km apart:
| Set | cap (real pair) | uniform, matched escalations | cap minus uniform, points | placebo MAKZ+WUS | placebo MK31+WUS |
|---|---|---|---|---|---|
| extended | 103, 10394 escalations | f = 0.63: 104, 10408 | -0.06 [-0.52, 0.38] | 188, 8700 | 187, 8766 |
| 2024 | 56, 6804 | f = 0.665: 54, 6807 | +0.21 [0.00, 0.54] | 64, 6436 | 66, 6389 |
At equal escalations the cluster cap dismisses no fewer associated alarms than scaling every neighbour weight. EARLIER WORDING «the cap removes the dependence / dependence explains the excess» IS WITHDRAWN.
Placebos escalate less than the real cap (8700 vs 10394), so they are not a matched comparison.

## Addendum 3 (plan 37bfd60, pushed before computing; analysis/revision_r1/j_addendum3.py, results/revision_r1/j_addendum3.json)
The registered 2023 counts were reproduced first (13, 5, 5, 5 of 792; 10, 1, 1, 1 of 763) and the stored states at 5.5 km/s without a single difference.
1. Coverage bounds: ambiguous NO/MISSING records are 0 at IU.MAKZ for every window and 0, 1, 6, 4 in Alaska (5.5, 6.5, 8.0 km/s, travel-time bound; one associated, at 8.0 km/s). Setting all of them to NO or to MISSING changes no dismissal count of associated alarms.
   Reviewed-associated endpoint, CG minus P3-2t: IU.MAKZ 1.01 [0.38, 1.77], 1.26 [0.52, 2.10], 1.39 [0.62, 2.24], 1.39 [0.62, 2.24] (13-5, 15-5, 18-7, 18-7); AK 1.18 [0.42, 1.96], 1.18, 1.31 [0.53, 2.15], 1.31. c = 0.5 and CG-D dismiss the same number as P3-2t in every window.
   Narrower windows move the 2023 full-weight upper bound above 2 points; all stay below 3.
2. Same unassociated episodes, week blocks, good days: G.WUS decoupled YES 0.479 [0.449, 0.509], Poisson 0.546 (difference -0.085 to -0.049), observed 0.550, observed minus decoupled 0.072 [0.050, 0.094]. IM.MK31 0.007 / 0.007 / 0.356; II.KURK 0.062 [0.056, 0.068] / 0.065 / 0.226.
   AK: L22K 0.008 / 0.008 / 0.194; COLD 0.070 [0.062, 0.078] / 0.066 / 0.077 (excess 0.008 [-0.011, 0.027]); E22K 0.048 [0.041, 0.057] / 0.051 / 0.055 (excess 0.006 [-0.004, 0.017]).
3. Headline reviewed-event contrasts. 2023 CG meets 3 and 2 points, not 1, on both networks; ratio 2.45 [1.46, 6.61] and 7.0 [2.6, 29.0], not below 2. Discounted variants: no discordant COUNT (equal totals); intervals degenerate. Alaska CONFIRMED: CG fails every margin (ratio 7.88 [5.47, 13.4] to P3, 6.16 [4.42, 9.49] to P3-2t);
   c = 0.5 and CG-D meet 1 point against both; ratio against P3 1.47 [1.16, 2.04] and 1.51 [1.18, 2.14] (not below 2), against P3-2t 1.15 [0.93, 1.44] and 1.18 [0.96, 1.51] (below 2).
4. IM.MK31 set to MISSING. Extended IU.MAKZ: CG 98 -> 95, c = 0.5 38 -> 34, CG-D 38 -> 25, P3-2t 50 -> 89, P3 38 -> 72; CG minus P3-2t 0.24 [-0.24, 0.77]; escalations CG 16.21 -> 20.25, P3-2t 15.73 -> 17.30 per day. 2024: CG 34 -> 40, 17 -> 13, 17 -> 11, 14 -> 25, 11 -> 19; CG minus P3-2t 1.21 [0.64, 1.85].
   Without the near neighbour the comparators dismiss more and the rule escalates more.
