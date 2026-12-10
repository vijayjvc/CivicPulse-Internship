import pandas as pd

source = "data/clean/validated_dockets.parquet"
output = "CivicPulse_Analysis_Workbook_Reconciled.xlsx"

df = pd.read_parquet(source)
df = df[df["eligible"] == True].copy()

df["status"] = df["status"].astype("string").str.strip().str.upper()
df["restore_hours"] = pd.to_numeric(df["restore_hours"], errors="coerce")

df["closed"] = df["status"].eq("CLOSED")
df["open_or_in_progress"] = df["status"].isin(["OPEN", "IN PROGRESS"])

# Restoration-duration statistics use eligible CLOSED records only.
df["valid_closed_hours"] = df["restore_hours"].where(
    df["closed"] & df["restore_hours"].ge(0)
)

monthly = df.groupby("month", as_index=False).agg(
    dockets=("month", "size"),
    closed=("closed", "sum"),
    open_or_in_progress=("open_or_in_progress", "sum"),
    median_restore_hours=("valid_closed_hours", "median"),
    p90_restore_hours=("valid_closed_hours", lambda x: x.quantile(0.90))
)
monthly[["median_restore_hours", "p90_restore_hours"]] = (
    monthly[["median_restore_hours", "p90_restore_hours"]].round(2)
)

category = (
    df.groupby("nature").size()
    .reset_index(name="dockets")
    .sort_values("dockets", ascending=False)
)

subdivision = df.groupby("subdivision", as_index=False).agg(
    dockets=("subdivision", "size"),
    closed=("closed", "sum"),
    open_or_in_progress=("open_or_in_progress", "sum")
).sort_values("dockets", ascending=False)

# Audit figures are labelled by what the available data actually supports.
audit = pd.DataFrame([
    ["Raw rows received", 36518, "Reported source-file total; all 12 monthly files."],
    ["Unique docket IDs after deduplication", 35450, "Previously reported deduplicated total."],
    ["Duplicate docket rows set aside", 1068, "Difference between raw rows and deduplicated IDs."],
    ["Validated records", 35147, "Rows in the current validated Parquet dataset."],
    ["Quarantined records", 303, "Previously reported validation quarantine total."],
    ["Eligible records", len(df), "Current validated dataset; used for business summaries."],
    ["TEST records", int(df["is_test"].fillna(False).astype(bool).sum()), "Count in current validated dataset."],
    ["Out-of-scope records", int(df["out_of_scope"].fillna(False).astype(bool).sum()), "Count in current validated dataset; not assumed to mean billing only."],
    ["Invalid-close flags in validated data", int(df["invalid_close"].fillna(False).astype(bool).sum()), "Count in current validated dataset; quarantined rows are not included."],
    ["Eligible records with unallocated subdivision", int(df["subdivision"].astype("string").str.strip().str.upper().eq("UNALLOCATED").sum()), "Retained in the eligible business summary."],
    ["Records with blank feeder code", int(df["feeder_blank"].fillna(False).astype(bool).sum()), "Current validated dataset; limits feeder-event grouping."]
], columns=["Check", "Count", "Handling / note"])

with pd.ExcelWriter(output, engine="openpyxl") as writer:
    monthly.to_excel(writer, sheet_name="Monthly Summary", index=False)
    category.to_excel(writer, sheet_name="Category Summary", index=False)
    subdivision.to_excel(writer, sheet_name="Subdivision Summary", index=False)
    audit.to_excel(writer, sheet_name="Data Quality Audit", index=False)

    for ws in writer.book.worksheets:
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for column_cells in ws.columns:
            width = min(max(len(str(cell.value or "")) for cell in column_cells) + 2, 55)
            ws.column_dimensions[column_cells[0].column_letter].width = width

print("RECONCILED WORKBOOK CREATED:", output)
print("Eligible:", len(df))
print("Monthly total:", int(monthly["dockets"].sum()))
print("Category total:", int(category["dockets"].sum()))
print("Subdivision total:", int(subdivision["dockets"].sum()))
print("Closed:", int(df["closed"].sum()))
print("Open / In Progress:", int(df["open_or_in_progress"].sum()))
