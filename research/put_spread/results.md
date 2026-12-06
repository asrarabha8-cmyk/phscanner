# SPY weekly put credit spreads

Run date: 2026-12-06. Holdout from 2026-06-07. Rules fixed before the run.
Planned weeks: 103. P&L in dollars per spread (100 shares), after costs.

| Version | Part | Trades | Avg | Low 95% | Win % | Worst | Total | Max DD |
|---|---|---|---|---|---|---|---|---|
| z=1.28, managed | development | 75 | -6.67 | -28.43 | 80 | -439.0 | -500.0 | 693.0 |
| z=1.28, managed | holdout | 26 | -1.52 | -21.34 | 77 | -135.0 | -39.0 | 128.0 |
| z=1.28, managed, SPY>MA200 | development | 66 | -13.92 | -37.74 | 80 | -439.0 | -919.0 | 715.0 |
| z=1.28, managed, SPY>MA200 | holdout | 24 | -1.76 | -23.27 | 79 | -135.0 | -42.0 | 128.0 |
| z=1.28, to expiry | development | 75 | -17.86 | -51.06 | 87 | -477.0 | -1339.0 | 1183.0 |
| z=1.28, to expiry | holdout | 26 | -8.18 | -51.86 | 88 | -480.0 | -213.0 | 737.0 |
| z=1.28, to expiry, SPY>MA200 | development | 66 | -12.88 | -45.21 | 88 | -477.0 | -850.0 | 872.0 |
| z=1.28, to expiry, SPY>MA200 | holdout | 24 | -9.92 | -57.24 | 88 | -480.0 | -238.0 | 737.0 |
| z=1.0, managed | development | 76 | -19.15 | -48.08 | 82 | -427.0 | -1456.0 | 1633.0 |
| z=1.0, managed | holdout | 26 | 2.5 | -21.69 | 81 | -168.0 | 65.0 | 168.0 |
| z=1.0, managed, SPY>MA200 | development | 66 | -28.56 | -61.15 | 80 | -427.0 | -1885.0 | 1876.0 |
| z=1.0, managed, SPY>MA200 | holdout | 24 | 1.43 | -24.77 | 79 | -168.0 | 34.0 | 168.0 |
| z=1.0, to expiry | development | 76 | -25.07 | -62.28 | 83 | -461.0 | -1905.0 | 1609.0 |
| z=1.0, to expiry | holdout | 26 | -16.15 | -78.49 | 88 | -487.0 | -420.0 | 1213.0 |
| z=1.0, to expiry, SPY>MA200 | development | 66 | -22.34 | -61.09 | 83 | -461.0 | -1474.0 | 1144.0 |
| z=1.0, to expiry, SPY>MA200 | holdout | 24 | -20.47 | -87.78 | 88 | -487.0 | -491.0 | 1213.0 |

| Version | Half 1 | Half 2 | Verdict |
|---|---|---|---|
| z=1.28, managed | -13.85 | 0.32 | FAIL |
| z=1.28, managed, SPY>MA200 | -26.25 | -1.6 | FAIL |
| z=1.28, to expiry | -14.88 | -20.76 | FAIL |
| z=1.28, to expiry, SPY>MA200 | -8.31 | -17.46 | FAIL |
| z=1.0, managed | -23.01 | -15.3 | FAIL |
| z=1.0, managed, SPY>MA200 | -36.84 | -20.28 | FAIL |
| z=1.0, to expiry | -29.96 | -20.17 | FAIL |
| z=1.0, to expiry, SPY>MA200 | -25.45 | -19.23 | FAIL |

Worst main-version trades: 2025-07-28 -439$, 2026-03-16 -429$, 2024-12-16 -365$, 2026-03-09 -191$, 2025-01-06 -138$
Missing (no entry bar or credit <= 0.05): 6 of 412