# 20-minute AI walkthrough preparation

Read the code and rerun the pipeline yourself before the interview. Avoid memorizing without understanding. The assessment explicitly allows AI tools; disclose what AI helped with.

## Opening: 60 seconds
I built an end-to-end analysis of the Zippto Night Owl launch, using Python for cleaning and preparation, SQLite for all twelve business questions, SciPy for experiment analysis and Streamlit for interactive reporting. I first standardized the mixed timezones and city names, verified and removed duplicate order IDs, filtered test and cancelled orders, and attached refunds to the original delivered orders. The key finding is that night orders lose INR 21.52 per order despite strong repeat behavior. Free delivery increased night orders per assigned user by 14.85% but the lift faded and margin worsened, so I recommend a targeted pilot rather than broad expansion.

## 1. Why normalize time first?
The midnight boundary is an IST business window. A timestamp 2026-09-27T20:00:00Z is 2026-09-28 01:30 IST. Treating it as local time would misclassify it as a day order and pre-launch. App timestamps are already IST. I use the source and Z suffix to check the rule.

## 2. Why deduplicate by order ID, not every column?
The same order appears as a different local city spelling or time representation. Exact-row checks catch 1,133 duplicates, but there are 3,702 repeated IDs. I normalize city and time fields; verify all remaining business fields agree; then retain one row per order ID. Refunds have an independent -R suffix, so they are not duplicate deliveries.

## 3. How did you handle refunds?
Each REFUNDED record is a negative GMV event. I strip the -R suffix, group absolute refund values by parent ID, then left-join onto delivered orders. I do not count refund rows as additional orders. Net GMV is GMV minus refund. All refund parent IDs resolve.

## 4. How do you calculate contribution?
The provided sheet says net revenue = 22% x (GMV - discount) + delivery fee. Subtract hourly rider cost and INR 7 packaging. Night uses INR 58 rider cost and an additional INR 2,300 for every night-enabled store-night. I create the store calendar before joining orders; 16 stores x 56 nights = 896 store-nights, INR 2,060,800. No empty nights were observed, but the logic covers them. Full night cost is subtracted from the period totals. Primary night margin = -21.52/order. A refund-adjusted sensitivity is -24.36/order, reinforcing the decision.

## 5. Why not just take the average of store-level margins?
Stores have different volumes. A simple average assigns equal weight to small and large stores. Sum margins and divide by total orders gives the correct order-weighted company metric. For active store-nights, allocation equals fixed cost divided by orders in that store-night, and the full total reconciles to the calendar.

## 6. Why all assigned users?
Treatment was assigned at the customer level. Filtering to active customers would exclude zero orders and bias the frequency estimate. Control is 13,589 / 20,902 = 0.650129. Free is 15,754 / 21,098 = 0.746706. Relative lift = (free / control - 1) x 100 = 14.855%.

## 7. What is the 95% confidence interval and p-value?
Our frequency difference is 0.0966 orders per user; 95% CI is 0.0670 to 0.1262. p=1.64e-10 under the null of no difference. The interval excludes zero. The conversion difference is 0.353 percentage points, not statistically significant. The primary frequency result shows demand impact, not profitability.

## 8. How did you check randomization?
I compare assignment counts against a 50/50 split (chi-square, p=0.339), city distribution (p=0.492) and pre-launch orders/GMV per user using standardized mean differences. Tiny differences are reassuring, but randomization checks cannot prove zero bias.

## 9. Why use a user-level delta method for AOV and margin per order?
A customer can have multiple correlated orders. Treating each order as an independent observation could underestimate uncertainty. I aggregate numerator and denominator per user and estimate the variance of their ratio using the delta method. Allocated shared store costs can still induce dependence, so margin intervals should be interpreted cautiously.

## 10. Why can the experiment result be wrong?
Shared stores and households may introduce interference. Eight weeks may not represent long-run behavior. The treatment may change order mix. We measure delivered-order outcomes, not app sessions. The fixed store cost is not independently randomized and its allocation is not the marginal impact of a policy change.

## 11. What is the novelty effect?
Frequency lift falls from 36.57% in week 9 to about zero in week 16. The early-versus-late comparison is computed per assigned user: difference of weekly treatment effects is -0.01192 orders/user/week, p=5.47e-9. This supports fading demand uplift.

## 12. What should the company do?
Stop blanket free delivery, prioritize Bengaluru and Mumbai for a controlled pilot, reassess store coverage in Hyderabad and Gurugram, and track contribution, retention, SLA and refund metrics. Do not claim the night launch caused retention: the randomized intervention was fee waiver, not the launch.

## 13. How did AI help, and where was it wrong?
AI helped develop code, SQL, statistical logic and the UI. The initial exact-row duplicate check only found 1,133 rows, missing representations of the same ID in different source formats. Comparing IDs after normalization found 3,702 duplicate rows. The project verifies invariants and cross-checks the dashboard against SQL. Review these checks yourself before stating what *you* validated.

## 14. How do dashboard filters work?
The dashboard loads cleaned post-launch facts. It filters city, local hour band, week, experiment group and store. KPI calculations use the resulting rows. The full-cohort experiment tab preserves original assignment denominators and is explicitly labeled. Repeat rates depend on the filter scope; selecting night-only produces the official answer.

## Practice independently
- Explain how `pd.to_datetime`, boolean masks, groupby, merge, and merge validation work.
- Explain why SQL uses LEFT JOIN for Q12, CTEs for Q6/Q7/Q8, and DENSE_RANK for Q2.
- Recalculate Q6 and Q12 using a calculator.
- Re-run test_project.py and describe every assertion.
