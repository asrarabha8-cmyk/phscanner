# Prior-day sweep + CISD

Run 2026-12-24. Symbols with data: 40. Missing: none.
The symbol list was chosen today, so it leans toward names that are popular now.
Holdout starts 2026-04-23.

| Setup | Exit | Period | N | Win | Avg R | 95% | R over control | 95% |
|---|---|---|---|---|---|---|---|---|
| full | r2 | dev | 1992 | 43% | 0.016 | -0.08..0.12 | 0.072 | -0.03..0.17 |
| full | r2 | holdout | 998 | 45% | 0.038 | -0.07..0.15 | 0.076 | -0.04..0.18 |
| full | hold | dev | 1992 | 40% | 0.023 | -0.11..0.15 | 0.083 | -0.04..0.21 |
| full | hold | holdout | 998 | 42% | 0.079 | -0.07..0.23 | 0.133 | -0.01..0.28 |
| no FVG rule | r2 | dev | 3008 | 42% | -0.010 | -0.09..0.07 | 0.059 | -0.03..0.14 |
| no FVG rule | r2 | holdout | 1507 | 41% | 0.011 | -0.09..0.11 | 0.060 | -0.05..0.16 |
| no FVG rule | hold | dev | 3008 | 37% | 0.006 | -0.11..0.13 | 0.091 | -0.02..0.21 |
| no FVG rule | hold | holdout | 1507 | 38% | 0.025 | -0.11..0.16 | 0.091 | -0.04..0.22 |

## Full setup by side

- call: 1386 trades, win 47%, avg 0.074R, over control 0.099R
- put: 1604 trades, win 41%, avg -0.020R, over control 0.051R
- Median risk 1.74% of price.
- Best move of 2.4% or more before stop/next close (as LITE did): 35% of trades.
- Average best move 2.50% against 2.20% for control.

## By symbol (full, r2)

| Symbol | N | Win | Avg R |
|---|---|---|---|
| AAPL | 65 | 37% | -0.18 |
| AMD | 76 | 53% | 0.32 |
| AMZN | 71 | 37% | -0.27 |
| ARM | 67 | 45% | 0.08 |
| AVGO | 69 | 36% | -0.27 |
| BA | 92 | 45% | 0.04 |
| CAT | 75 | 44% | -0.12 |
| CIEN | 70 | 44% | -0.02 |
| COHR | 65 | 54% | 0.25 |
| COIN | 75 | 40% | -0.03 |
| CRM | 68 | 44% | -0.05 |
| CRWD | 74 | 36% | -0.13 |
| CRWV | 64 | 36% | 0.02 |
| GOOGL | 79 | 41% | -0.08 |
| HOOD | 77 | 51% | 0.18 |
| INTC | 75 | 39% | -0.18 |
| IREN | 94 | 48% | 0.07 |
| IWM | 94 | 37% | -0.27 |
| JPM | 85 | 45% | 0.07 |
| LITE | 76 | 47% | 0.21 |
| LLY | 59 | 44% | 0.14 |
| META | 73 | 40% | -0.07 |
| MRVL | 68 | 47% | -0.03 |
| MSFT | 60 | 48% | 0.65 |
| MSTR | 79 | 44% | 0.09 |
| MU | 70 | 40% | -0.03 |
| NFLX | 72 | 47% | 0.16 |
| NVDA | 72 | 50% | 0.07 |
| ORCL | 67 | 39% | -0.36 |
| PANW | 61 | 38% | -0.10 |
| PLTR | 65 | 48% | 0.08 |
| QQQ | 77 | 45% | 0.15 |
| SHOP | 80 | 48% | 0.19 |
| SMCI | 90 | 47% | 0.05 |
| SNOW | 103 | 44% | -0.01 |
| SPY | 89 | 48% | 0.11 |
| TSLA | 69 | 49% | 0.21 |
| UBER | 82 | 49% | 0.11 |
| UNH | 79 | 38% | -0.12 |
| XOM | 64 | 41% | 0.07 |

## Verdicts

- full/r2 (primary): FAIL
- full/hold: FAIL
- no FVG rule/r2: FAIL
- no FVG rule/hold: FAIL
