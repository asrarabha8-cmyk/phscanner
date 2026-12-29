# Are the profits only in market-wide sell-offs? (exploratory)

| Condition | Trades | Win | Avg | 95% range | Median | Avg loser | Reached +100% | Median day | Median top | Median low | Worst year, stakes | Max drawdown, stakes | Avg held to end |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1-2 stocks, all years | 88 | 47% | -4% | -25%..19% | -24% | -85% | 43% | 111 | 77% (day 120) | -93% (day 293) | 2007: -3.7 | 8.2 | -14% |
| 3-7, all years | 117 | 54% | 25% | -2%..54% | 3% | -88% | 52% | 99 | 105% (day 122) | -93% (day 280) | 2008: -8.9 | 15.8 | 30% |
| 8+, all years | 219 | 78% | 96% | 38%..150% | 89% | -78% | 72% | 44 | 178% (day 241) | -52% (day 139) | 2008: -7.0 | 14.1 | 130% |
| 1-2 stocks, 2007-2016 | 29 | 45% | -9% | -42%..32% | -39% | -83% | 38% | 239 | 47% (day 126) | -90% (day 273) | 2007: -3.7 | 5.6 | -17% |
| 3-7, 2007-2016 | 57 | 54% | 13% | -26%..66% | 2% | -94% | 54% | 71 | 120% (day 95) | -97% (day 316) | 2008: -8.9 | 15.8 | 4% |
| 8+, 2007-2016 | 125 | 67% | 58% | 4%..141% | 52% | -76% | 58% | 56 | 147% (day 195) | -74% (day 144) | 2008: -7.0 | 12.2 | 75% |
| 1-2 stocks, 2017-2026 | 59 | 47% | -1% | -26%..28% | -5% | -86% | 46% | 70 | 89% (day 113) | -94% (day 305) | 2024: -3.2 | 7.8 | -12% |
| 3-7, 2017-2026 | 60 | 53% | 36% | 3%..68% | 4% | -81% | 50% | 133 | 101% (day 128) | -78% (day 246) | 2019: -1.3 | 4.1 | 53% |
| 8+, 2017-2026 | 94 | 91% | 147% | 86%..165% | 124% | -91% | 89% | 37 | 264% (day 278) | -28% (day 11) | 2022: -1.7 | 1.8 | 203% |

Separate sell-offs with 8+ (new signals, average half rule, low = median lowest value): 
- 2008-01-11 to 2008-01-18: 7 trades, breadth up to 12, win 57%, avg -34%, reached +100% 57% median day 15, low -100%
- 2008-06-27 to 2009-03-06: 74 trades, breadth up to 46, win 58%, avg 43%, reached +100% 50% median day 31, low -84%
- 2011-08-12 to 2011-09-23: 19 trades, breadth up to 25, win 74%, avg 35%, reached +100% 58% median day 135, low -49%
- 2015-08-21 to 2015-09-25: 16 trades, breadth up to 19, win 88%, avg 106%, reached +100% 75% median day 63, low -63%
- 2016-01-15 to 2016-02-12: 9 trades, breadth up to 10, win 100%, avg 220%, reached +100% 100% median day 66, low -29%
- 2018-12-14 to 2018-12-21: 13 trades, breadth up to 21, win 92%, avg 175%, reached +100% 92% median day 32, low -18%
- 2020-02-28 to 2020-03-20: 52 trades, breadth up to 53, win 94%, avg 168%, reached +100% 92% median day 28, low -24%
- 2022-09-30 to 2022-10-07: 4 trades, breadth up to 8, win 50%, avg -43%, reached +100% 50% median day 30, low -96%
- 2023-10-06 to 2023-10-27: 12 trades, breadth up to 10, win 92%, avg 119%, reached +100% 83% median day 51, low -38%
- 2025-04-04 to 2025-04-11: 13 trades, breadth up to 12, win 92%, avg 117%, reached +100% 92% median day 46, low -23%

Any stock bought in those weeks, whatever its own RSI: 0: 10556 trades, win 56%, avg 36%; 1-2: 5534 trades, win 57%, avg 32%; 3-7: 2480 trades, win 50%, avg 10%; 8+: 1272 trades, win 67%, avg 65%

Two random signals a month: 171 trades, avg 23% (5%..95% of draws 16%..30%), win 55%
Two random signals a month, only at breadth 8+: 34 trades, avg 81% (5%..95% 58%..105%), win 76%

## SPY one-year call, first week breadth reaches 8

| Week | Breadth | Top (day) | Low (day) | +100% day | Half rule | End |
|---|---|---|---|---|---|---|
| 2008-01-11 | 9 | -16% (126) | -100% (311) | nan | -100% | -100% |
| 2008-06-27 | 8 | 14% (42) | -100% (331) | nan | -100% | -100% |
| 2011-08-12 | 12 | 100% (231) | -40% (49) | 231 | 71% | 42% |
| 2015-08-21 | 11 | 176% (333) | -40% (171) | 59 | 138% | 171% |
| 2016-01-15 | 8 | 250% (329) | -22% (23) | 90 | 165% | 231% |
| 2018-12-14 | 11 | 189% (336) | -51% (7) | 127 | 146% | 189% |
| 2020-02-28 | 14 | 269% (329) | -55% (10) | 58 | 165% | 230% |
| 2022-09-30 | 8 | 155% (301) | -19% (9) | 253 | 115% | 128% |
| 2023-10-06 | 10 | 279% (281) | -42% (18) | 112 | 162% | 221% |
| 2025-04-04 | 12 | 308% (280) | -15% (1) | 25 | 189% | 269% |

SPY at those weeks: 10, win 80%, avg half rule 95%, reached +100% 80%. SPY any week: win 68%, avg 49%, reached +100% 54%

Latest breadth: 2026-11-27 1, 2026-12-04 1, 2026-12-11 1, 2026-12-18 1, 2026-12-25 0, 2027-01-01 0