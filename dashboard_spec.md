# Dashboard Specification: Blinkit Quick-Commerce Delivery SLA Diagnostic

This specification describes the regional operations Tableau dashboard in text form . All figures are from the cleaned, delivered orders dataset (`19,772` delivered orders, `2–29 November 2026`).

---

## C1. Five Worksheets

| # | Worksheet | Question Answered | Chart Type | Columns Shelf | Rows Shelf | Marks (Colour) | Filters | Values Shown |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **SLA Compliance KPI** | What is overall SLA compliance against the 90% target? | Big Number (KPI Card) | *(none)* | *(none)* | Text: `SUM(on_time) / COUNT(order_id)` formatted as `%`; Colour: Red (`< 90%`), Green (`>= 90%`) | `status = 'delivered'`, City filter (all sheets) | **84.26%** (`16,659 / 19,772`), Target **90.00%**, Gap **-5.74 pp** |
| 2 | **Compliance by Week** | Is SLA compliance improving or falling over the 4 weeks? | Line Chart | `week_num` (Weeks 1–4) | `compliance_pct` | Line + circle markers; Reference line at **90%** (dashed grey) | `status = 'delivered'`, City filter | W1: **86.51%**, W2: **85.52%**, W3: **83.73%**, W4: **81.26%** |
| 3 | **Compliance by Day-Part** | Which time of day drives delivery misses? | Horizontal Bar Chart | `compliance_pct` | `day_part` (sorted ascending) | Bar colour: Red (`< 90%`), Green (`>= 90%`); Label: `compliance_pct` and `excess_late_orders` | `status = 'delivered'`, City filter | Evening (19–21): **70.26%**, Morning: **92.19%**, Midday: **92.62%**, Afternoon: **92.83%**, Night: **92.89%** |
| 4 | **Compliance by Cluster** | Which dark-store clusters miss the 90% target the most? | Horizontal Bar Chart | `compliance_pct` | `cluster` (sorted by `excess_late_orders` desc) | Bar colour: Green (`>= 90%`), Red (`< 90%`); Label: `compliance_pct` and `late_orders` | `status = 'delivered'`, City filter, Top-N parameter (`3–8`, default `5`) | Whitefield: **74.46%**, Lower Parel: **83.43%**, Andheri West: **83.62%**, Powai: **83.66%**, Bandra: **83.72%**, Koramangala: **88.31%**, Indiranagar: **88.50%**, HSR Layout: **88.53%** |
| 5 | **Compliance by Category** | Which product categories miss SLA compliance? | Horizontal Bar Chart | `compliance_pct` | `category` (sorted ascending) | Bar colour: Red (`< 90%`), Green (`>= 90%`); Reference line at **90%** | `status = 'delivered'`, City filter | Fruits & Vegetables: **80.07%**, Ice Cream & Frozen: **83.07%**, Personal Care & Household: **84.82%**, Grocery & Staples: **85.56%**, Dairy & Bakery: **85.95%**, Snacks & Beverages: **86.06%** |

---

## C2. Interactivity

1. **Global City Filter:** Single-select / multi-select dropdown for `city` (`All`, `Bengaluru`, `Mumbai`), applied to **all five worksheets** so regional and city heads can toggle views seamlessly.
2. **Top-N Parameter (Cluster Chart):**
   * **Name:** `Top N Clusters`
   * **Data Type:** Integer
   * **Current Value:** `5`
   * **Range:** Minimum `3`, Maximum `8`, Step `1`
   * **Logic:** Keeps the top `N` clusters ranked descending by `excess_late_orders` (calculated via `late_orders - orders * overall_late_rate`).
3. **Annotations:**
   * **Mark Annotation (on `Compliance by Cluster`, Whitefield bar):**
     * *Text:* `"Whitefield stands out in Bengaluru at 74.46% (242.85 excess late orders vs. overall rate)."`
     * *Refers to:* Whitefield cluster mark (`2,478` orders, `633` late, `74.46%`).
   * **Point Annotation (on `Compliance by Week`, Week 4 point):**
     * *Text:* `"Week 4 fell to 81.26% — down 5.25 pp from Week 1 (86.51%)."`
     * *Refers to:* Week 4 data point (`iso_week = 47`, `4,941` orders, `81.26%`).
   * **Area Annotation (on `Compliance by Day-Part`, Evening 19–21 bar):**
     * *Text:* `"Evening (19–21) is the largest bottleneck: 70.26% compliance and 1,033.95 excess late orders, while all other day-parts exceed 90%."`
     * *Refers to:* Evening (19–21) region (`7,387` orders, `2,197` late).

---

## C3. Layout and Refresh

**Canvas Size:** `1200 × 768` pixels (fixed size).

**Component Placement Order (top to bottom, left to right):**
1. **Header Bar & Global Controls (`y = 0–72`):** Dashboard title, period (`2–29 Nov 2026`), `City` filter, and `Top N Clusters` parameter — anchors context and lets users slice every chart first.
2. **KPI Card (`y = 80–180`, top-left):** `SLA Compliance KPI` (`84.26%` vs `90%` target) — gives executives the headline verdict in one glance.
3. **Weekly Trend (`y = 80–180`, top-right):** `Compliance by Week` — immediately shows whether performance is improving or worsening over time.
4. **Day-Part Chart (`y = 195–470`, middle-left):** `Compliance by Day-Part` — exposes the single largest bottleneck (`Evening 19–21`) right below the headline.
5. **Cluster Chart (`y = 195–470`, middle-right):** `Compliance by Cluster` (Top-N) — pairs the time pattern with geographic concentration (`Whitefield`).
6. **Category Chart (`y = 485–750`, bottom full-width):** `Compliance by Category` — provides supporting category diagnosis (`Mumbai Fruits & Vegetables` vs. overall) at the detail layer.

**Recommended Refresh Frequency:** **Daily** (once every morning after the previous day's order log closes, e.g., 06:00 IST).  
**Cost Reason (Why Not Real-Time):** Real-time streaming refresh requires live warehouse connections, higher compute/query spend, and constant pipeline monitoring, while this dashboard is built for weekly/daily regional operations reviews rather than minute-by-minute rider dispatch.