"""Undervisited Radar: rank games under 25,000 visits likeliest to pass
100,000 in 30 days. Robust trend, staying-power persistence, week-kind
conditioning, exact pick policy. Stdlib only. See QUAD-QC.md."""
import glob
import json
import os
import sys
from math import erf, exp, log, log2, sqrt
MAXV = 25000
DISC = [1.0 / log2(i + 2) for i in range(10)]
DSUM = [0.0]
for _d in DISC:
    DSUM.append(DSUM[-1] + _d)
KINDS = [((2, 4), 2.58), ((4, 8), 5.59), ((11, 18), 13.97), ((0, 0), 0.0)]
def sig(x):
    return 0.0 if x < -60 else 1.0 if x > 60 else 1.0 / (1.0 + exp(-x))
def phi(x):
    return 0.5 * (1.0 + erf(x / sqrt(2.0)))
def med(vals):
    if not vals:
        return 0.0
    s = sorted(vals)
    m = len(s) // 2
    return s[m] if len(s) % 2 else 0.5 * (s[m - 1] + s[m])
def num(game, key):
    v = game.get(key)
    return float(v) if isinstance(v, (int, float)) else 0.0
def fit(pts):
    n = len(pts)
    if n == 0:
        return 0.0, 0.0
    if n == 1:
        return pts[0][1], 0.0
    sx = sum(p[0] for p in pts)
    sy = sum(p[1] for p in pts)
    sxx = sum(p[0] * p[0] for p in pts)
    sxy = sum(p[0] * p[1] for p in pts)
    den = n * sxx - sx * sx
    if den == 0:
        return sy / n, 0.0
    b = (n * sxy - sx * sy) / den
    return (sy - b * sx) / n, b
def trend(daily):
    # Spike-cleaned log-linear trend: spike days (>3x previous nonzero,
    # then >1.8x pre-spike median) excluded, one 0.6-log trim.
    nz = [(i, float(v)) for i, v in enumerate(daily) if v and v > 0]
    if not nz:
        return 0.0, 0.0, 0, 0.0
    excl, seen, prev, base, spike = set(), [], None, None, False
    for i, v in nz:
        if spike:
            if v > 1.8 * base:
                excl.add(i)
                prev = v
                continue
            spike = False
        if prev is not None and v > 3.0 * prev:
            base = med(seen) if seen else prev
            spike = True
            excl.add(i)
        else:
            seen.append(v)
        prev = v
    pts = [(float(i), log(v)) for i, v in nz if i not in excl]
    if not pts:
        pts = [(float(i), log(v)) for i, v in nz]
    a, b = fit(pts)
    kept = [p for p in pts if abs(p[1] - (a + b * p[0])) <= 0.6]
    if kept and len(kept) < len(pts):
        pts = kept
        a, b = fit(pts)
    n = len(pts)
    level = exp(a + b * (len(daily) - 1))
    return level, b * n / (n + 2.86), n, b
def stay(game):
    visits = num(game, "visits")
    share = num(game, "favorites") / visits if visits > 0 else 0.0
    return (share - 0.05) / 0.03 + 0.164 * (num(game, "avg_session_min") - 13.0)
def breakout_p(game, drift):
    daily = game.get("daily_visits") or []
    visits = num(game, "visits")
    age = game.get("days_since_release")
    age = float(age) if isinstance(age, (int, float)) else float(len(daily))
    level, slope, _n, _raw = trend(daily)
    s = stay(game)
    tau = min(120.0, max(1.5, 45.0 * exp(0.651 * s)))
    rate = slope
    if age <= 3:
        # A launch's first three days are mostly launch-day noise: the
        # fitted slope says little, so project from staying power alone
        # (nested LOSO r1348: mean 0.8061, quiet 0.6639, min 0.6131).
        rate = min(0.15, drift + 0.02 * s - 0.02)
    elif age <= 5:
        w = age / 10.0
        rate = max(w * slope + (1 - w) * (0.015 * s + drift),
                   drift + 0.0208 * s - 0.0187)
    if age <= 5:
        nz = [float(v) for v in daily if v and v > 0]
        if nz:
            level = max(level, 0.655 * sum(nz) / len(nz))
    total, cum = visits, 0.0
    for t in range(1, 31):
        cum += drift + (rate - drift) * exp(-(t - 0.5) / tau)
        total += level * exp(cum)
    sigma = 0.668 + (0.106 if age <= 5 else 0.0)
    p = phi((log(total / 100000.0) - 0.487) / sigma) if total > 0 else 0.0
    late = sig(-6.0 + 0.5 * (s + 0.7 * log(max(level, 1e-9) / 300.0)
                             + 15.2 * drift))
    return p + (1.0 - p) * late
def drift_of(games):
    slopes = []
    for g in games:
        if num(g, "visits") >= MAXV:
            _l, _s, n, raw = trend(g.get("daily_visits") or [])
            if n >= 2:
                slopes.append(raw)
    return med(slopes)
def kind_probs(drift, best_raw):
    p_nothing = sig((-0.0180 - drift) / 0.0025)
    if best_raw < 0.10:
        p_nothing = max(p_nothing, 1.0 - best_raw / 0.10 * (1.0 - p_nothing))
    p_viral = sig((drift - 0.012) / 0.003)
    rest = max(0.0, 1.0 - p_nothing - p_viral)
    share_normal = sig((drift + 0.001) / 0.003)
    return [rest * (1 - share_normal), rest * share_normal, p_viral, p_nothing]
def condition(probs, target):
    if not probs:
        return []
    target = min(max(target, 0.0), float(len(probs)))
    logits = [log(q / (1 - q)) for q in
              (min(max(p, 1e-12), 1 - 1e-12) for p in probs)]
    lo, hi = -40.0, 40.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if sum(sig(x + mid) for x in logits) < target:
            lo = mid
        else:
            hi = mid
    shift = 0.5 * (lo + hi)
    return [sig(x + shift) for x in logits]
def exp_points(k, probs, kp):
    total = 0.0
    for ki, ((lo, hi), _e) in enumerate(KINDS):
        pk = kp[ki]
        if pk <= 0:
            continue
        if ki == 3:
            total += pk * (5.0 if k == 0 else 0.0)
            continue
        if k == 0:
            continue
        kind_val = 0.0
        for mask in range(1 << k):
            pp, gain, hits = 1.0, 0.0, 0
            for i in range(k):
                if mask & (1 << i):
                    pp *= probs[i]
                    gain += DISC[i]
                    hits += 1
                else:
                    pp *= 1.0 - probs[i]
            if pp <= 0:
                continue
            cnt = 0.0
            for tc in range(lo, hi + 1):
                n = max(k, min(max(tc, hits), 10))
                score = gain / DSUM[n]
                cnt += 2.0 * ((score >= 0.2) + (score >= 0.4) + (score >= 0.6))
            kind_val += pp * cnt / (hi - lo + 1)
        total += pk * kind_val
    return total
def choose_k(probs, kp):
    # Smallest k within 0.2*P(quiet) of the best expected points.
    vals = [exp_points(k, probs, kp) for k in range(min(10, len(probs)) + 1)]
    best = max(vals)
    margin = 0.2 * kp[0]
    for k, v in enumerate(vals):
        if v >= best - margin:
            return k
    return 0
def solve(snap):
    games = snap.get("games") or []
    drift = drift_of(games)
    elig = [(str(g.get("id")), breakout_p(g, drift))
            for g in games if num(g, "visits") < MAXV]
    if not elig:
        return []
    kp = kind_probs(drift, max(p for _i, p in elig))
    cond = condition([p for _i, p in elig],
                     sum(kp[i] * KINDS[i][1] for i in range(4)))
    ranked = sorted(zip([i for i, _p in elig], cond),
                    key=lambda x: (-x[1], x[0]))
    k = choose_k([p for _i, p in ranked], kp)
    return [i for i, _p in ranked[:k]]
def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    elif len(argv) == 2:
        stem = os.path.splitext(os.path.basename(argv[1]))[0]
        in_path, out_path = argv[1], os.path.join("/output", stem + ".out")
    else:
        found = sorted(glob.glob("/input/*.in"))
        if not found:
            return 0
        stem = os.path.splitext(os.path.basename(found[0]))[0]
        in_path, out_path = found[0], os.path.join("/output", stem + ".out")
    ranked = []
    try:
        with open(in_path, "rb") as fh:
            ranked = solve(json.loads(fh.read().decode("utf-8-sig")))
    except Exception:
        ranked = []
    folder = os.path.dirname(out_path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"ranked": ranked}, separators=(",", ":")) + "\n")
    return 0
if __name__ == "__main__":
    sys.exit(main(sys.argv))
