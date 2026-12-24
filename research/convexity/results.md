# Convexity Sniper on SPY with real option prices

Run 2026-12-23, bars 2024-12-30 to 2026-12-22.
Signals: authorized 78, momentum 240, unique 263.
Check against real TradingView alerts: 4 of 20 momentum alerts reproduced.
Requests this run: 1176, status codes {200: 1176}.

| Set | Arm | Exit | Period | N | Win | Avg return | 95% range | Median | Avg without best 5% | $ per 1 contract |
|---|---|---|---|---|---|---|---|---|---|---|
| authorized | near | ladder | dev | 54 | 20% | -34.7% | -60..-6% | -100% | -51.5% | -1338$ |
| authorized | near | ladder | test | 24 | 38% | 0.1% | -50..51% | -100% | -11.1% | -311$ |
| authorized | near | ladder | all | 78 | 26% | -24.0% | -48..3% | -100% | -39.3% | -1649$ |
| authorized | near | hold | dev | 54 | 15% | -38.4% | -81..20% | -100% | -78.7% | -606$ |
| authorized | near | hold | test | 24 | 29% | 18.6% | -56..109% | -100% | -7.0% | 287$ |
| authorized | near | hold | all | 78 | 19% | -20.8% | -60..29% | -100% | -58.5% | -319$ |
| authorized | cheap | ladder | dev | 53 | 15% | -44.9% | -73..-11% | -100% | -65.9% | -493$ |
| authorized | cheap | ladder | test | 24 | 21% | -19.6% | -75..46% | -100% | -34.0% | -129$ |
| authorized | cheap | ladder | all | 77 | 17% | -37.0% | -63..-7% | -100% | -56.0% | -622$ |
| authorized | cheap | hold | dev | 53 | 4% | 43.8% | -100..320% | -100% | -100.0% | 510$ |
| authorized | cheap | hold | test | 24 | 8% | -55.2% | -100..10% | -100% | -79.5% | -349$ |
| authorized | cheap | hold | all | 77 | 5% | 12.9% | -93..205% | -100% | -98.4% | 161$ |
| authorized | swing | managed | dev | 30 | 30% | -8.6% | -34..17% | -53% | -16.3% | -375$ |
| authorized | swing | managed | test | 7 | 14% | -34.5% | -59..11% | -55% | -56.7% | -367$ |
| authorized | swing | managed | all | 37 | 27% | -13.5% | -35..8% | -53% | -19.9% | -742$ |
| authorized | swing | hold | dev | 30 | 23% | 0.5% | -65..79% | -90% | -42.0% | 187$ |
| authorized | swing | hold | test | 7 | 0% | -95.5% | -100..-89% | -98% | -98.7% | -1015$ |
| authorized | swing | hold | all | 37 | 19% | -17.7% | -70..48% | -93% | -52.7% | -828$ |
| authorized | swing_atm | managed | dev | 53 | 32% | -9.0% | -26..8% | -51% | -15.6% | -4514$ |
| authorized | swing_atm | managed | test | 18 | 17% | -27.6% | -53..-2% | -52% | -35.1% | -5389$ |
| authorized | swing_atm | managed | all | 71 | 28% | -13.7% | -28..1% | -51% | -20.5% | -9904$ |
| authorized | swing_atm | hold | dev | 53 | 36% | -8.8% | -35..21% | -48% | -26.9% | -3997$ |
| authorized | swing_atm | hold | test | 18 | 22% | -44.3% | -70..-13% | -77% | -54.4% | -8028$ |
| authorized | swing_atm | hold | all | 71 | 32% | -17.8% | -39..6% | -50% | -34.6% | -12025$ |
| momentum | near | ladder | dev | 164 | 23% | -25.8% | -41..-9% | -100% | -40.0% | -5533$ |
| momentum | near | ladder | test | 76 | 32% | -9.2% | -36..20% | -100% | -26.6% | -1168$ |
| momentum | near | ladder | all | 240 | 26% | -20.5% | -34..-6% | -100% | -36.4% | -6701$ |
| momentum | near | hold | dev | 164 | 19% | -25.1% | -56..13% | -100% | -66.7% | -6408$ |
| momentum | near | hold | test | 76 | 22% | 6.0% | -41..60% | -100% | -34.5% | 695$ |
| momentum | near | hold | all | 240 | 20% | -15.3% | -42..16% | -100% | -58.9% | -5712$ |
| momentum | cheap | ladder | dev | 160 | 16% | -40.8% | -56..-24% | -100% | -58.8% | -1190$ |
| momentum | cheap | ladder | test | 72 | 19% | -23.9% | -53..9% | -100% | -43.5% | -303$ |
| momentum | cheap | ladder | all | 232 | 17% | -35.5% | -50..-21% | -100% | -54.2% | -1493$ |
| momentum | cheap | hold | dev | 160 | 4% | -4.6% | -88..118% | -100% | -100.0% | -252$ |
| momentum | cheap | hold | test | 72 | 8% | 26.2% | -79..160% | -100% | -89.2% | -406$ |
| momentum | cheap | hold | all | 232 | 5% | 4.9% | -65..97% | -100% | -99.5% | -657$ |
| momentum | swing | managed | dev | 83 | 28% | -13.1% | -28..2% | -53% | -18.8% | -1567$ |
| momentum | swing | managed | test | 31 | 16% | -30.7% | -50..-10% | -54% | -39.6% | -1533$ |
| momentum | swing | managed | all | 114 | 25% | -17.9% | -30..-6% | -53% | -24.4% | -3100$ |
| momentum | swing | hold | dev | 83 | 24% | 4.9% | -35..51% | -87% | -28.2% | 1177$ |
| momentum | swing | hold | test | 31 | 10% | -29.2% | -94..54% | -99% | -79.1% | -1365$ |
| momentum | swing | hold | all | 114 | 20% | -4.4% | -38..36% | -93% | -41.9% | -188$ |
| momentum | swing_atm | managed | dev | 159 | 31% | -10.1% | -20..-0% | -51% | -15.9% | -12681$ |
| momentum | swing_atm | managed | test | 65 | 28% | -17.1% | -31..-2% | -51% | -22.8% | -10462$ |
| momentum | swing_atm | managed | all | 224 | 30% | -12.1% | -20..-3% | -51% | -17.9% | -23143$ |
| momentum | swing_atm | hold | dev | 159 | 33% | -11.4% | -25..3% | -41% | -24.3% | -13088$ |
| momentum | swing_atm | hold | test | 65 | 31% | -30.0% | -47..-11% | -58% | -40.4% | -19655$ |
| momentum | swing_atm | hold | all | 224 | 32% | -16.8% | -28..-6% | -42% | -29.1% | -32743$ |

## Contract facts

- near: median price 1.33, reached 2x 39%, 4x 14%, 10x 2%, median distance 0.53%
- cheap: median price 0.19, reached 2x 34%, 4x 16%, 10x 6%, median distance 1.41%
- swing: median price 1.72, reached 2x 29%, 4x 13%, 10x 2%, median distance 3.41%
- swing_atm: median price 9.77, reached 2x 24%, 4x 2%, 10x 0%, median distance 0.04%
- near strikes priced inside 0.05-0.35: 23 of 263
- cheap strikes touched on expiry day: 10%

Skipped: {"swing": {"no contract in price band": 130}, "cheap": {"no contract in price band": 8}, "swing_atm": {"no trade at entry": 12}}

## Verdicts (16 variants, so one pass alone is weak evidence)

- authorized/near/ladder: FAIL
- authorized/near/hold: FAIL
- authorized/cheap/ladder: FAIL
- authorized/cheap/hold: FAIL
- authorized/swing/managed: FAIL
- authorized/swing/hold: FAIL
- authorized/swing_atm/managed: FAIL
- authorized/swing_atm/hold: FAIL
- momentum/near/ladder: FAIL
- momentum/near/hold: FAIL
- momentum/cheap/ladder: FAIL
- momentum/cheap/hold: FAIL
- momentum/swing/managed: FAIL
- momentum/swing/hold: FAIL
- momentum/swing_atm/managed: FAIL
- momentum/swing_atm/hold: FAIL
