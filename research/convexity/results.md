# Convexity Sniper on SPY with real option prices

Run 2026-12-24, bars 2024-12-30 to 2026-12-23.
Signals: authorized 149, momentum 363, unique 417.
Check against real TradingView alerts: 18 of 20 momentum alerts reproduced.
Requests this run: 975, status codes {200: 975}.

| Set | Arm | Exit | Period | N | Win | Avg return | 95% range | Median | Avg without best 5% | $ per 1 contract |
|---|---|---|---|---|---|---|---|---|---|---|
| authorized | near | ladder | dev | 97 | 26% | -26.0% | -46..-4% | -100% | -40.3% | -3175$ |
| authorized | near | ladder | test | 52 | 38% | 3.4% | -32..40% | -100% | -12.6% | 373$ |
| authorized | near | ladder | all | 149 | 30% | -15.7% | -34..3% | -100% | -29.3% | -2803$ |
| authorized | near | hold | dev | 97 | 20% | -35.8% | -63..-3% | -100% | -64.5% | -3108$ |
| authorized | near | hold | test | 52 | 31% | 12.1% | -36..66% | -100% | -17.2% | 2371$ |
| authorized | near | hold | all | 149 | 23% | -19.1% | -45..9% | -100% | -46.2% | -736$ |
| authorized | cheap | ladder | dev | 95 | 15% | -49.0% | -69..-27% | -100% | -68.3% | -868$ |
| authorized | cheap | ladder | test | 51 | 25% | -5.0% | -45..39% | -100% | -24.7% | 7$ |
| authorized | cheap | ladder | all | 146 | 18% | -33.6% | -53..-13% | -100% | -50.9% | -862$ |
| authorized | cheap | hold | dev | 95 | 2% | -32.8% | -100..94% | -100% | -100.0% | -277$ |
| authorized | cheap | hold | test | 51 | 6% | -6.0% | -98..143% | -100% | -98.3% | -395$ |
| authorized | cheap | hold | all | 146 | 3% | -23.4% | -91..78% | -100% | -100.0% | -672$ |
| authorized | swing | managed | dev | 53 | 32% | -6.2% | -24..14% | -53% | -12.6% | -574$ |
| authorized | swing | managed | test | 23 | 13% | -36.0% | -56..-13% | -55% | -42.1% | -1323$ |
| authorized | swing | managed | all | 76 | 26% | -15.2% | -31..1% | -54% | -21.6% | -1897$ |
| authorized | swing | hold | dev | 53 | 25% | -0.2% | -48..58% | -86% | -35.8% | 391$ |
| authorized | swing | hold | test | 23 | 4% | -50.3% | -97..41% | -99% | -92.6% | -1781$ |
| authorized | swing | hold | all | 76 | 18% | -15.4% | -54..32% | -91% | -53.2% | -1391$ |
| authorized | swing_atm | managed | dev | 95 | 31% | -11.3% | -24..2% | -52% | -17.5% | -8826$ |
| authorized | swing_atm | managed | test | 43 | 23% | -18.8% | -37..1% | -52% | -24.6% | -8066$ |
| authorized | swing_atm | managed | all | 138 | 28% | -13.6% | -24..-3% | -52% | -19.7% | -16892$ |
| authorized | swing_atm | hold | dev | 95 | 34% | -11.6% | -30..10% | -49% | -28.6% | -10676$ |
| authorized | swing_atm | hold | test | 43 | 28% | -35.2% | -56..-10% | -74% | -47.7% | -15121$ |
| authorized | swing_atm | hold | all | 138 | 32% | -18.9% | -34..-2% | -55% | -34.6% | -25797$ |
| momentum | near | ladder | dev | 244 | 27% | -20.8% | -34..-7% | -100% | -35.3% | -8553$ |
| momentum | near | ladder | test | 118 | 30% | -3.4% | -26..20% | -100% | -19.2% | 914$ |
| momentum | near | ladder | all | 362 | 28% | -15.1% | -27..-3% | -100% | -30.5% | -7639$ |
| momentum | near | hold | dev | 244 | 22% | -18.7% | -43..10% | -100% | -57.5% | -9204$ |
| momentum | near | hold | test | 118 | 26% | 25.8% | -17..74% | -100% | -17.3% | 5933$ |
| momentum | near | hold | all | 362 | 23% | -4.2% | -27..20% | -100% | -45.9% | -3272$ |
| momentum | cheap | ladder | dev | 240 | 17% | -39.4% | -52..-26% | -100% | -57.4% | -1590$ |
| momentum | cheap | ladder | test | 114 | 22% | -16.0% | -40..11% | -100% | -34.0% | -302$ |
| momentum | cheap | ladder | all | 354 | 18% | -31.9% | -44..-19% | -100% | -50.0% | -1892$ |
| momentum | cheap | hold | dev | 240 | 4% | -38.8% | -86..26% | -100% | -100.0% | -1405$ |
| momentum | cheap | hold | test | 114 | 8% | 104.2% | -49..310% | -100% | -91.0% | 709$ |
| momentum | cheap | hold | all | 354 | 5% | 7.3% | -55..86% | -100% | -99.1% | -696$ |
| momentum | swing | managed | dev | 134 | 29% | -11.5% | -23..1% | -53% | -17.6% | -2797$ |
| momentum | swing | managed | test | 52 | 17% | -29.0% | -44..-12% | -54% | -36.8% | -2515$ |
| momentum | swing | managed | all | 186 | 26% | -16.4% | -26..-6% | -53% | -22.3% | -5312$ |
| momentum | swing | hold | dev | 134 | 21% | 6.4% | -28..49% | -85% | -38.8% | 61$ |
| momentum | swing | hold | test | 52 | 12% | -38.6% | -81..14% | -99% | -76.1% | -2727$ |
| momentum | swing | hold | all | 186 | 18% | -6.2% | -35..29% | -91% | -46.9% | -2665$ |
| momentum | swing_atm | managed | dev | 237 | 32% | -9.7% | -18..-1% | -51% | -15.5% | -18701$ |
| momentum | swing_atm | managed | test | 101 | 24% | -19.2% | -30..-7% | -51% | -25.4% | -19132$ |
| momentum | swing_atm | managed | all | 338 | 30% | -12.5% | -19..-6% | -51% | -18.5% | -37833$ |
| momentum | swing_atm | hold | dev | 237 | 35% | -6.0% | -18..8% | -40% | -22.7% | -10517$ |
| momentum | swing_atm | hold | test | 101 | 29% | -31.0% | -45..-15% | -66% | -43.1% | -32477$ |
| momentum | swing_atm | hold | all | 338 | 33% | -13.4% | -23..-3% | -46% | -28.9% | -42994$ |

## Contract facts

- near: median price 1.42, reached 2x 40%, 4x 15%, 10x 2%, median distance 0.49%
- cheap: median price 0.18, reached 2x 34%, 4x 18%, 10x 7%, median distance 1.48%
- swing: median price 1.73, reached 2x 33%, 4x 13%, 10x 4%, median distance 3.39%
- swing_atm: median price 9.80, reached 2x 26%, 4x 4%, 10x 0%, median distance 0.04%
- near strikes priced inside 0.05-0.35: 26 of 416
- cheap strikes touched on expiry day: 11%

Skipped: {"swing": {"no contract in price band": 189}, "cheap": {"no contract in price band": 10}, "swing_atm": {"no trade at entry": 18}}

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
