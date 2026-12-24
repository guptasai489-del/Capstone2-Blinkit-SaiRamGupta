import pandas as pd

RAW_FILE = "orders_raw.csv"
STORES_FILE = "dark_stores.csv"


def clean(raw, stores):
    """Remove exact duplicates, remove test_01 records, and standardize city/cluster."""
    no_dups = raw.drop_duplicates().copy()
    no_tests = no_dups[no_dups["customer_id"] != "test_01"].copy()
    cleaned = no_tests.drop(columns=["city"]).merge(
        stores[["store_id", "city", "cluster"]],
        on="store_id",
        how="left",
    )
    cols = [
        "order_id",
        "customer_id",
        "store_id",
        "city",
        "cluster",
        "order_ts",
        "category",
        "items",
        "order_value_inr",
        "distance_km",
        "delivery_minutes",
        "status",
    ]
    return cleaned[cols]


def check(raw, cleaned):
    """Print reconciliation table matching A1 checkpoints."""
    raw_rows = len(raw)
    no_dups_rows = len(raw.drop_duplicates())
    dups_removed = raw_rows - no_dups_rows
    clean_rows = len(cleaned)
    tests_removed = no_dups_rows - clean_rows
    cancelled = int((cleaned["status"] == "cancelled").sum())
    delivered = int((cleaned["status"] == "delivered").sum())

    reconciliation = pd.DataFrame(
        [
            ("Raw rows", raw_rows),
            ("Exact duplicates removed", dups_removed),
            ("Test records removed (test_01)", tests_removed),
            ("Rows after cleaning", clean_rows),
            ("Cancelled", cancelled),
            ("Delivered", delivered),
        ],
        columns=["Metric", "Count"],
    )
    print("=== D3: Pipeline Reconciliation ===")
    print(reconciliation.to_string(index=False))


def summarize(cleaned):
    """Print overall compliance, compliance by city, and the worst cluster."""
    d = cleaned[cleaned["status"] == "delivered"].copy()
    d["on_time"] = (d["delivery_minutes"] <= 10).astype(int)

    overall_pct = 100.0 * d["on_time"].mean()
    print(f"\n=== D3: Summary Metrics ===")
    print(f"Overall: {len(d)} delivered, {int(d['on_time'].sum())} on-time, {overall_pct:.2f}%")

    by_city = (
        d.groupby("city", as_index=False)
        .agg(
            delivered_orders=("order_id", "count"),
            on_time_orders=("on_time", "sum"),
            compliance_pct=("on_time", lambda s: round(100.0 * s.mean(), 2)),
        )
        .sort_values("city")
    )
    print("\nCompliance by city:")
    print(by_city.to_string(index=False))

    by_cluster = (
        d.groupby(["city", "cluster"], as_index=False)
        .agg(
            delivered_orders=("order_id", "count"),
            late_orders=("on_time", lambda s: int((s == 0).sum())),
            compliance_pct=("on_time", lambda s: round(100.0 * s.mean(), 2)),
        )
        .sort_values("compliance_pct", ascending=True)
    )
    worst = by_cluster.iloc[0]
    print(
        f"\nWorst cluster: {worst['cluster']} ({worst['city']}) — "
        f"{int(worst['delivered_orders'])} delivered, {int(worst['late_orders'])} late, "
        f"{worst['compliance_pct']:.2f}% compliance"
    )


if __name__ == "__main__":
    raw_df = pd.read_csv(RAW_FILE)
    stores_df = pd.read_csv(STORES_FILE)
    clean_df = clean(raw_df, stores_df)
    check(raw_df, clean_df)
    summarize(clean_df)