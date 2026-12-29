# Contract-first search

SPY 2024-12-30 to 2026-12-24, 499 days; search before 2026-03-12. Combinations with 40+ trades: 4626; positive in search: 430 (9%); t>2: 0.

Structure averages in search / holdout (all signals pooled, % of risk): ATM: -7.5 / -4.8; ATM stop 35%: -8.4 / -3.6; OTM: -25.1 / -20.6; credit spread: -4.3 / -4.5; debit spread: -13.6 / -11.0

Of the best 200 in search, 35% stayed positive in the holdout; average 9.7% became -3.3%.

| Signal | Entry | Structure | Exit | Search n | win | % of risk | $ | t | Holdout n | win | % of risk | $ | p | QQQ n | % | $ | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| after down day, up | 13:30 | credit spread | +60m | 133 | 62% | 3.3 | 6 | 1.88 | 96 | 50% | -4.5 | -12 | 0.990 | 225 | -1.8 | -7 | FAIL |
| fade gap | 10:30 | ATM stop 35% | 15:50 | 143 | 20% | 25.4 | 54 | 1.79 | 117 | 10% | -13.9 | -21 | 0.960 | 321 | 0.4 | 6 | FAIL |
| VIX>20 fade | 10:30 | ATM stop 35% | 15:50 | 77 | 25% | 37.4 | 94 | 1.78 | 47 | 15% | 4.6 | -9 | 0.396 | 123 | 23.6 | 53 | FAIL |
| VIX>20 fade | 10:30 | ATM | +120m | 77 | 47% | 25.3 | 51 | 1.72 | 47 | 36% | 7.5 | 2 | 0.337 | 123 | 21.1 | 39 | FAIL |
| Friday follow | 15:55 | OTM | next 09:35 | 59 | 39% | 52.5 | 47 | 1.54 | 37 | 30% | -8.6 | -41 | 0.669 | 94 | 32.2 | 23 | FAIL |
| Friday follow | 15:55 | OTM | next 10:00 | 59 | 42% | 44.9 | 36 | 1.51 | 37 | 30% | -8.1 | -39 | 0.637 | 94 | 30.9 | 3 | FAIL |
| VIX<16 follow | 09:35 | credit spread | 15:50 | 75 | 71% | 7.6 | 15 | 1.48 | 49 | 69% | 5.1 | 14 | 0.215 | 123 | 12.6 | 28 | FAIL |
| follow move>0.4% | 11:30 | credit spread | 15:50 | 111 | 73% | 6.9 | 13 | 1.48 | 78 | 56% | -8.7 | -24 | 0.935 | 275 | -0.2 | -3 | FAIL |
| follow move>0.4% | 11:30 | ATM | +120m | 111 | 45% | 13.3 | 43 | 1.47 | 78 | 31% | -5.3 | -5 | 0.678 | 275 | 4.8 | 17 | FAIL |
| Monday up | 09:45 | debit spread | 15:50 | 57 | 58% | 21.3 | 22 | 1.47 | 39 | 41% | -3.4 | -12 | 0.567 | 96 | 6.0 | 5 | FAIL |

## Robust in all three (exploratory, not a proof): t>1.5 search, t>1 holdout, t>1 QQQ

| Signal | Entry | Structure | Exit | Search n | win | % of risk | $ | t | Holdout n | win | % of risk | $ | p | QQQ n | % | $ | |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

Count: 0.