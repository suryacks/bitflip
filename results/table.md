| bit | role | flips | no change | different, fluent | broken |
|---|---|---|---|---|---|
| 15 | sign | 300 | 300 | 0 | 0 |
| 14 | exponent | 300 | 32 | 0 | 268 |
| 13 | exponent | 300 | 300 | 0 | 0 |
| 12 | exponent | 300 | 300 | 0 | 0 |
| 11 | exponent | 300 | 300 | 0 | 0 |
| 10 | exponent | 300 | 300 | 0 | 0 |
| 9 | exponent | 300 | 300 | 0 | 0 |
| 8 | exponent | 300 | 300 | 0 | 0 |
| 7 | exponent | 300 | 300 | 0 | 0 |
| 6 | mantissa | 300 | 300 | 0 | 0 |
| 5 | mantissa | 300 | 300 | 0 | 0 |
| 4 | mantissa | 300 | 300 | 0 | 0 |
| 3 | mantissa | 300 | 300 | 0 | 0 |
| 2 | mantissa | 300 | 300 | 0 | 0 |
| 1 | mantissa | 300 | 300 | 0 | 0 |
| 0 | mantissa | 300 | 300 | 0 | 0 |

300 weights, 4800 flips: {'no change': 4532, 'broken': 268}
bit 14 broke the model in 268/300 weights; 268/300 of those with |w| < 2

bit 14 by tensor type (broken / flips):
  up_proj: 71/71 broken, 0 fluent, 0 no change
  gate_proj: 55/57 broken, 0 fluent, 2 no change
  embedding (tied with output): 51/55 broken, 0 fluent, 4 no change
  down_proj: 55/55 broken, 0 fluent, 0 no change
  o_proj: 23/23 broken, 0 fluent, 0 no change
  q_proj: 1/15 broken, 0 fluent, 14 no change
  k_proj: 0/12 broken, 0 fluent, 12 no change
  v_proj: 12/12 broken, 0 fluent, 0 no change
