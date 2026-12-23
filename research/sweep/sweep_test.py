"""Prior-day liquidity sweep + CISD, rebuilt from one public channel post on LITE (23 Dec 2026).

Rules were fixed before the run. Long side (short side is the mirror image):
1. Sweep: a regular-hours 15-minute bar trades below the prior regular session's low before 14:00.
2. CISD level: open of the first candle in the latest run of falling clock-hour candles
   (pre-market included) that ends at or before the hour of the sweep.
3. Confirm: first clock-hour close above both the CISD level and the swept low, same day, by 15:00.
4. FVG: a bullish 15-minute gap (low[i] > high[i-2]) between the sweep and the confirmation.
5. Zone: the last falling 15-minute candle before the confirmation. Buy limit at its high,
   valid two hours. Cancelled if price trades below the sweep low first.
6. Stop: the sweep low. The channel's own stop and targets were not visible, so exits are ours:
   - r2: 2R target, stop, or the next session's close.  (primary, with FVG)
   - hold: stop, or the next session's close.
Stop is assumed first when stop and target share a bar. Cost 0.05% of price round trip.
Control: same symbol, clock time, side and risk %, on 20 random days without a signal.
Holdout: last 8 months. PASS needs dev 95% lower bound > 0 for both R and R over control,
and both averages > 0 in the holdout.
"""
import json
import os
import sys
import time
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import requests

OUT = Path(__file__).parent
CACHE = OUT / "cache"
SYMS = ("SPY QQQ IWM LITE COHR CIEN AAPL MSFT NVDA AMD AVGO MU TSLA META GOOGL AMZN NFLX COIN MSTR PLTR "
        "HOOD CRWV IREN SMCI ARM MRVL ORCL CRM SNOW CRWD PANW SHOP UBER BA CAT JPM LLY UNH XOM INTC").split()
COST, DRAWS, HOLD_DAYS = 0.0005, 20, 243
BUDGET = float(os.environ.get("BUDGET_MIN", "300")) * 60
T0 = time.time()


def fetch(sym, key):
    f = CACHE / f"{sym}.csv.gz"
    if f.exists():
        return pd.read_csv(f)
    end = date.today() - timedelta(days=1)
    cur, rows = end - timedelta(days=725), []
    while cur <= end:
        stop = min(cur + timedelta(days=65), end)
        for _ in range(8):
            if time.time() - T0 > BUDGET:
                return None
            try:
                r = requests.get(f"https://api.polygon.io/v2/aggs/ticker/{sym}/range/15/minute/{cur}/{stop}",
                                 params={"adjusted": "true", "sort": "asc", "limit": 50000, "apiKey": key}, timeout=60)
            except requests.RequestException:
                time.sleep(20)
                continue
            if r.status_code == 200:
                break
            if r.status_code != 429:
                print(sym, "status", r.status_code, flush=True)
                return None
            time.sleep(61)
        else:
            return None
        rows += r.json().get("results") or []
        cur = stop + timedelta(days=1)
        time.sleep(12.5)
    if not rows:
        return None
    df = pd.DataFrame(rows)[["t", "o", "h", "l", "c"]].drop_duplicates("t").sort_values("t")
    CACHE.mkdir(exist_ok=True)
    df.to_csv(f, index=False)
    print(sym, len(df), flush=True)
    return df


def prep(df):
    dt = pd.to_datetime(df["t"], unit="ms", utc=True).dt.tz_convert("America/New_York")
    d = df.assign(m=dt.dt.hour * 60 + dt.dt.minute, day=dt.dt.date)
    d = d[(d.m >= 240) & (d.m < 1200)].reset_index(drop=True)
    days = [g for _, g in d.groupby("day") if ((g.m >= 570) & (g.m < 960)).sum() >= 10]
    return [{k: g[k].to_numpy(float) for k in "ohlcm"} | {"day": g.day.iloc[0]} for g in days]


def flip(x):
    """Mirror prices so that one long-side routine covers both sides."""
    return {**x, "o": -x["o"], "h": -x["l"], "l": -x["h"], "c": -x["c"]}


def rth(x):
    return (x["m"] >= 570) & (x["m"] < 960)


def setup(x, pdl):
    """x: one (possibly mirrored) day. Returns the entry or None."""
    o, h, l, c, m = (x[k] for k in "ohlcm")
    r = rth(x)
    hit = np.flatnonzero(r & (m < 840) & (l < pdl))
    if not len(hit):
        return None
    s = hit[0]
    hr = m // 60
    H = [(q, o[hr == q][0], c[hr == q][-1]) for q in np.unique(hr)]
    past = [z for z in H if z[0] <= hr[s]]
    i = len(past) - 1
    if past[i][2] >= past[i][1]:       # the sweep hour itself recovered
        i -= 1
    while i >= 0 and past[i][2] >= past[i][1]:
        i -= 1
    if i < 0:
        return None
    while i > 0 and past[i - 1][2] < past[i - 1][1]:
        i -= 1
    cisd = past[i][1]
    conf = next((z[0] for z in H if z[0] >= hr[s] and z[0] < 15 and z[2] > max(cisd, pdl)), None)
    if conf is None:
        return None
    e = int(np.flatnonzero(hr == conf)[-1])
    low = l[s:e + 1][r[s:e + 1]].min()
    fvg = any(l[k] > h[k - 2] for k in range(max(s, 2), e + 1))
    red = [k for k in range(e + 1) if c[k] < o[k]]
    if not red:
        return None
    top = h[red[-1]]
    if top <= low:
        return None
    for k in range(e + 1, len(o)):
        if m[k] >= (conf + 1) * 60 + 120 or m[k] >= 930:
            return None
        if l[k] <= top:
            px = min(o[k], top)
            if px <= low:
                return None
            return {"k": k, "px": px, "stop": low, "fvg": fvg, "cisd": cisd, "conf": conf, "m": m[k]}
        if l[k] < low:
            return None
    return None


def trade(x, nxt, k, px, stop):
    """Returns R for both exits and the best move (%) up to the next close."""
    risk = abs(px - stop)
    seq = [(x, j) for j in range(k, len(x["o"])) if x["m"][j] < 960]
    seq += [(nxt, j) for j in np.flatnonzero(rth(nxt))]
    tgt, out, best = px + 2 * risk, {}, 0.0
    for n, (d, j) in enumerate(seq):
        if d["l"][j] <= stop:
            got = d["o"][j] if n and d["o"][j] < stop else stop
            out.setdefault("r2", got)
            out["hold"] = got
            break
        if n:
            best = max(best, d["h"][j] - px)
            if d["h"][j] >= tgt:
                out.setdefault("r2", max(tgt, d["o"][j]))
    last = seq[-1][0]["c"][seq[-1][1]]
    cost = COST * abs(px)
    return {e: (out.get(e, last) - px - cost) / risk for e in ("r2", "hold")} | {"best_pct": 100 * best / abs(px)}


def run_symbol(sym, days, rng):
    rows = []
    for side in (1, -1):
        D = days if side == 1 else [flip(x) for x in days]
        pdl = [x["l"][rth(x)].min() for x in D]
        got, taken = [], set()
        for i in range(1, len(D) - 1):
            s = setup(D[i], pdl[i - 1])
            if s:
                got.append((i, s))
                taken.add(i)
        free = [i for i in range(1, len(D) - 1) if i not in taken]
        for i, s in got:
            pct = abs(s["px"] - s["stop"]) / abs(s["px"])
            if pct < 0.001:            # stop too tight to be tradable
                continue
            ctl = []
            for j in rng.choice(free, min(DRAWS, len(free)), replace=False):
                w = np.flatnonzero(D[j]["m"] == s["m"])
                if len(w):
                    p = D[j]["o"][w[0]]
                    ctl.append(trade(D[j], D[j + 1], w[0], p, p - abs(p) * pct))
            t = trade(D[i], D[i + 1], s["k"], s["px"], s["stop"])
            rows.append({"sym": sym, "day": D[i]["day"], "side": "call" if side == 1 else "put", "time": int(s["m"]),
                         "entry": abs(s["px"]), "stop": abs(s["stop"]), "risk_pct": 100 * pct, "fvg": s["fvg"], **t,
                         **{f"x_{e}": t[e] - np.mean([q[e] for q in ctl]) for e in ("r2", "hold")},
                         "ctl_best": np.mean([q["best_pct"] for q in ctl])})
    return rows


def ci(t, col, rng):
    g = t.groupby("day")[col].agg(["sum", "count"]).to_numpy(float)
    ix = rng.integers(0, len(g), (4000, len(g)))
    return np.percentile(g[ix, 0].sum(1) / g[ix, 1].sum(1), [2.5, 97.5])


def report(t, info):
    rng = np.random.default_rng(7)
    cut = max(t.day) - timedelta(days=HOLD_DAYS)
    L = ["# Prior-day sweep + CISD", "", *info, f"Holdout starts {cut}.", "",
         "| Setup | Exit | Period | N | Win | Avg R | 95% | R over control | 95% |", "|---|---|---|---|---|---|---|---|---|"]
    ver, res = [], {}
    for name, a in (("full", t[t.fvg]), ("no FVG rule", t)):
        for e in ("r2", "hold"):
            z = {}
            for p, v in (("dev", a[a.day < cut]), ("holdout", a[a.day >= cut])):
                if len(v) < 5:
                    continue
                (l1, h1), (l2, h2) = ci(v, e, rng), ci(v, "x_" + e, rng)
                z[p] = q = dict(n=len(v), win=100 * (v[e] > 0).mean(), avg=v[e].mean(), lo=l1, hi=h1,
                                ex=v["x_" + e].mean(), exlo=l2, exhi=h2)
                L.append(f"| {name} | {e} | {p} | {q['n']} | {q['win']:.0f}% | {q['avg']:.3f} | {l1:.2f}..{h1:.2f} | "
                         f"{q['ex']:.3f} | {l2:.2f}..{h2:.2f} |")
            ok = len(z) == 2 and z["dev"]["lo"] > 0 and z["dev"]["exlo"] > 0 and z["holdout"]["avg"] > 0 and z["holdout"]["ex"] > 0
            ver.append(f"- {name}/{e}{' (primary)' if name == 'full' and e == 'r2' else ''}: {'PASS' if ok else 'FAIL'}")
            res[f"{name}/{e}"] = z
    a = t[t.fvg]
    L += ["", "## Full setup by side", ""]
    for s, v in a.groupby("side"):
        L.append(f"- {s}: {len(v)} trades, win {100 * (v.r2 > 0).mean():.0f}%, avg {v.r2.mean():.3f}R, over control {v.x_r2.mean():.3f}R")
    L += [f"- Median risk {a.risk_pct.median():.2f}% of price.",
          f"- Best move of 2.4% or more before stop/next close (as LITE did): {100 * (a.best_pct >= 2.4).mean():.0f}% of trades.",
          f"- Average best move {a.best_pct.mean():.2f}% against {a.ctl_best.mean():.2f}% for control.",
          "", "## By symbol (full, r2)", "", "| Symbol | N | Win | Avg R |", "|---|---|---|---|"]
    for s, v in a.groupby("sym"):
        L.append(f"| {s} | {len(v)} | {100 * (v.r2 > 0).mean():.0f}% | {v.r2.mean():.2f} |")
    L += ["", "## Verdicts", "", *ver, ""]
    (OUT / "results.md").write_text("\n".join(L))
    (OUT / "results.json").write_text(json.dumps(res, indent=1, default=float))
    t.round(4).to_csv(OUT / "trades.csv", index=False)
    print("\n".join(L))


def main():
    key = os.environ.get("POLYGON_API_KEY", "").strip()
    if not key:
        raise SystemExit("POLYGON_API_KEY is missing")
    rng, rows, used, miss = np.random.default_rng(42), [], 0, []
    for s in SYMS:
        df = fetch(s, key)
        if df is None:
            miss.append(s)
            continue
        used += 1
        rows += run_symbol(s, prep(df), rng)
    if not rows:
        raise SystemExit("no trades")
    report(pd.DataFrame(rows), [f"Run {date.today()}. Symbols with data: {used}. Missing: {', '.join(miss) or 'none'}.",
                                "The symbol list was chosen today, so it leans toward names that are popular now."])


if __name__ == "__main__":
    main()
