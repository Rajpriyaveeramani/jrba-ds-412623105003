# A/B Test Memo: New One-Page Checkout
For: Mr.Senthil Kumar

## 1. Question
In August 2025 we showed the old checkout to half of our visitors and the new one-page checkout to the other half for 4 weeks. We want to know whether the new checkout makes (more / fewer) visitors place an order.

## 2. Was the test fair and big enough?
The split was fair. Group A had 12018 users and group B had 11982. The SRM p-value is 0.8162, which is (above / below) 0.01, so the visitors were divided (randomly / unevenly).
The test was big enough. We needed 10317 users per group, and we had about (12000 / 5000) in each group.

## 3. Results

| Measure | Old checkout (A) | New checkout (B) | Difference |
|---|---|---|---|
| Conversion | 3.88% | 4.63% | +0.75 points (95% CI +0.24 to +1.27) |
| Revenue per user | Rs 78.45 | Rs 81.56 | Rs 3.11 |
| p-value | | | 0.0038 (conversion), 0.5886 (revenue) |

Conversion went (up / down) by 0.75 points. The p-value 0.0038 is (below / above) 0.05, so this is (likely real / probably chance). Revenue per user is only Rs 3.11 higher and its p-value is 0.5886, so we (can / cannot) say it truly improved.

## 4. Segments

| Device | A conversion | B conversion | Difference | p-value | After Bonferroni |
|---|---|---|---|---|---|
| Android | 3.43% | 4.70% | +1.26 | 0.0001 | 0.0003 |
| Desktop | 4.46% | 5.29% | +0.83 | 0.1343 | 0.4029 |
| iOS | 4.63% | 3.31% | -1.32 | 0.0384 | 0.1152 |

Android improved clearly. Desktop improved but (is / is not) clear after correction. iOS looks worse, but we checked 3 devices, so one of them can look different by chance. After Bonferroni the iOS p-value becomes 0.1152, which is (above / below) 0.05, so we (should / should not) trust the iOS drop on its own.

## 5. Recommendation
I recommend that we (roll out / not roll out) the new checkout because conversion went up by 0.75 points and the whole confidence interval is above zero. We should keep watching conversion on iOS, and next we should measure revenue per order. 

## 6. Limits
1. Revenue per user did not clearly improve, because the 3.11 difference could be just chance (p = 0.5886).
2. The test ran for only 4 weeks.
3. We did not plan the device comparison before the test, so with 3 devices, one of them can look different just by chance.