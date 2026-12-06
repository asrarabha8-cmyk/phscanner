"""Selling SPY put credit spreads (variance risk premium). Rules fixed before the run.

Trade: every week, at Monday's close (first trading day of the week), sell a put spread on SPY
that expires on that week's Friday (last trading day of the week).
- Short strike: SPY close x (1 - z x sigma x sqrt(days/252)), rounded down to a whole dollar;
  sigma = 20-day realized volatility of SPY (annualized). Main z = 1.28 (about a 10-delta put),
  second version z = 1.0. Long strike = short strike - 5.
- Prices: daily closing prices of each option (Polygon option day bars).
  Entry credit = short close - long close. No bar for either leg on the entry day = no trade.
- Management, checked at each daily close before expiry: close the spread when its value is
  <= 50% of the credit (profit) or >= 3 x the credit (loss = 2 x the credit).
  Otherwise hold to expiry and settle on SPY's close. Also reported: hold to expiry, no management.
- Costs: 0.02 slippage per leg per side, 0.65 commission per leg per side (no exit cost when
  the spread expires worthless).
- Filter version: trade only when SPY's entry close is above its 200-day average.
Verdict: per-trade P&L, development low 95% > 0, both halves positive, positive holdout
(the last 6 months). Worst trade and max drawdown are reported for every version.
"""
import json
import math
import os
import time
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import requests

OUT = Path(__file__).parent
BASE = "https://api.polygon.io"
START = date(2024, 12, 16)
ZS = (1.28, 1.0)
WIDTH, SLIP, COMM = 5, 0.02, 0.65
SLEEP, BUDGET_MIN = 12.5, 330
CACHE = OUT / "cache.json"
Z95 = 1.96


def get(session, url, params):
    for _ in range(6):
        try:
            r = session.get(url, params=params, timeout=60)
            if r.status_code == 429:
                time.sleep(30)
                continue
            return r.status_code, r.json()
        except Exception:
            time.sleep(10)
    return 0, {}


def spy_daily(session, key):
    code, j = get(session, f"{BASE}/v2/aggs/ticker/SPY/range/1/day/{START - timedelta(days=420)}/{date.today()}",
                  {"adjusted": "true", "limit": 50000, "apiKey": key})
    df = pd.DataFrame(j["results"])
    df["day"] = pd.to_datetime(df["t"], unit="ms").dt.date
    df = df[["day", "c"]].set_index("day")
    df["ma200"] = df["c"].rolling(200).mean()
    df["sig"] = np.log(df["c"]).diff().rolling(20).std() * math.sqrt(252)
    return df


def plan(spy):
    days = [d for d in spy.index if d >= START]
    weeks = {}
    for d in days:
        weeks.setdefault(d.isocalendar()[:2], []).append(d)
    trades = []
    for wk in sorted(weeks):
        ds = sorted(weeks[wk])
        if len(ds) < 3 or ds[-1] >= date.today():
            continue
        entry, exp = ds[0], ds[-1]
        s, sig = spy.at[entry, "c"], spy.at[entry, "sig"]
        n = len(ds) - 1
        for z in ZS:
            k = int(math.floor(s * (1 - z * sig * math.sqrt(n / 252))))
            trades.append({"entry": entry, "exp": exp, "z": z, "k": k, "kl": k - WIDTH, "spy": s,
                           "above200": bool(s > spy.at[entry, "ma200"]), "days": ds})
    return trades


def tk(exp, k):
    return f"O:SPY{exp:%y%m%d}P{k * 1000:08d}"


def fetch(trades, key):
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    need = sorted({f"{tk(t['exp'], k)}|{t['entry']}|{t['exp']}" for t in trades for k in (t["k"], t["kl"])})
    session, t0, codes = requests.Session(), time.time(), {}
    for ck in need:
        if ck in cache:
            continue
        if time.time() - t0 > BUDGET_MIN * 60:
            break
        ticker, a, b = ck.split("|")
        code, j = get(session, f"{BASE}/v2/aggs/ticker/{ticker}/range/1/day/{a}/{b}",
                      {"adjusted": "true", "apiKey": key})
        codes[code] = codes.get(code, 0) + 1
        if code == 200:
            cache[ck] = {str(pd.to_datetime(r["t"], unit="ms").date()): r["c"] for r in j.get("results") or []}
            CACHE.write_text(json.dumps(cache))
        time.sleep(SLEEP)
    print("fetch status codes:", codes, "cached:", len(cache), "needed:", len(need))
    return cache


def simulate(t, cache, spy, manage):
    a = cache.get(f"{tk(t['exp'], t['k'])}|{t['entry']}|{t['exp']}")
    b = cache.get(f"{tk(t['exp'], t['kl'])}|{t['entry']}|{t['exp']}")
    e = str(t["entry"])
    if a is None or b is None or e not in a or e not in b:
        return None
    credit = a[e] - b[e]
    if credit <= 0.05:
        return None
    cost_in = 2 * (SLIP + COMM / 100)
    ps, pl = a[e], b[e]
    for d in t["days"][1:-1]:
        ps, pl = a.get(str(d), ps), b.get(str(d), pl)
        v = max(ps - pl, 0.0)
        if manage and (v <= 0.5 * credit or v >= 3 * credit):
            return {"pnl": 100 * (credit - v - cost_in - 2 * (SLIP + COMM / 100)), "credit": credit, "exit": "managed"}
    s = spy.at[t["exp"], "c"]
    v = max(t["k"] - s, 0) - max(t["kl"] - s, 0)
    out = 0 if v == 0 else 2 * (SLIP + COMM / 100)
    return {"pnl": 100 * (credit - v - cost_in - out), "credit": credit, "exit": "expiry"}


def stats(x):
    x = pd.Series(x, dtype=float)
    if len(x) < 2:
        return {"n": len(x)}
    se = x.std(ddof=1) / math.sqrt(len(x))
    eq = x.cumsum()
    return {"n": len(x), "avg": round(x.mean(), 2), "low95": round(x.mean() - Z95 * se, 2), "win": round(100 * (x > 0).mean()),
            "worst": round(x.min(), 0), "total": round(x.sum(), 0), "maxdd": round((eq.cummax() - eq).max(), 0)}


def main():
    key = os.environ["POLYGON_API_KEY"].strip()
    session = requests.Session()
    spy = spy_daily(session, key)
    trades = plan(spy)
    cache = fetch(trades, key)
    if os.getenv("MODE") == "fetch":
        return
    cut = date.today() - timedelta(days=182)
    rows = []
    for t in trades:
        for manage in (True, False):
            r = simulate(t, cache, spy, manage)
            if r:
                rows.append({"entry": t["entry"], "z": t["z"], "manage": manage, "above200": t["above200"],
                             "k": t["k"], "spy": t["spy"], **r})
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "trades.csv", index=False)
    lines = ["# SPY weekly put credit spreads", "", f"Run date: {date.today()}. Holdout from {cut}. Rules fixed before the run.",
             f"Planned weeks: {len(trades) // len(ZS)}. P&L in dollars per spread (100 shares), after costs.", "",
             "| Version | Part | Trades | Avg | Low 95% | Win % | Worst | Total | Max DD |", "|---|---|---|---|---|---|---|---|---|"]
    summary = {}
    for z in ZS:
        for manage in (True, False):
            for filt in (False, True):
                x = df[(df["z"] == z) & (df["manage"] == manage)]
                if filt:
                    x = x[x["above200"]]
                name = f"z={z}, {'managed' if manage else 'to expiry'}{', SPY>MA200' if filt else ''}"
                dev, ho = x[x["entry"] < cut], x[x["entry"] >= cut]
                sd, sh = stats(dev["pnl"]), stats(ho["pnl"])
                for part, s in (("development", sd), ("holdout", sh)):
                    if s["n"] >= 2:
                        lines.append(f"| {name} | {part} | {s['n']} | {s['avg']} | {s['low95']} | {s['win']} | {s['worst']} | {s['total']} | {s['maxdd']} |")
                hf = len(dev) // 2
                h1, h2 = dev["pnl"].iloc[:hf].mean(), dev["pnl"].iloc[hf:].mean()
                ok = bool(sd.get("low95", -1) > 0 and h1 > 0 and h2 > 0 and sh.get("avg", -1) > 0)
                summary[name] = {"dev": sd, "holdout": sh, "half1": round(h1, 2), "half2": round(h2, 2), "passed": ok}
    lines += ["", "| Version | Half 1 | Half 2 | Verdict |", "|---|---|---|---|"]
    lines += [f"| {k} | {v['half1']} | {v['half2']} | {'PASS' if v['passed'] else 'FAIL'} |" for k, v in summary.items()]
    worst = df[(df["z"] == ZS[0]) & df["manage"]].nsmallest(5, "pnl")
    lines += ["", "Worst main-version trades: " + ", ".join(f"{r.entry} {r.pnl:.0f}$" for r in worst.itertuples())]
    lines.append(f"Missing (no entry bar or credit <= 0.05): {len(trades) * 2 - len(df)} of {len(trades) * 2}")
    (OUT / "results.md").write_text("\n".join(lines))
    (OUT / "results.json").write_text(json.dumps(summary, indent=2, default=str))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
