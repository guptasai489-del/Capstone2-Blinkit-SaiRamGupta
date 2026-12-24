import math
import pandas as pd


def welch_ci(a, b):
    """Return gap (mean a - mean b), SE, lower 95% CI, upper 95% CI."""
    n1, n2 = len(a), len(b)
    m1, m2 = a.mean(), b.mean()
    s1, s2 = a.std(ddof=1), b.std(ddof=1)
    gap = m1 - m2
    se = math.sqrt((s1 ** 2) / n1 + (s2 ** 2) / n2)
    return gap, se, gap - 1.96 * se, gap + 1.96 * se


def main():
    df = pd.read_csv("orders_clean.csv")
    d = df[df["status"] == "delivered"].copy()
    d["hour"] = pd.to_datetime(d["order_ts"]).dt.hour
    d["is_late"] = (d["delivery_minutes"] > 10).astype(int)
    d["is_evening"] = d["hour"].between(19, 21)
    d["day_part"] = pd.cut(
        d["hour"],
        bins=[6, 10, 14, 18, 21, 23],
        labels=["Morning (07-10)", "Midday (11-14)", "Afternoon (15-18)", "Evening (19-21)", "Night (22-23)"],
    ).astype(str)

    overall_late_rate = d["is_late"].mean()
    overall_comp = 100 * (1 - overall_late_rate)

    print("=== A3: Pandas Baseline Check ===")
    print(f"Overall: {len(d)} delivered, {int((d['is_late']==0).sum())} on-time, {overall_comp:.2f}%")
    city_tbl = d.groupby("city", as_index=False).agg(
        delivered_orders=("order_id", "count"),
        on_time_orders=("is_late", lambda s: int((s == 0).sum())),
        compliance_pct=("is_late", lambda s: round(100 * (1 - s.mean()), 2)),
    )
    print(city_tbl.to_string(index=False))

    print("\n=== B3: Compliance by Category ===")
    cat_tbl = (
        d.groupby("category", as_index=False)
        .agg(
            delivered_orders=("order_id", "count"),
            late_orders=("is_late", "sum"),
            compliance_pct=("is_late", lambda s: round(100 * (1 - s.mean()), 2)),
        )
        .sort_values("compliance_pct")
    )
    print(cat_tbl.to_string(index=False))

    weakest_two = cat_tbl["category"].head(2).tolist()
    print(f"\nTwo weakest categories: {weakest_two}")
    w_df = d[d["category"].isin(weakest_two)].copy()

    print("\n--- B3 Split by City ---")
    print(
        w_df.groupby(["category", "city"], as_index=False)
        .agg(orders=("order_id", "count"), compliance_pct=("is_late", lambda s: round(100 * (1 - s.mean()), 2)))
        .to_string(index=False)
    )

    print("\n--- B3 Split by Evening vs Other Hours ---")
    w_df["period"] = w_df["is_evening"].map({True: "Evening (19-21)", False: "Other hours"})
    print(
        w_df.groupby(["category", "period"], as_index=False)
        .agg(orders=("order_id", "count"), compliance_pct=("is_late", lambda s: round(100 * (1 - s.mean()), 2)))
        .to_string(index=False)
    )

    print("\n=== B4: Top 3 Bottleneck Patterns (Excess Late Orders) ===")
    print(f"Overall late rate: {overall_late_rate:.6f} ({100*overall_late_rate:.2f}%)")

    def family_excess(group_cols, family_name):
        g = d.groupby(group_cols, as_index=False).agg(
            orders=("order_id", "count"),
            late_orders=("is_late", "sum"),
            compliance_pct=("is_late", lambda s: round(100 * (1 - s.mean()), 2)),
        )
        g["excess_late_orders"] = (g["late_orders"] - g["orders"] * overall_late_rate).round(2)
        g["family"] = family_name
        return g.sort_values("excess_late_orders", ascending=False)

    f_dp = family_excess(["day_part"], "day-part")
    f_cl = family_excess(["cluster"], "cluster")
    f_cc = family_excess(["city", "category"], "city x category")

    top3 = pd.concat(
        [
            f_dp.head(1).assign(segment=lambda x: x["day_part"]),
            f_cl.head(1).assign(segment=lambda x: x["cluster"]),
            f_cc.head(1).assign(segment=lambda x: x["city"] + " | " + x["category"]),
        ],
        ignore_index=True,
    )[["family", "segment", "orders", "late_orders", "compliance_pct", "excess_late_orders"]]
    top3 = top3.sort_values("excess_late_orders", ascending=False).reset_index(drop=True)
    print(top3.to_string(index=False))

    print("\n=== B5: Evidence Check (95% CI on mean delivery_minutes gap) ===")
    checks = [
        ("Evening (19-21) vs other day-parts", d[d["is_evening"]]["delivery_minutes"], d[~d["is_evening"]]["delivery_minutes"]),
        ("Whitefield vs other clusters", d[d["cluster"] == "Whitefield"]["delivery_minutes"], d[d["cluster"] != "Whitefield"]["delivery_minutes"]),
        (
            "Mumbai F&V vs other Mumbai categories",
            d[(d["city"] == "Mumbai") & (d["category"] == "Fruits & Vegetables")]["delivery_minutes"],
            d[(d["city"] == "Mumbai") & (d["category"] != "Fruits & Vegetables")]["delivery_minutes"],
        ),
        (
            "Ice Cream & Frozen vs Grocery & Staples (All hours)",
            d[d["category"] == "Ice Cream & Frozen"]["delivery_minutes"],
            d[d["category"] == "Grocery & Staples"]["delivery_minutes"],
        ),
        (
            "Ice Cream & Frozen vs Grocery & Staples (Outside Evening)",
            d[(d["category"] == "Ice Cream & Frozen") & (~d["is_evening"])]["delivery_minutes"],
            d[(d["category"] == "Grocery & Staples") & (~d["is_evening"])]["delivery_minutes"],
        ),
    ]
    for label, a, b in checks:
        gap, se, lo, hi = welch_ci(a, b)
        includes_zero = lo <= 0 <= hi
        print(f"{label}: gap={gap:+.3f} min | SE={se:.3f} | 95% CI=[{lo:+.3f}, {hi:+.3f}] | includes_zero={includes_zero}")


if __name__ == "__main__":
    main()