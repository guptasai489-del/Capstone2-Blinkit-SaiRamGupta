## A4. Stakeholders

**Interest-versus-Influence Grid:**

| Quadrant | Roles | Action |
| :--- | :--- | :--- |
| **High Influence, High Interest** | Regional operations director, City operations heads | **Manage closely:** Share weekly SLA diagnostic updates, top 3 bottleneck trends, and review action plans together. |
| **High Influence, Low Interest** | Finance | **Keep satisfied:** Send concise monthly summaries on SLA trends and cost/order-value impact without operational clutter. |
| **Low Influence, High Interest** | Dark-store managers | **Keep informed:** Provide store-level compliance numbers, peak-hour alerts, and practical operational takeaways. |
| **Low Influence, Low Interest** | Data team | **Monitor / Consult:** Align on data definitions, SQL logic, and pipeline refreshes as needed. |

**Ask / Need / Build:**

| Ask | Need | Build |
| :--- | :--- | :--- |
| Find out why the share of orders delivered within 10 minutes is falling in Mumbai and Bengaluru. | Prioritize peak-hour and cluster-level interventions to bring city SLA compliance back toward the 90% target. | Cleaned dataset (`orders_clean.csv`), SQL/pandas diagnostic breakdown of the top 3 bottlenecks, confidence intervals, and a regional Tableau dashboard spec (`dashboard_spec.md`). |

**Need Sentence:**
The **regional operations director** needs to **review the top 3 delivery bottlenecks across cities, clusters, and day-parts** **weekly** so that **operations teams can target fixes and move SLA compliance back toward the 90% target**.




## D1. First-Read Prompt

**Task:** Perform a structured first-read audit of `orders_raw.csv` before any cleaning or modeling.

**Context:** Columns are `order_id` (text), `customer_id` (text), `store_id` (text), `city` (text with possible spelling variants), `order_ts` (timestamp), `category` (text), `items` (integer), `order_value_inr` (integer, INR), `distance_km` (float), `delivery_minutes` (float, blank when cancelled), and `status` (`delivered` or `cancelled`). An order is on time when `delivery_minutes <= 10`.

**Constraints:** Use only the listed columns. Compute every figure with Python/pandas or SQL code (never estimate). State assumptions explicitly instead of guessing, and clearly flag whenever a requested metric cannot be computed from this data.

**Format:** Return: (1) row count, column count, and date range; (2) a column profile (type, nulls, sample/distinct values); (3) data quality issues (duplicates, test records, city variants); (4) three headline numbers with the exact code used; and (5) clarifying questions for the data owner.





## D2. Audit a Draft

| # | Quoted Claim | Correct Statement / Figure | Proof (SQL / pandas) | Error Type |
| :--- | :--- | :--- | :--- | :--- |
| 1 | "The file holds 20,702 orders from 2 to 29 November 2026." | Raw file holds `20,702` *rows*, which include `240` exact duplicates and `30` test records (`test_01`); after cleaning there are `20,432` orders (`19,772` delivered, `660` cancelled). | `len(raw.drop_duplicates().query("customer_id != 'test_01'"))` -> `20432` | Data quality / uncleaned count |
| 2 | "Mumbai delivered 3,380 orders." | Mumbai delivered **`9,947`** orders after standardizing city spelling variants (`Mumbai`, `mumbai`, `Mumbai `). | `SELECT COUNT(*) FROM orders_clean WHERE status='delivered' AND city='Mumbai'` -> `9947` | String mismatch / spelling variants ignored |
| 3 | "Average customer satisfaction is 4.2 out of 5 across all clusters." | Cannot be computed — there is **no customer satisfaction/rating column** in the dataset. | `list(pd.read_csv('orders_raw.csv').columns)` -> no rating/satisfaction column | Hallucinated column / fabricated metric |
| 4 | "The average delivery takes 7.7 minutes, so the 10-minute promise is met for almost every order." | Even if mean is under 8 minutes, **15.74%** (`3,113` of `19,772`) of delivered orders are **late** (`> 10` min), so overall compliance is only **`84.26%`**, not "almost every order." | `SELECT ROUND(100.0 * SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) / COUNT(*), 2) FROM orders_clean WHERE status='delivered'` -> `15.74` | Misleading average / ignores tail misses |
| 5 | "The fastest delivery took 1.0 minute, a new record." | The `1.0` minute deliveries belong to the **30 fake test records** (`customer_id = 'test_01'`), not real customer orders. | `raw[raw['customer_id']=='test_01']['delivery_minutes'].unique()` -> `[1.0]` | Test data contamination |
| 6 | "Compliance fell from 86.5% in week 1 to 81.3% in week 4, a 12-point drop." | From **`86.51%`** (Week 1) to **`81.26%`** (Week 4) is a **`5.25` percentage-point drop**, not 12 points. | `86.51 - 81.26` -> `5.25` | Arithmetic error |
| 7 | "Late deliveries are caused by a shortage of riders." | **Cause unknown** from this dataset; there are no rider, staffing, or weather columns to prove causation. | `list(pd.read_csv('orders_raw.csv').columns)` -> no rider/staffing column | Unsupported causal claim |
| 8 | "Delays are skyrocketing everywhere, so the worst cluster should be closed." | Delays are **not** everywhere: Morning, Midday, Afternoon, and Night are all **above 92%**; misses concentrate in Evening (`70.26%`) and `Whitefield` (`74.46%`). Closing a cluster is an unjustified overreaction. | `sql/02_time_of_day.sql` & `sql/03_clusters.sql` outputs | Overgeneralization / unsupported recommendation |


## E1. Decision Memo

**To:** Regional Operations Director  
**From:** Regional Operations Analytics Team  
**Period:** 2–29 November 2026 (`19,772` delivered orders)

### Decision Required
Approve targeted pilot interventions for Evening (`19–21`), `Whitefield` (Bengaluru), and `Fruits & Vegetables` (Mumbai) to move city SLA compliance back toward the **90%** target.

### What We Found
Overall SLA compliance is **84.26%** (`16,659` of `19,772` delivered orders within 10 minutes), **5.74 percentage points** below the **90%** target. Bengaluru stands at **84.92%** and Mumbai at **83.60%**. Performance fell from **86.51%** in Week 1 to **81.26%** in Week 4 (**-5.25 pp**).

Three patterns drive the shortfall:
1. **Evening (`19–21`)** is **70.26%** vs. **>92%** in all other day-parts (`+2.077 min` gap; 95% CI `[+2.001, +2.153]`).
2. **Whitefield** is **74.46%** vs. **88.31%–88.53%** in the other Bengaluru clusters (`+1.342 min` gap; 95% CI `[+1.233, +1.450]`).
3. **Mumbai | Fruits & Vegetables** is **74.34%** vs. **85.99%** in Bengaluru (`+1.326 min` gap vs. other Mumbai categories; 95% CI `[+1.201, +1.451]`).

By contrast, **Ice Cream & Frozen** is **not** a standalone bottleneck: outside Evening, its gap versus Grocery & Staples is **-0.110 min** (95% CI `[-0.245, +0.024]`, includes zero) and compliance is **93.67%**. For all three bottlenecks, **cause unknown** because the dataset has no rider, weather, or staffing columns.

### Evidence

| Rank | Family | Segment | Orders | Late Orders | Compliance | Excess Late Orders | Benchmark Comparison (95% CI) |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| 1 | Day-part | Evening (`19–21`) | 7,387 | 2,197 | 70.26% | 1,033.95 | `+2.077 min` `[+2.001, +2.153]` vs. other day-parts |
| 2 | Cluster | Whitefield (Bengaluru) | 2,478 | 633 | 74.46% | 242.85 | `+1.342 min` `[+1.233, +1.450]` vs. other clusters |
| 3 | City × Category | Mumbai \| Fruits & Vegetables | 1,968 | 505 | 74.34% | 195.15 | `+1.326 min` `[+1.201, +1.451]` vs. other Mumbai categories |

### Recommendation
* **Audit** Evening (`19–21`) store prep and dispatch logs across both cities — **Owner:** City Operations Heads | **Due:** 10 January 2027.
* **Review** `Whitefield` catchment radius (`>1.5 km` orders) and dispatch flow — **Owner:** Bengaluru Operations Head | **Due:** 12 January 2027.
* **Inspect** `Fruits & Vegetables` picking and packing workflow in Mumbai stores — **Owner:** Mumbai Operations Head | **Due:** 12 January 2027.

### Next Steps
Track weekly SLA compliance by day-part, cluster, and distance bucket during the operations review using the dashboard specified in `dashboard_spec.md`.

### Limitations
This dataset is synthetic and contains no rider availability, weather, traffic, or dark-store staffing columns. Operational root causes cannot be proved from this file alone and require local floor checks.

---

## E2. Explainer (For Dark-Store Managers)

**What "84% compliance" means:**  
Out of every 100 delivered orders, about **84** reached the customer in **10 minutes or less**, and about **16** arrived late. Our target is **90** out of every 100.

**Why an average under 8 minutes is misleading:**  
An average mixes fast morning orders with slow evening orders. Even if the typical order takes around 7–8 minutes, a big rush of slow orders after 7 PM still pushes **16 out of 100** customers past the 10-minute promise. Averages hide those misses.

**What a 95% confidence interval tells you:**  
It gives a realistic range for the true time gap between two groups (for example, Evening vs. the rest of the day). If the range stays completely above zero (like **+2.0 to +2.2 minutes**), we can be confident the delay is real and not just a lucky or unlucky week. If the range includes zero, the two groups are effectively tied—which is why Ice Cream & Frozen outside Evening is not actually a problem.

---

## E3. Extension — X1: Distance Buckets

**SQL File:** `sql/04_distance_extension.sql`

**All Delivered Orders:**

| Distance Bucket | Delivered Orders | Late Orders | Compliance (%) |
| :--- | ---: | ---: | ---: |
| 1. Under 1.0 km | 10,339 | 926 | 91.04% |
| 2. 1.0 to 1.5 km | 5,545 | 997 | 82.02% |
| 3. Over 1.5 km | 3,888 | 1,190 | 69.39% |

**Excluding Whitefield:**

| Distance Bucket | Delivered Orders | Late Orders | Compliance (%) |
| :--- | ---: | ---: | ---: |
| 1. Under 1.0 km | 10,023 | 894 | 91.08% |
| 2. 1.0 to 1.5 km | 4,822 | 889 | 81.56% |
| 3. Over 1.5 km | 2,449 | 697 | 71.54% |

**Conclusion:**  
**Distance is a bottleneck in its own right.** Even after removing the weakest cluster (`Whitefield`), SLA compliance drops sharply from **91.08%** (`Under 1.0 km`) to **81.56%** (`1.0 to 1.5 km`) and **71.54%** (`Over 1.5 km`). Removing Whitefield only improves the `Over 1.5 km` bucket by **2.15 percentage points** (`69.39%` → `71.54%`), confirming that longer delivery distance independently lowers on-time performance across the entire network.