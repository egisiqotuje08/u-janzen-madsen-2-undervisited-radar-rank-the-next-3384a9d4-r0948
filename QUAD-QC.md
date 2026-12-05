# Quad QC — Undervisited Radar r0948

Entry: `main.py` (Model D forecaster + quiet-week parsimony margin in the
pick policy). Competition closes 7 Dec 2026 03:00 WIB. This session does not
submit; the coordinator bundles transcripts and submits after the gate.

## 1. CHECK — brief conformance and local tests

- Kit init anchor printed before the first authored write in this session:
  `makefun anchor 8b01c3c3e0a0ac5b88e80a4c21891ee6ce8303e7 round 34545542`.
- IO contract: reads `/input/<id>.in`, writes `/output/<id>.out` (argv
  override for local tests); output is `{"ranked":[...]}` with at most 10
  unique eligible ids (`visits < 25000`); empty list is emitted on nothing
  weeks and on unreadable input.
- Official checker (`examples/reference/checker/pack/main.ts`) on all 13
  dev examples: **dev 100/100** (ex1 4 pts + 12 practice x 8 pts).
  Model D parity before the parsimony lever matched the recorded Model D
  scores exactly on all 13 (ex1 1.0, p01 .4693, p02 .4693, p03 .7654,
  p04 .6844, p05 .6367, p06 .7709, p07 .7479, p08 .9364, p09 .9052,
  p10-p12 1.0); the adopted lever improves p01/p02 to .6131 and leaves
  every other score unchanged (p03/p05 pick one fewer game, same score).
- Runtime: 0.08-0.23 s per snapshot locally (cap 2 s), stdlib only
  (`glob, json, math, os, sys`), no network.
- Edge cases verified: empty games list, no eligible game, all-zero daily
  visits, BOM-prefixed input (ex1 still picks g114), missing fields,
  malformed JSON, empty file — all exit 0 with a valid JSON answer.

## 2. RECHECK — independent rerun from scratch

- Checker rerun from a clean output directory reproduces the table above.
- Determinism: two runs over all 13 examples are byte-identical.
- Golf parity: the golfed `main.py` produces byte-identical output to the
  pre-golf version on all 13 examples and on 200 synthetic random
  snapshots (50-340 games, mixed archetypes, spikes, young launches).
- Nested leave-one-snapshot-out (LOSO) on the 12 practice snapshots
  (hyper-parameters chosen by inner LOSO on the other 11 in every fold):

  | Model | mean | quiet | normal | viral | nothing | min fold |
  | --- | --- | --- | --- | --- | --- | --- |
  | Model D (reported nested) | 0.7733 | 0.5852 | 0.6745 | 0.8632 | 1.0000 | 0.4693 |
  | Model D (fixed, this build) | 0.7821 | 0.5680 | 0.6973 | 0.8632 | 1.0000 | 0.4693 |
  | **Adopted: D + parsimony margin** | **0.7941** | **0.6159** | **0.6973** | **0.8632** | **1.0000** | **0.4693** |

  Adoption gate (mean > 0.7733, quiet > 0.5852, min >= 0.4693): **pass**.
  With the margin tuned on all 12 (0.2 x P(quiet)) the in-sample scores
  are mean 0.8061, quiet 0.6639, min 0.6131; practice hidden-points proxy
  69/69 (every practice week clears the 0.6 bar, nothing weeks empty).

## 3. CROSSCHECK — adversarial comparison

Levers tried under the same nested LOSO protocol (adopted only on a gate
pass; full per-fold tables in the run logs):

| Lever | mean | quiet | min | verdict |
| --- | --- | --- | --- | --- |
| Naive top-10 by last-7 visits | 0.0476 | 0.0694 | 0.0000 | baseline, far below |
| Naive top-10 by total visits | 0.0460 | 0.0463 | 0.0000 | baseline, far below |
| Logistic regression (53 feats) | 0.7134 | 0.4898 | 0.2346 | reject |
| Ridge on log(final/100k) | 0.7578 | 0.6159 | 0.4693 | reject (mean) |
| Growth-multiple ridge, all games | 0.7658 | 0.5680 | 0.4693 | reject |
| Demeaned residual ridge | 0.7678 | 0.5680 | 0.4693 | reject |
| Ensemble D + logistic (logit) | 0.7740 | 0.5680 | 0.4693 | reject (quiet) |
| Ensemble D + ridge (logit) | 0.7678 | 0.5680 | 0.4693 | reject |
| Triple D + ridge + logistic | 0.7768 | 0.5680 | 0.4693 | reject (quiet) |
| Young/kind-conditional ensembles | 0.7659-0.7791 | 0.5680 | 0.4693 | reject |
| Model D constant refit (coordinate) | 0.7590 | 0.5680 | 0.4693 | reject |
| Temperature sharpening / count targets | 0.7474-0.7821 | 0.4988-0.5680 | <=0.4693 | reject |
| Exact conditional pick policy (PB) | 0.7821 | 0.5680 | 0.4693 | no change |
| **Parsimony margin 0.2*P(quiet)** | **0.7941** | **0.6159** | **0.4693** | **adopt** |
| D + logistic ens + margin | 0.8061 | 0.6639 | 0.6131 | gate pass, not adopted: identical practice picks to D + margin at 0.2, extra size/complexity unproven on hidden weeks |

Weakest dimension: quiet weeks — the second breakout is often a young
launch or late riser the snapshot barely shows (p01 g91975 ranked 27th,
p03 g81621 17th). The margin wins by dropping the modelled-weak third
pick; learned models chasing those games lose more elsewhere.

## 4. FINAL CHECK — seal

- Repo: https://github.com/egisiqotuje08/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-r0948
  (created at push time; code sha40 and kit-check result are recorded in
  the run report — transcripts are added by the coordinator).
- Compressed size: gzip-9 concat of the five repo text files is under
  r0748's 10,203 B (exact byte count in the run report); `main.py` 8,474 B.
- Determinism: verified byte-identical double runs (section 2).
- Gate verdict: dev 100/100, nested LOSO 0.7941 > 0.7733, quiet
  0.6159 > 0.5852, min fold 0.4693 — **gate pass**.

## 5. RECHECK r1348 — independent finisher pass (5 Dec 2026)

- Checker rerun from scratch on r0948 as found: dev 100/100, scores
  exactly as section 1, two runs byte-identical, 0.05–0.16 s per
  snapshot. No discrepancy.
- Quiet-week lever: launches aged <= 3 days project from staying
  power alone, rate = min(0.15, drift + 0.02·stay − 0.02), ignoring
  the noisy 3-day slope (p01's missed breakout g91975 has this
  shape). Nested LOSO (12 folds, margin × lever grid by inner LOSO,
  parsimony tie-breaks): baseline reproduced 0.7941 / quiet 0.6159 /
  min 0.4693; with lever **0.8061 / 0.6639 / 0.6131** — gate pass,
  adopted (inner choice in 11/12 folds; shipped in-sample mean
  0.8077, labelled in-sample). Stronger coefficients (0.035–0.05)
  collapsed quiet scores, rejected. Dev after: 100/100, p06
  .7709 → .7900, others unchanged.
- Golf: `main.py` 8,474 → 7,909 B; gzip-9 concat of the five text
  files 10,107 → 9,770 bytes (docs trimmed to offset this section).
  Parity pre/post golf byte-identical: 13 dev + 240 synthetic
  snapshots, 253/253.
- Edge cases re-verified (empty, no eligible, all-zero, missing
  fields, BOM, malformed JSON): exit 0, valid JSON; checker 13/13
  and determinism re-confirmed on the final file.
- Verdict: Submit ke-1 ready — dev 100/100, nested LOSO dominates
  r0948 on mean/quiet/min, size under r0748's 10,203 B.
