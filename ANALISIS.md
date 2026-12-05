# Undervisited Radar — analysis (run r0948)

Competition: `u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4`
("Undervisited Radar: Rank the Next Roblox Breakout"), $500 / 15 places,
1st $151. Free entry. Deadline 2026-12-06T20:00:00Z (7 Dec 2026 03:00 WIB).
Entry language: English. Builder session anchor: kit `init` printed
`makefun anchor 8b01c3c3e0a0ac5b88e80a4c21891ee6ce8303e7 round 34545542`
before the first authored write in this session.

## Brief and scoring, quoted from the kit

> "The program reads one snapshot of game records and writes a ranked list of
> at most 10 game ids: the games under 25,000 total visits it expects to pass
> 100,000 visits within the 30 days after the snapshot, the likeliest first."

> Score: "a pick at rank i (1 for the first) earns 1 / log2(i + 1) when it is a
> breakout and nothing when it is not. The score is the sum of what the picks
> earn, divided by the sum of 1 / log2(i + 1) over the ranks i from 1 to
> whichever is larger: the number of picks, or the number of breakouts (at
> most 10)."

> "When nothing broke out, an empty list scores 1 and any pick scores 0. When
> something broke out, an empty list scores 0."

> "Each entry runs once per test case: it reads the case from /input/<id>.in
> and writes its answer to /output/<id>.out within the case's time cap."
> "**Node.js 22 or Python 3.13.** ... main.ts at the repository root, run by
> Node.js 22, or main.py, run by Python 3.13."

Hidden final phase (17 tests, max 100): 15 breakout weeks worth 6 points each
(6 quiet with 2–4 breakouts, 3 normal with 4–8, 6 viral with 11–18), each
passed at a score bar of 0.2, 0.4 or 0.6 (five tests at each bar, each kind
spread evenly over the bars); 2 nothing weeks worth 5 points each, passed
only by an empty list.

Week kind shows in platform drift (viral up, normal flat, quiet down,
nothing weaker still), and each simulated week is kept only when its
breakout count lands in its kind's range — so kinds are conditioned on
count. Archetypes: new launches, steady growers, one-day spikes that
fade, fading launches, flat games, and a few flat games that rise only
after the snapshot (invisible in it). Staying power shows noisily in
favorites share and session length; names/ids/dates carry no signal.

Dev phase: 13 public examples — ex1 (7 daily counts, no creator, only score 1
passes, answer `{"ranked":["g114"]}`, 4 points) plus 12 practice snapshots
p01–p12 (3 quiet, 3 normal, 3 viral, 3 nothing; each 8 points, bar 0.4). The
kit reference carries each practice snapshot's `breakouts` and every game's
`outcomes` (visits at day 30) — rich training labels.

## Requirement mapping

| Requirement (kit) | Where satisfied |
| --- | --- |
| Read `/input/<id>.in`, write `/output/<id>.out` | `main.py` path resolution (argv override for local tests) |
| `main.py` at root, Python 3.13, stdlib only | imports `glob, json, math, os, sys` only |
| At most 10 unique eligible ids, JSON `{"ranked":[...]}` | pick policy caps k at 10 over sorted unique eligible games |
| Empty list valid; only pass on nothing weeks | policy includes the 5-point k=0 nothing-week payoff |
| 2 s/test, 1 CPU, 1024 MB, no network | O(games x 14) arithmetic, one read/write; <0.25 s locally |
| Two runs byte-identical | deterministic arithmetic, id tie-breaks, no randomness |
| Source text only | hand-written readable `main.py`, no binary/minified files |
| Counted files <= 1 MiB; tie-break compressed size | golfed code, target under r0748 (10,203 B gzip-9 concat) |
| MIT licence, wallet pinned at init | `LICENSE` + `.makefun/freshness.json` from kit init |
| strict_transcripts anchor before first write | anchor printed in this session first (see header) |

## Win strategy

Rank 1 = maximum hidden score (100) with the smallest compressed size
as tie-break; the score sums 17 independent bar tests, so three things
must hold at once:

1. **Per-game probability:** project each eligible game's 30-day total
   from a spike-cleaned robust log-linear trend, persistence driven by
   staying power, young-game priors, drift baseline from established
   games; probit link plus a late-riser mixture.
2. **Week-kind conditioning:** P(quiet/normal/viral/nothing) from
   drift, then logit-shift probabilities to sum to the kind-mixture
   expected breakout count (exploits the simulator's conditioning).
3. **Exact pick policy:** k ∈ 0..10 maximising expected hidden points
   under the exact rule (breakout week pays 2·(1[s≥0.2]+1[s≥0.4]+
   1[s≥0.6]), nothing week 5 for k=0), averaged over hit patterns and
   kind-conditional counts.

Model D (dev 100/100, reported nested LOSO mean 0.7733) is reproduced
exactly first. Levers are adopted only if nested LOSO (all tuning inside
the fold) beats it on mean, quiet mean, and worst fold at once
(QUAD-QC.md holds the lever table).

## 5W1H

- **What/Why:** rank ≤10 eligible games likeliest to pass 100,000
  visits in 30 days (empty on nothing weeks); highest hidden score
  wins, ties break on compressed size.
- **Who:** entrant mamulokan (GitHub egisiqotuje08); coordinator
  bundles transcripts and submits.
- **When/Where:** built 5 Dec 2026; closes 7 Dec 2026 03:00 WIB;
  graded in the make.fun sandbox (1 CPU, 1024 MB, no network).
- **How:** reproduce Model D, checker parity on 13 dev examples,
  levers under nested LOSO, golf, Quad QC, push. No submission here.

## Gate evidence plan

Dev parity via the official checker (13 examples, target 100/100), nested
LOSO per kind for Model D and every lever, gzip-9 size vs r0748's
10,203 B, byte-identical double runs, edge cases, kit check at the pushed
commit — results and verdict in `QUAD-QC.md`.
