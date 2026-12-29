# Peak and trough of each trade, and the exits they support

## Spreads

| Days | Trade | Trades | Median peak % of credit | Median session of the peak | Median trough % | Losers that were first up 25% | up 50% | Winners that were first down 1x credit | down 2x |
|---|---|---|---|---|---|---|---|---|---|
| 7 | put spread | 204 | 100 | 5 | -97 | 77% | 68% | 40% | 22% |
| 7 | iron condor | 204 | 100 | 5 | -79 | 67% | 41% | 20% | 6% |
| 14 | put spread | 183 | 100 | 8 | -102 | 89% | 67% | 45% | 28% |
| 14 | iron condor | 183 | 100 | 9 | -87 | 79% | 50% | 24% | 6% |
| 30 | put spread | 194 | 100 | 9 | -170 | 93% | 86% | 64% | 37% |
| 30 | iron condor | 194 | 100 | 19 | -138 | 91% | 81% | 44% | 17% |
| 45 | put spread | 118 | 100 | 8 | -216 | 100% | 100% | 66% | 43% |
| 45 | iron condor | 118 | 100 | 22 | -148 | 92% | 88% | 44% | 14% |

| Days | Trade | Exit picked on first half | First half avg $ | Second half trades | Win | Avg $ | 95% low | 95% high | Avg win | Avg loss | Worst | Max DD | Sessions held | Hold to the end, second half | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 7 | put spread | target 0.5, stop none | 5.9 | 102 | 96% | 24.5 | 9.4 | 34.1 | 34 | -215 | -447 | 550 | 2 | 10.0 | PASS |
| 7 | iron condor | target 0.25, stop 1 | 1.7 | 102 | 81% | -10.6 | -34.2 | 6.4 | 30 | -188 | -307 | 1981 | 2 | -16.1 | FAIL |
| 14 | put spread | target 0.9, stop none | 36.4 | 92 | 91% | 17.2 | -25.3 | 48.6 | 60 | -432 | -446 | 1283 | 6 | 7.0 | FAIL |
| 14 | iron condor | target 0.9, stop none | 13.4 | 92 | 70% | -14.7 | -90.7 | 37.3 | 121 | -324 | -392 | 4529 | 9 | -16.2 | FAIL |
| 30 | put spread | target 0.9, stop none | 34.6 | 97 | 95% | 39.5 | 16.5 | 57.6 | 60 | -347 | -446 | 861 | 9 | -12.8 | PASS |
| 30 | iron condor | target 0.5, stop none | 32.2 | 97 | 97% | 63.1 | 34.4 | 79.9 | 79 | -426 | -544 | 989 | 6 | -14.2 | PASS |
| 45 | put spread | target 0.75, stop none | 46.6 | 59 | 100% | 53.7 | 50.7 | 58.0 | 54 | 0 | 11 | 0 | 8 | -19.6 | PASS |
| 45 | iron condor | target 0.5, stop 3 | 59.1 | 59 | 93% | 49.9 | -7.9 | 81.5 | 81 | -376 | -396 | 1294 | 8 | -9.9 | FAIL |

Every exit for the 14-day put spread (all entries):

| Target | Stop | Win | Avg $ | Half 1 | Half 2 | Worst |
|---|---|---|---|---|---|---|
| 0.25 | 1 | 79% | -4.3 | -3.8 | -4.7 | -230 |
| 0.25 | 2 | 91% | 5.0 | 2.9 | 7.1 | -230 |
| 0.25 | 3 | 95% | 8.4 | 6.4 | 10.5 | -342 |
| 0.25 | none | 98% | 15.6 | 14.8 | 16.5 | -451 |
| 0.5 | 1 | 70% | -3.3 | -2.3 | -4.4 | -230 |
| 0.5 | 2 | 85% | 5.5 | 4.6 | 6.3 | -231 |
| 0.5 | 3 | 91% | 11.3 | 8.1 | 14.5 | -342 |
| 0.5 | none | 97% | 19.9 | 17.4 | 22.3 | -464 |
| 0.75 | 1 | 60% | -9.3 | -6.2 | -12.3 | -230 |
| 0.75 | 2 | 77% | 1.9 | 1.2 | 2.6 | -329 |
| 0.75 | 3 | 85% | 8.1 | 11.7 | 4.6 | -376 |
| 0.75 | none | 94% | 22.2 | 28.5 | 15.9 | -464 |
| 0.9 | 1 | 57% | -9.3 | -4.9 | -13.7 | -230 |
| 0.9 | 2 | 74% | -1.6 | 2.7 | -5.8 | -329 |
| 0.9 | 3 | 82% | 6.2 | 13.3 | -0.7 | -376 |
| 0.9 | none | 93% | 26.7 | 36.4 | 17.2 | -464 |
| none | 1 | 49% | -17.7 | -7.5 | -27.8 | -230 |
| none | 2 | 64% | -19.2 | -2.2 | -35.9 | -329 |
| none | 3 | 76% | -8.4 | 7.2 | -23.8 | -425 |
| none | none | 90% | 20.6 | 34.4 | 7.0 | -464 |

## One-night dip, the call during the next session

| Days | Trades | Median gain at 09:35 | Median peak | Avg peak | Median time of peak | Peak in first 30 min | Median trough | Peak >=50% | Peak >=100% | Losers at 09:35 that later reached +25% | Winners at 09:35 that later fell to -50% |
|---|---|---|---|---|---|---|---|---|---|---|---|
| signal | 76 | 6% | 90% | 93% | 11:10 | 33% | -70% | 61% | 49% | 34% | 34% |
| every day | 985 | -16% | 38% | 64% | 10:45 | 38% | -85% | 45% | 34% | 27% | 36% |

| Exit (target, stop, latest time) | First half avg $ | Second half trades | Win | Avg $ | 95% low | Worst | Whole period avg $ |
|---|---|---|---|---|---|---|---|
| (2, 0.5, '12:00') | 103.4 | 39 | 51% | 110.3 | -3.2 | -355 | 106.9 |
| (None, 0.5, '12:00') | 100.8 | 39 | 49% | 86.3 | -17.8 | -355 | 93.3 |
| (2, None, '12:00') | 99.1 | 39 | 56% | 104.4 | -5.7 | -422 | 101.8 |
| (None, None, '09:35') | 35.5 | 39 | 56% | 82.2 | 12.0 | -355 | 59.5 |
| (None, None, '10:00') | 84.4 | 39 | 56% | 90.0 | -9.9 | -365 | 87.3 |
| (None, None, '12:00') | 96.5 | 39 | 54% | 79.0 | -31.5 | -422 | 87.5 |
| (None, None, '15:50') | 90.9 | 39 | 46% | 52.1 | -86.1 | -566 | 71.0 |
| (0.5, None, '15:50') | 73.0 | 39 | 64% | 74.4 | -11.1 | -566 | 73.7 |
| (1, 0.5, '15:50') | 76.1 | 39 | 49% | 70.5 | -49.3 | -355 | 73.2 |