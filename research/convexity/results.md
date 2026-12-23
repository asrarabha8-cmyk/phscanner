# Convexity Sniper on SPY with real option prices

Run 2026-12-23, bars 2024-12-30 to 2026-12-22.
Signals: authorized 78, momentum 240, unique 263.
Check against real TradingView alerts: 4 of 20 momentum alerts reproduced.
Requests this run: 503, status codes {200: 503}.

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
| momentum | near | ladder | dev | 40 | 18% | -33.2% | -65..4% | -100% | -49.6% | 90$ |
| momentum | near | ladder | test | 15 | 33% | 0.3% | -67..77% | -100% | -18.0% | -686$ |
| momentum | near | ladder | all | 55 | 22% | -24.1% | -54..11% | -100% | -41.1% | -595$ |
| momentum | near | hold | dev | 40 | 15% | -25.3% | -83..56% | -100% | -69.9% | 1234$ |
| momentum | near | hold | test | 15 | 27% | 38.7% | -67..170% | -100% | -2.0% | -271$ |
| momentum | near | hold | all | 55 | 18% | -7.8% | -60..58% | -100% | -51.6% | 963$ |
| momentum | cheap | ladder | dev | 39 | 18% | -35.2% | -74..7% | -100% | -53.7% | -266$ |
| momentum | cheap | ladder | test | 15 | 27% | 8.2% | -73..115% | -100% | -13.4% | 40$ |
| momentum | cheap | ladder | all | 54 | 20% | -23.2% | -61..17% | -100% | -42.8% | -226$ |
| momentum | cheap | hold | dev | 39 | 5% | 95.4% | -100..471% | -100% | -99.0% | 790$ |
| momentum | cheap | hold | test | 15 | 13% | -28.4% | -100..69% | -100% | -66.3% | -113$ |
| momentum | cheap | hold | all | 54 | 7% | 61.1% | -91..338% | -100% | -90.0% | 677$ |
| momentum | swing | managed | dev | 22 | 32% | -5.9% | -34..28% | -53% | -10.9% | -146$ |
| momentum | swing | managed | test | 3 | 33% | -3.9% | -55..99% | -55% | -55.2% | 13$ |
| momentum | swing | managed | all | 25 | 32% | -5.6% | -31..24% | -53% | -10.0% | -133$ |
| momentum | swing | hold | dev | 22 | 23% | 2.6% | -72..93% | -96% | -30.4% | 229$ |
| momentum | swing | hold | test | 3 | 0% | -98.4% | -101..-97% | -98% | -99.3% | -409$ |
| momentum | swing | hold | all | 25 | 20% | -9.6% | -74..75% | -98% | -38.9% | -180$ |
| momentum | swing_atm | managed | dev | 39 | 36% | -1.4% | -22..20% | -51% | -6.8% | 77$ |
| momentum | swing_atm | managed | test | 12 | 25% | -14.3% | -52..24% | -52% | -24.6% | -1959$ |
| momentum | swing_atm | managed | all | 51 | 33% | -4.4% | -23..15% | -51% | -10.9% | -1882$ |
| momentum | swing_atm | hold | dev | 39 | 36% | -2.9% | -35..35% | -48% | -22.0% | -602$ |
| momentum | swing_atm | hold | test | 12 | 25% | -33.9% | -69..7% | -63% | -48.5% | -4048$ |
| momentum | swing_atm | hold | all | 51 | 33% | -10.2% | -36..21% | -49% | -29.1% | -4651$ |

## Contract facts

- near: median price 1.36, reached 2x 35%, 4x 17%, 10x 1%, median distance 0.52%
- cheap: median price 0.22, reached 2x 27%, 4x 17%, 10x 10%, median distance 1.35%
- swing: median price 1.70, reached 2x 30%, 4x 14%, 10x 0%, median distance 3.27%
- swing_atm: median price 9.45, reached 2x 28%, 4x 4%, 10x 0%, median distance 0.04%
- near strikes priced inside 0.05-0.35: 7 of 78
- cheap strikes touched on expiry day: 13%

Skipped: {"swing": {"no contract in price band": 37}, "cheap": {"no contract in price band": 1}, "swing_atm": {"no trade at entry": 3}}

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
