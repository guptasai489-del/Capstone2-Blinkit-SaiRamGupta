import pandas as pd


def main():
    raw = pd.read_csv("orders_raw.csv")
    stores = pd.read_csv("dark_stores.csv")

    raw_rows = len(raw)

    # 1. Remove exact duplicate rows
    no_dups = raw.drop_duplicates().copy()
    dups_removed = raw_rows - len(no_dups)

    # 2. Remove test records (customer_id == 'test_01')
    no_tests = no_dups[no_dups["customer_id"] != "test_01"].copy()
    tests_removed = len(no_dups) - len(no_tests)

    # 3. Replace city from dark_stores.csv via merge on store_id and add cluster
    clean = no_tests.drop(columns=["city"]).merge(
        stores[["store_id", "city", "cluster"]],
        on="store_id",
        how="left",
    )

    # Keep a clean, consistent column order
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
    clean = clean[cols]

    # Save cleaned dataset
    clean.to_csv("orders_clean.csv", index=False)

    clean_rows = len(clean)
    cancelled = int((clean["status"] == "cancelled").sum())
    delivered = int((clean["status"] == "delivered").sum())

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

    print("=== A1: Data Cleaning Reconciliation ===")
    print(reconciliation.to_string(index=False))
    print("\nDistinct cities after cleaning:", sorted(clean["city"].unique().tolist()))
    print("Distinct clusters after cleaning:", len(clean["cluster"].unique()))
    print("Saved orders_clean.csv")


if __name__ == "__main__":
    main()