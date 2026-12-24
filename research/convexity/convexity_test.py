"""Convexity Sniper on SPY with real option prices: near strike, cheap far strike, swing.

Rules were fixed before the run. A first run used regular hours only and is kept as results_rth_only.md;
only that input was corrected, no rule, arm, exit or pass condition changed.
Signal: the ConvexitySniper rules on 5-minute SPY bars, signal at bar close. Indicators use
extended hours, as the live alerts do (18 of 20 real alerts matched; regular hours only: 5 of 20),
first signal per direction per day. Two sets: "authorized" (extension <= 0.45 ATR) and
"momentum" (authorized or NO CHASE).
Arms, all bought at the option's first 5-minute open within 10 minutes of the signal:
- near:  next-day expiry, the strike the indicator suggests (1.2 ATR away, 5-dollar steps).
- cheap: next-day expiry, a strike priced 0.05 to 0.35 (aim 0.20), as the site demands.
- swing: about 21 days to expiry, a strike priced 1.00 to 2.00 (aim 1.50).
- swing_atm: same expiry, at the money. Shows whether the signal or the contract matters.
Exits:
- near/cheap ladder: 50% at 2x, 30% at 4x, 20% at 10x, the rest at expiry value.
- near/cheap hold: expiry value.
- swing managed: +100% target, -50% stop on a 5-minute close, else day 10 close.
- swing hold: day 10 close.
Costs: 0.01 plus 1% of price per side (0.02 plus 1% for swing), 0.65 commission per side.
Development runs to 2026-04-30; the test period starts 2026-05-01.
PASS needs a positive 95% lower bound in development and a positive average in test.
"""
import json
import math
import os
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import requests

OUT = Path(__file__).parent
sys.path.insert(0, str(OUT.parent / "noise_band"))
import backtest as bt  # noqa: E402

TEST_START = date(2026, 5, 1)
COMM = 0.0065                       # per share, per side
SLEEP = 12.5
BUDGET = float(os.environ.get("BUDGET_MIN", "320")) * 60
CACHE = OUT / "cache.json"
CHEAP, SWING = (0.05, 0.35, 0.20), (1.00, 2.00, 1.50)
LADDER = ((2, .5), (4, .3), (10, .2))
NY = "America/New_York"


# ── Signals ────────────────────────────────────────────────────────────────
def ema(s, n):
    return s.ewm(span=n, adjust=False).mean()


def rma(s, n):
    return s.ewm(alpha=1 / n, adjust=False).mean()


def vwap(b):
    tp = (b["high"] + b["low"] + b["close"]) / 3
    return (tp * b["volume"]).groupby(b["day"]).cumsum() / b["volume"].groupby(b["day"]).cumsum()


def signals(b):
    """b: 5-minute bars, extended hours included, with dt, open..volume, mins, day."""
    b = b.reset_index(drop=True).copy()
    c = b["close"]
    e9, e15, vw = ema(c, 9), ema(c, 15), vwap(b)
    prev = c.shift(1)
    tr = pd.concat([b["high"] - b["low"], (b["high"] - prev).abs(), (b["low"] - prev).abs()], axis=1).max(axis=1)
    atr = rma(tr, 14)
    ch = c.diff().fillna(0)
    up, dn = rma(ch.clip(lower=0), 14), rma(-ch.clip(upper=0), 14)
    rsi = 100 * up / (up + dn)
    rvol = b["volume"] / b["volume"].rolling(20).mean()
    body = (c - b["open"]).abs() / atr
    hb, lb = b["high"].rolling(10).max().shift(1), b["low"].rolling(10).min().shift(1)

    # last completed 15-minute bar, as a realtime alert sees it
    key = b["day"].astype(str) + "_" + (b["mins"] // 15).astype(str)
    gid = (key != key.shift()).cumsum() - 1
    h = b.groupby(gid).agg(day=("day", "first"), high=("high", "max"), low=("low", "min"),
                           close=("close", "last"), volume=("volume", "sum"))
    h9, h15, h48, hv, hc = ema(h["close"], 9), ema(h["close"], 15), ema(h["close"], 48), vwap(h), h["close"]
    bull = ((hc > hv) & (h9 > h15) & (h15 >= h48)).shift(1, fill_value=False)
    bear = ((hc < hv) & (h9 < h15) & (h15 <= h48)).shift(1, fill_value=False)
    bull, bear = gid.map(bull), gid.map(bear)

    sess = b["mins"].between(575, 925)
    mom = (rvol >= 1.3) & (body >= 0.7)
    lo = sess & bull & (c > hb) & (c > vw) & (e9 > e15) & (rsi > 52) & mom
    sh = sess & bear & (c < lb) & (c < vw) & (e9 < e15) & (rsi < 48) & mom
    ext = np.where(lo, (c - np.maximum(e9, hb)) / atr, (np.minimum(e9, lb) - c) / atr)
    out = b.loc[lo | sh, ["dt", "day", "mins", "close"]].copy()
    out["dir"] = np.where(lo[lo | sh], 1, -1)
    out["atr"], out["ext"] = atr[lo | sh], ext[lo | sh]
    out["auth"] = out["ext"] <= 0.45
    out["at"] = out["dt"] + pd.Timedelta(minutes=5)
    return out[out.index > 300].reset_index(drop=True)


def pick(sig):
    a = sig[sig["auth"]].groupby(["day", "dir"]).head(1)
    m = sig.groupby(["day", "dir"]).head(1)
    s = pd.concat([a.assign(set_a=True), m.assign(set_m=True)])
    s = s.groupby("at", as_index=False).agg({"day": "first", "close": "first", "dir": "first", "atr": "first",
                                             "ext": "first", "auth": "first",
                                             "set_a": lambda x: bool(x.eq(True).any()),
                                             "set_m": lambda x: bool(x.eq(True).any())})
    return s.sort_values(["set_a", "at"], ascending=[False, True]).reset_index(drop=True)


# ── Option maths and data ──────────────────────────────────────────────────
def ncdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def bs(s, k, t, v, d):
    if t <= 0 or v <= 0:
        return max(0.0, d * (s - k))
    sd = v * math.sqrt(t)
    a = (math.log(s / k) + sd * sd / 2) / sd
    return d * (s * ncdf(d * a) - k * ncdf(d * (a - sd)))


def implied(p, s, k, t, d):
    lo, hi = 0.01, 3.0
    if p <= max(0.0, d * (s - k)) + 1e-4:
        return None
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if bs(s, k, t, m, d) < p else (lo, m)
    return (lo + hi) / 2


def strike_for(target, s, t, v, d):
    k0 = round(s)
    ks = [k0 + d * i for i in range(0, 160)]
    return min(ks, key=lambda k: abs(math.log(max(bs(s, k, t, v, d), 1e-6) / target)))


def ticker(exp, d, k):
    return f"O:SPY{exp:%y%m%d}{'C' if d == 1 else 'P'}{int(k) * 1000:08d}"


class Store:
    def __init__(self, key):
        self.key, self.t0, self.new, self.codes = key, time.time(), 0, {}
        self.data = json.loads(CACHE.read_text()) if CACHE.exists() else {}
        self.http = requests.Session()

    def save(self):
        CACHE.write_text(json.dumps(self.data, separators=(",", ":")))

    def bars(self, tk, start, end):
        """5-minute bars [epoch, open, high, low, close], or None when not fetched."""
        ck = f"{tk}|{start}|{end}"
        if ck in self.data:
            return self.data[ck]
        if not self.key or time.time() - self.t0 > BUDGET:
            return None
        url = f"{bt.BASE}/v2/aggs/ticker/{tk}/range/5/minute/{start}/{end}"
        resp = None
        for _ in range(6):
            try:
                resp = self.http.get(url, params={"adjusted": "false", "limit": 50000, "sort": "asc",
                                                  "apiKey": self.key}, timeout=60)
            except requests.RequestException:
                time.sleep(20)
                continue
            if resp.status_code != 429:
                break
            time.sleep(61)
        code = resp.status_code if resp is not None else 0
        self.codes[code] = self.codes.get(code, 0) + 1
        if code != 200:
            return None
        self.data[ck] = [[x["t"] // 1000, x["o"], x["h"], x["l"], x["c"]] for x in resp.json().get("results") or []]
        self.new += 1
        if self.new % 25 == 0:
            self.save()
            print(f"fetched {self.new} {self.codes}", flush=True)
        time.sleep(SLEEP)
        return self.data[ck]


def entry_of(bars, at):
    for i, x in enumerate(bars):
        if at <= x[0] <= at + 600:
            return i, x[1]
        if x[0] > at + 600:
            break
    return None, None


def find(store, row, exp, t, band, iv, end=None):
    """Fetch strikes until one is priced inside band. Returns (strike, bars, i, price) or a reason."""
    seen, at, d = set(), int(row["at"].timestamp()), row["dir"]
    for _ in range(4):
        k = strike_for(band[2], row["close"], t, iv, d)
        while k in seen:
            k += d
        seen.add(k)
        b = store.bars(ticker(exp, d, k), row["day"], end or exp)
        if b is None:
            return "missing"
        i, p = entry_of(b, at)
        if p is None:
            iv *= 0.93          # no trade there: move closer to the money
            continue
        if band[0] <= p <= band[1]:
            return k, b, i, p
        iv = implied(p, row["close"], k, t, d) or iv * 0.9
    return "no contract in price band"


# ── Trades ─────────────────────────────────────────────────────────────────
def sell(p, tick):
    return max(p - tick - 0.01 * p, 0.0)


def near_trade(b, i, p, final):
    cost = p + 0.01 + 0.01 * p
    left, got, mx = 1.0, 0.0, 0.0
    todo = list(LADDER)
    for x in b[i + 1:]:
        mx = max(mx, x[2] / cost)
        while todo and x[2] >= todo[0][0] * cost + 0.01:
            m, q = todo.pop(0)
            got, left = got + q * (m * cost - COMM), left - q
    end = sell(final, 0.01)
    end = end - COMM if end > COMM else 0.0
    base = cost + COMM
    return {"ladder": (got + left * end) / base - 1, "hold": end / base - 1, "max_mult": mx}


def swing_trade(b, i, p, stop_at):
    cost = p + 0.02 + 0.01 * p
    base, path = cost + COMM, [x for x in b[i + 1:] if x[0] < stop_at]
    if not path:
        return None
    last = sell(path[-1][4], 0.02) - COMM
    man, mx = None, 0.0
    for x in path:
        mx = max(mx, x[2] / cost)
        if man is None and x[4] <= 0.5 * cost:
            man = sell(x[4], 0.02) - COMM
        if man is None and x[2] >= 2 * cost + 0.01:
            man = 2 * cost - COMM
    return {"managed": (last if man is None else man) / base - 1, "hold": last / base - 1, "max_mult": mx}


def run(sig, bars, store):
    days = sorted(bars["day"].unique())
    pos = {d: i for i, d in enumerate(days)}
    close = bars.groupby("day")["close"].last()
    hi, lo = bars.groupby("day")["high"].max(), bars.groupby("day")["low"].min()
    rows, notes = [], {}

    def note(arm, why):
        notes.setdefault(arm, {}).setdefault(why, 0)
        notes[arm][why] += 1

    for r in sig.to_dict("records"):
        j, d, at = pos[r["day"]], r["dir"], int(r["at"].timestamp())
        if j + 1 >= len(days):
            continue
        base = {k: r[k] for k in ("day", "at", "dir", "close", "ext", "set_a", "set_m")}
        exp = days[j + 1]
        mins_left = 960 - (r["at"].hour * 60 + r["at"].minute)
        t1 = (mins_left / 390 + 1) / 252
        fin = float(close[exp])
        step = r["atr"] * 1.2
        kn = (math.ceil((r["close"] + step) / 5) if d == 1 else math.floor((r["close"] - step) / 5)) * 5
        b = store.bars(ticker(exp, d, kn), r["day"], exp)
        iv = 0.16
        if b is None:
            note("near", "missing")
        else:
            i, p = entry_of(b, at)
            if p is None:
                note("near", "no trade at entry")
            else:
                iv = implied(p, r["close"], kn, t1, d) or iv
                rows.append({**base, "arm": "near", "strike": kn, "price": p, "in_band": CHEAP[0] <= p <= CHEAP[1],
                             **near_trade(b, i, p, max(0.0, d * (fin - kn)))})
        got = find(store, r, exp, t1, CHEAP, iv * 1.05)
        if isinstance(got, str):
            note("cheap", got)
        else:
            k, b, i, p = got
            rows.append({**base, "arm": "cheap", "strike": k, "price": p, "in_band": True,
                         "touched": bool((hi[exp] >= k) if d == 1 else (lo[exp] <= k)),
                         **near_trade(b, i, p, max(0.0, d * (fin - k)))})

        if j + 10 >= len(days):
            continue
        friday = r["day"] + timedelta(days=21)
        friday += timedelta(days=(4 - friday.weekday() + 3) % 7 - 3)
        if friday <= days[-1]:
            friday = max(x for x in days if x <= friday)
        tdays = (friday - r["day"]).days * 252 / 365
        stop_at = int(pd.Timestamp(datetime.combine(days[j + 10], datetime.min.time()), tz=NY).timestamp()) + 16 * 3600
        end = days[j + 10]
        ka = round(r["close"])
        b = store.bars(ticker(friday, d, ka), r["day"], end)
        ivs = 0.17
        for arm in ("swing_atm", "swing"):
            if arm == "swing_atm":
                if b is None:
                    note(arm, "missing")
                    continue
                i, p = entry_of(b, at)
                if p is None:
                    note(arm, "no trade at entry")
                    continue
                ivs, k, bb = implied(p, r["close"], ka, tdays / 252, d) or ivs, ka, b
            else:
                got = find(store, r, friday, tdays / 252, SWING, ivs, end)
                if isinstance(got, str):
                    note(arm, got)
                    continue
                k, bb, i, p = got
            tr = swing_trade(bb, i, p, stop_at)
            if tr is None:
                note(arm, "no later trade")
                continue
            rows.append({**base, "arm": arm, "strike": k, "price": p, "in_band": None, **tr})
    return pd.DataFrame(rows), notes


# ── Report ─────────────────────────────────────────────────────────────────
def metric(t, col, rng):
    if t.empty:
        return None
    x = t[col].to_numpy()
    by = [g[col].to_numpy() for _, g in t.groupby("day")]
    if len(by) > 1:
        s, n = np.array([v.sum() for v in by]), np.array([len(v) for v in by])
        ix = rng.integers(0, len(by), (4000, len(by)))
        m = s[ix].sum(1) / n[ix].sum(1)
        lo, hi = np.percentile(m, [2.5, 97.5])
    else:
        lo = hi = float("nan")
    cut = np.sort(x)[:-max(1, round(0.05 * len(x)))]
    return {"n": len(x), "win": 100 * (x > 0).mean(), "avg": 100 * x.mean(), "lo": 100 * lo, "hi": 100 * hi,
            "median": 100 * float(np.median(x)), "avg_without_best5pct": 100 * cut.mean() if len(cut) else None,
            "pnl_1_contract": float((x * (t["price"] * 100)).sum())}


def report(trades, notes, info):
    rng = np.random.default_rng(7)
    L = ["# Convexity Sniper on SPY with real option prices", "", *info, "",
         "| Set | Arm | Exit | Period | N | Win | Avg return | 95% range | Median | Avg without best 5% | $ per 1 contract |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    res, verdict = {}, []
    for sname, scol in (("authorized", "set_a"), ("momentum", "set_m")):
        for arm in ("near", "cheap", "swing", "swing_atm"):
            for ex in (("ladder", "hold") if arm in ("near", "cheap") else ("managed", "hold")):
                t = trades[(trades["arm"] == arm) & trades[scol]] if len(trades) else trades
                if len(t) == 0:
                    continue
                t = t.dropna(subset=[ex])
                m = {p: metric(v, ex, rng) for p, v in (("dev", t[t["day"] < TEST_START]),
                                                       ("test", t[t["day"] >= TEST_START]), ("all", t))}
                res[f"{sname}/{arm}/{ex}"] = m
                for p, v in m.items():
                    if v:
                        L.append(f"| {sname} | {arm} | {ex} | {p} | {v['n']} | {v['win']:.0f}% | {v['avg']:.1f}% | "
                                 f"{v['lo']:.0f}..{v['hi']:.0f}% | {v['median']:.0f}% | {v['avg_without_best5pct'] or 0:.1f}% | "
                                 f"{v['pnl_1_contract']:.0f}$ |")
                ok = bool(m["dev"] and m["test"] and m["dev"]["lo"] > 0 and m["test"]["avg"] > 0)
                verdict.append(f"- {sname}/{arm}/{ex}: {'PASS' if ok else 'FAIL'}")
    L += ["", "## Contract facts", ""]
    if len(trades):
        for arm in ("near", "cheap", "swing", "swing_atm"):
            t = trades[trades["arm"] == arm]
            if len(t):
                L.append(f"- {arm}: median price {t['price'].median():.2f}, reached 2x {100 * (t['max_mult'] >= 2).mean():.0f}%, "
                         f"4x {100 * (t['max_mult'] >= 4).mean():.0f}%, 10x {100 * (t['max_mult'] >= 10).mean():.0f}%, "
                         f"median distance {100 * ((t['strike'] - t['close']).abs() / t['close']).median():.2f}%")
        n = trades[trades["arm"] == "near"]
        c = trades[trades["arm"] == "cheap"]
        if len(n):
            L.append(f"- near strikes priced inside 0.05-0.35: {int(n['in_band'].sum())} of {len(n)}")
        if len(c):
            L.append(f"- cheap strikes touched on expiry day: {100 * c['touched'].astype(bool).mean():.0f}%")
    L += ["", f"Skipped: {json.dumps(notes)}", "", "## Verdicts (16 variants, so one pass alone is weak evidence)", "", *verdict, ""]
    (OUT / "results.md").write_text("\n".join(L))
    (OUT / "results.json").write_text(json.dumps(res, indent=1, default=str))
    trades.to_csv(OUT / "trades.csv", index=False)
    print("\n".join(L))


def main():
    key = os.environ.get("POLYGON_API_KEY", "").strip()
    if not key:
        raise SystemExit("POLYGON_API_KEY is missing")
    bt.SYMBOL, bt.YEARS = "SPY", 2
    full = bt.fetch_bars(5, key)
    bars = bt.rth_only(full)
    full["mins"] = full["dt"].dt.hour * 60 + full["dt"].dt.minute
    full["day"] = full["dt"].dt.date
    raw = signals(full[full["mins"].between(240, 1195)])
    sig = pick(raw)
    info = [f"Run {date.today()}, bars {bars['day'].min()} to {bars['day'].max()}.",
            f"Signals: authorized {int(sig['set_a'].sum())}, momentum {int(sig['set_m'].sum())}, unique {len(sig)}."]
    real = OUT / "real_spy_alerts.csv"
    if real.exists():
        x = pd.read_csv(real)
        want = set(zip((int(pd.Timestamp(v).timestamp()) for v in x["fired_at"]), x["dir"]))
        have = set(zip(raw["at"].map(lambda v: int(v.timestamp())), raw["dir"]))
        info.append(f"Check against real TradingView alerts: {len(want & have)} of {len(want)} momentum alerts reproduced.")
    if os.environ.get("ONLY_AUTH") == "1":
        sig = sig[sig["set_a"]]
    store = Store(key)
    try:
        trades, notes = run(sig, bars, store)
    finally:
        store.save()
    info.append(f"Requests this run: {store.new}, status codes {store.codes}.")
    report(trades, notes, info)


if __name__ == "__main__":
    main()
