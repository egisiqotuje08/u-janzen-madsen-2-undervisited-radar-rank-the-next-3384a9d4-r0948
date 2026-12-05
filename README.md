# Undervisited Radar: Rank the Next Roblox Breakout

[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/egisiqotuje08/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-r0948/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/egisiqotuje08/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-r0948/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

A forecaster that reads one snapshot of game records and ranks the games
under 25,000 visits most likely to pass 100,000 visits within 30 days,
likeliest first, in a list of at most 10 — or an empty list when the week
looks like one where nothing breaks out.

## Approach

1. **Robust trend per game.** A spike-cleaned log-linear fit over the daily
   visits (a day above 3x the previous nonzero day opens a spike region that
   is excluded while it stays above 1.8x the pre-spike median), one
   0.6-log trimming pass, slope shrunk by `n/(n+2.86)`.
2. **Staying power and persistence.** Favorites share and session length
   give a staying-power score; growth persistence `tau` grows with it, so
   sticky games keep growing and one-day spikes fade. Launches aged
   <= 3 days project from staying power alone (their first slope is
   launch-day noise); ages 4–5 blend it with the fitted slope.
3. **30-day projection.** Daily growth starts at the game's own rate and
   decays toward the platform drift — the median robust slope of the
   snapshot's established games — with time constant `tau`. The projected
   total becomes a breakout probability through a probit link plus a small
   late-riser mixture.
4. **Week kind and conditioning.** Platform drift gives a posterior over
   quiet / normal / viral / nothing weeks; the probabilities are
   logit-shifted so they sum to the kind-mixture expected breakout count,
   matching how each simulated week is conditioned on its breakout count.
5. **Exact pick policy.** `k` in 0..10 maximises expected hidden points
   under the exact scoring rule (discounts, 0.2/0.4/0.6 bars, 5 points
   for an empty nothing-week list), with a small parsimony margin in
   quiet weeks (nested-LOSO validated; see `QUAD-QC.md`).

## Run

The entry is `main.py` (Python 3.13, standard library only). For each test
it reads `/input/<id>.in` and writes `{"ranked": [...]}` to
`/output/<id>.out`. Locally:

```sh
python3 main.py input.in output.out
```

Deterministic, no network, well under the 2-second cap. See `ANALISIS.md`
for the brief mapping and `QUAD-QC.md` for the verification record.
