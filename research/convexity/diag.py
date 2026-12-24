"""Why do few real alerts match? Compare regular-hours and extended-hours calculation."""
import os
from datetime import date
import numpy as np
import pandas as pd
import convexity_test as C
bt = C.bt
bt.SYMBOL, bt.YEARS = "SPY", 0.13
raw = bt.fetch_bars(5, os.environ["POLYGON_API_KEY"].strip())
raw["mins"] = raw["dt"].dt.hour * 60 + raw["dt"].dt.minute
raw["day"] = raw["dt"].dt.date
real = pd.read_csv(C.OUT / "real_all.csv")
real["at"] = pd.to_datetime(real["fired_at"], utc=True)
real = real[real["at"] < raw["dt"].max().tz_convert("UTC")]
mom = real[(real.tf5Rvol >= 1.3) & (real.tf5BodyAtr >= .7)]
for name, b in (("rth", raw[raw.mins.between(570, 955)]), ("ext", raw[raw.mins.between(240, 1195)])):
    b = b.reset_index(drop=True)
    s = C.signals(b)
    have = set(zip(s["at"].dt.tz_convert("UTC"), s["dir"]))
    want = set(zip(mom["at"], mom["dir"]))
    span = s[(s["at"] >= real["at"].min()) & (s["at"] <= real["at"].max())]
    print("MATCH", name, len(have & want), "of", len(want), "| ours in span", len(span), flush=True)
    c = b["close"]; pr = c.shift(1)
    tr = pd.concat([b.high - b.low, (b.high - pr).abs(), (b.low - pr).abs()], axis=1).max(axis=1)
    f = pd.DataFrame({"at": (b["dt"] + pd.Timedelta(minutes=5)).dt.tz_convert("UTC"), "px": c,
                      "rvol": b.volume / b.volume.rolling(20).mean(), "body": (c - b.open).abs() / C.rma(tr, 14)})
    j = real.merge(f, on="at")
    print("ROWS", name, len(j), "price diff", (j.px - j.underlyingPrice).abs().median(),
          "rvol med abs diff", (j.rvol - j.tf5Rvol).abs().median(), "body med abs diff", (j.body - j.tf5BodyAtr).abs().median(),
          "corr rvol", j.rvol.corr(j.tf5Rvol))
    print(j[["at", "dir", "underlyingPrice", "px", "tf5Rvol", "rvol", "tf5BodyAtr", "body"]].round(2).iloc[::5].to_string())
