# Spread tests

Real contract prices, SPY and QQQ. $ per one spread after costs.

## A. Same-day selling at 09:35

| Symbol | Trade | Exit | Days | Win | Avg credit $ | Avg $ | 95% low | 95% high | % of max loss | Avg win | Avg loss | Wins to repay a loss | Half 1 | Half 2 | Worst | Max DD | Avg $ without costs | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SPY | put spread | 25% | 497 | 87% | 28 | -6.1 | -9.5 | -2.8 | -3.5 | 4 | -68 | 18.6 | -7.0 | -5.1 | -192 | 3084 | 0.5 | FAIL |
| SPY | put spread | 50% | 497 | 89% | 28 | -6.5 | -11.1 | -2.2 | -3.7 | 9 | -140 | 14.8 | -7.3 | -5.6 | -192 | 3341 | 0.0 | FAIL |
| SPY | put spread | 75% | 497 | 85% | 28 | -6.0 | -11.3 | -1.0 | -3.4 | 16 | -132 | 8.4 | -4.9 | -7.0 | -192 | 3269 | 0.4 | FAIL |
| SPY | put spread | hold | 497 | 83% | 28 | -1.7 | -7.6 | 3.9 | -1.0 | 24 | -127 | 5.3 | 0.4 | -3.9 | -192 | 1480 | 2.2 | FAIL |
| SPY | iron condor | 25% | 497 | 65% | 53 | -11.9 | -16.0 | -8.0 | -8.0 | 5 | -43 | 9.2 | -10.4 | -13.4 | -186 | 5929 | 1.2 | FAIL |
| SPY | iron condor | 50% | 497 | 81% | 53 | -9.5 | -14.8 | -4.5 | -6.4 | 17 | -123 | 7.3 | -8.7 | -10.4 | -186 | 4936 | 3.4 | FAIL |
| SPY | iron condor | 75% | 497 | 74% | 53 | -7.5 | -13.7 | -1.5 | -5.0 | 30 | -118 | 3.9 | -6.4 | -8.6 | -186 | 4077 | 4.9 | FAIL |
| SPY | iron condor | hold | 497 | 71% | 53 | -3.2 | -10.3 | 3.8 | -2.2 | 43 | -116 | 2.7 | -0.6 | -5.9 | -186 | 1984 | 5.8 | FAIL |
| QQQ | put spread | 25% | 495 | 91% | 30 | -4.5 | -7.8 | -1.4 | -2.6 | 4 | -94 | 21.0 | -7.2 | -1.8 | -182 | 2351 | 2.1 | FAIL |
| QQQ | put spread | 50% | 495 | 91% | 30 | -3.9 | -8.2 | 0.3 | -2.2 | 11 | -146 | 13.2 | -7.6 | -0.1 | -183 | 2440 | 2.7 | FAIL |
| QQQ | put spread | 75% | 495 | 87% | 30 | -3.3 | -8.4 | 1.5 | -1.9 | 18 | -144 | 8.2 | -4.4 | -2.2 | -183 | 2400 | 3.1 | FAIL |
| QQQ | put spread | hold | 495 | 84% | 30 | -0.6 | -6.2 | 5.1 | -0.3 | 26 | -143 | 5.5 | 0.5 | -1.6 | -183 | 1224 | 3.3 | FAIL |
| QQQ | iron condor | 25% | 495 | 80% | 57 | -10.1 | -14.2 | -6.1 | -7.0 | 6 | -73 | 12.1 | -12.0 | -8.2 | -169 | 5069 | 3.0 | FAIL |
| QQQ | iron condor | 50% | 495 | 82% | 57 | -6.8 | -12.2 | -1.7 | -4.6 | 19 | -125 | 6.4 | -7.5 | -6.1 | -169 | 3516 | 6.2 | FAIL |
| QQQ | iron condor | 75% | 495 | 74% | 57 | -4.9 | -11.6 | 1.5 | -3.2 | 35 | -120 | 3.4 | -2.6 | -7.1 | -169 | 2792 | 7.6 | FAIL |
| QQQ | iron condor | hold | 495 | 69% | 57 | -2.3 | -9.5 | 4.5 | -1.6 | 49 | -116 | 2.4 | 0.1 | -4.7 | -169 | 1710 | 6.6 | FAIL |

Days without a price: {'SPY': (2, 499), 'QQQ': (3, 498)}

## B. One-night dip: single call against spreads

| Symbol | Days | Structure | Trades | Win | Avg cost/risk $ | Avg $ | 95% low | % of risk | Worst | Max DD | Half 1 | Half 2 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SPY | signal | one call | 35 | 60% | 306 | 39.7 | -20.0 | 13.0 | -275 | 443 | 29.4 | 49.5 | FAIL |
| SPY | signal | call debit spread | 35 | 60% | 150 | 13.2 | -9.5 | 8.8 | -132 | 158 | 6.6 | 19.5 | FAIL |
| SPY | signal | put credit spread | 35 | 66% | 223 | 19.0 | -4.3 | 8.5 | -147 | 183 | 6.4 | 31.0 | FAIL |
| SPY | every day | one call | 494 | 42% | 256 | 1.5 | -17.9 | 0.6 | -716 | 4703 | 2.9 | 0.0 |  |
| SPY | every day | call debit spread | 494 | 45% | 147 | -9.5 | -17.4 | -6.5 | -189 | 5267 | -6.3 | -12.7 |  |
| SPY | every day | put credit spread | 494 | 53% | 230 | -10.3 | -17.5 | -4.5 | -275 | 5670 | -9.1 | -11.5 |  |
| QQQ | signal | one call | 41 | 49% | 378 | 76.3 | 2.3 | 20.2 | -355 | 642 | 65.4 | 86.7 | PASS |
| QQQ | signal | call debit spread | 41 | 59% | 150 | 17.9 | -5.7 | 11.9 | -179 | 313 | 12.1 | 23.4 | FAIL |
| QQQ | signal | put credit spread | 41 | 66% | 192 | 14.4 | -7.0 | 7.5 | -188 | 297 | 9.9 | 18.7 | FAIL |
| QQQ | every day | one call | 489 | 41% | 321 | 10.4 | -15.1 | 3.2 | -672 | 4493 | 12.3 | 8.5 |  |
| QQQ | every day | call debit spread | 489 | 45% | 145 | -10.0 | -17.6 | -6.9 | -205 | 5533 | -6.4 | -13.6 |  |
| QQQ | every day | put credit spread | 489 | 51% | 199 | -13.9 | -21.4 | -7.0 | -267 | 7321 | -10.3 | -17.5 |  |