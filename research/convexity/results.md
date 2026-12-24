# Convexity Sniper on SPY with real option prices

Run 2026-12-24, bars 2024-12-30 to 2026-12-23.
Signals: authorized 149, momentum 363, unique 417.
Check against real TradingView alerts: 18 of 20 momentum alerts reproduced.
Requests this run: 585, status codes {200: 585}.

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
| momentum | near | ladder | dev | 65 | 28% | -16.9% | -43..11% | -100% | -30.3% | -1554$ |
| momentum | near | ladder | test | 30 | 40% | 3.1% | -43..51% | -100% | -13.1% | 663$ |
| momentum | near | ladder | all | 95 | 32% | -10.5% | -35..14% | -100% | -25.0% | -891$ |
| momentum | near | hold | dev | 65 | 23% | -20.6% | -58..25% | -100% | -51.0% | -300$ |
| momentum | near | hold | test | 30 | 33% | 27.8% | -38..101% | -100% | -3.0% | 2166$ |
| momentum | near | hold | all | 95 | 26% | -5.3% | -40..34% | -100% | -36.4% | 1866$ |
| momentum | cheap | ladder | dev | 64 | 19% | -35.4% | -62..-5% | -100% | -52.3% | -400$ |
| momentum | cheap | ladder | test | 30 | 27% | 0.7% | -49..56% | -100% | -21.4% | 90$ |
| momentum | cheap | ladder | all | 94 | 21% | -23.9% | -50..3% | -100% | -42.6% | -310$ |
| momentum | cheap | hold | dev | 64 | 3% | -0.2% | -100..189% | -100% | -100.0% | 348$ |
| momentum | cheap | hold | test | 30 | 7% | -37.7% | -100..68% | -100% | -97.0% | -233$ |
| momentum | cheap | hold | all | 94 | 4% | -12.2% | -95..129% | -100% | -99.6% | 115$ |
| momentum | swing | managed | dev | 32 | 31% | -8.1% | -32..17% | -53% | -15.2% | -515$ |
| momentum | swing | managed | test | 13 | 23% | -21.0% | -56..16% | -55% | -31.0% | -372$ |
| momentum | swing | managed | all | 45 | 29% | -11.8% | -32..9% | -54% | -17.0% | -887$ |
| momentum | swing | hold | dev | 32 | 25% | 24.8% | -43..103% | -84% | -16.4% | 1547$ |
| momentum | swing | hold | test | 13 | 8% | -15.9% | -98..139% | -99% | -90.6% | -161$ |
| momentum | swing | hold | all | 45 | 20% | 13.0% | -47..80% | -86% | -23.0% | 1385$ |
| momentum | swing_atm | managed | dev | 64 | 28% | -12.3% | -28..4% | -52% | -17.8% | -6246$ |
| momentum | swing_atm | managed | test | 24 | 29% | -10.9% | -36..17% | -52% | -15.7% | -3032$ |
| momentum | swing_atm | managed | all | 88 | 28% | -11.9% | -25..2% | -52% | -17.2% | -9278$ |
| momentum | swing_atm | hold | dev | 64 | 33% | -6.0% | -30..23% | -48% | -24.8% | -4518$ |
| momentum | swing_atm | hold | test | 24 | 29% | -37.2% | -63..-5% | -74% | -48.9% | -8790$ |
| momentum | swing_atm | hold | all | 88 | 32% | -14.5% | -35..8% | -52% | -31.4% | -13309$ |

## Contract facts

- near: median price 1.41, reached 2x 40%, 4x 15%, 10x 1%, median distance 0.46%
- cheap: median price 0.20, reached 2x 30%, 4x 18%, 10x 9%, median distance 1.35%
- swing: median price 1.71, reached 2x 32%, 4x 13%, 10x 3%, median distance 3.28%
- swing_atm: median price 9.59, reached 2x 27%, 4x 3%, 10x 0%, median distance 0.04%
- near strikes priced inside 0.05-0.35: 8 of 149
- cheap strikes touched on expiry day: 12%

Skipped: {"swing": {"no contract in price band": 68}, "cheap": {"no contract in price band": 3}, "swing_atm": {"no trade at entry": 6}}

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
