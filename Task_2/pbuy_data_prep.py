import pandas as pd
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RAW  = os.path.join(HERE, "_select_ci_Title_ci_Artiste_ci_Rank_ci_WeeksOnChart_c_Category_c_202605281627.csv")

# PBUY first appeared on radio June 23 2022 — use as release anchor
RELEASE_DATE = pd.Timestamp("2022-06-23")


# ── 1. LOAD ───────────────────────────────────────────────────────────────────
df = pd.read_csv(RAW)
df["DateCreated"] = pd.to_datetime(df["DateCreated"])
df["Artiste"]     = df["Artiste"].str.strip()

print(f"Raw rows: {len(df)}")


# ── 2. DROP EXACT DUPLICATE ROWS ──────────────────────────────────────────────
before = len(df)
df = df.drop_duplicates()
print(f"Exact duplicates dropped: {before - len(df)}")


# ── 3. MERGE CHARTS THAT WERE RENAMED MID-RUN ─────────────────────────────────
# "Top Radio Songs" was renamed "Official Radio Songs" in Jan 2023 — same chart.
# "Top Streaming Songs" was renamed "Official Streaming Songs" — same chart.
# Using str.contains() to avoid issues with special characters in other names.
def normalise_category(cat):
    if "Radio"     in cat and "Holiday" not in cat: return "Radio"
    if "Streaming" in cat:                           return "Streaming"
    if "TV"        in cat:                           return "TV"
    if "Street"    in cat:                           return "Street-POP"
    if "Recurrent" in cat:                           return "Recurrents"
    if "Holiday"   in cat:                           return "Holiday Chart"
    if "Year"      in cat:                           return "End of Year Chart"
    return cat

df["Category"] = df["Category"].apply(normalise_category)
print(f"\nCategories after merge:\n{df['Category'].value_counts()}\n")


# ── 4. SEPARATE OUTLIER RE-ENTRY DATES ────────────────────────────────────────
# Street-POP has rows dated 2024 and 2026 — genuine re-entries, not the
# original 2022 chart run. Keep them in a separate file so they don't
# distort time-series visualisations of the original run.
mask_reentry  = df["DateCreated"].dt.year > 2023
reentries     = df[mask_reentry].copy()
df            = df[~mask_reentry].copy()

print(f"Re-entries separated (2024+): {len(reentries)} rows")
print(f"Main dataset after separation: {len(df)} rows\n")


# ── 5. RESOLVE CONFLICTING SAME-CATEGORY / SAME-WEEK SNAPSHOTS ───────────────
# Some weeks have two snapshots captured on different days (e.g. Radio Week 2
# appears on Jun 30 and Jul 6). Keep the earliest snapshot per category+week
# so each week has exactly one data point.
df = df.sort_values(["Category", "DateCreated"])
before = len(df)
df = df.drop_duplicates(subset=["Category", "WeeksOnChart"], keep="first")
print(f"Same-week conflicts resolved (rows removed): {before - len(df)}")


# ── 6. RESEQUENCE week_index CONTINUOUSLY ────────────────────────────────────
# WeeksOnChart resets to 1 when a chart is renamed (e.g. Radio goes back to
# Week 1 in Jan 2023 after rename). Rebuild a clean sequential index per
# category sorted by date.
df = df.sort_values(["Category", "DateCreated"])
df["week_index"] = df.groupby("Category").cumcount() + 1


# ── 7. ADD days_since_release (shared axis for cross-category comparison) ─────
df["days_since_release"] = (df["DateCreated"] - RELEASE_DATE).dt.days


# ── 8. SAVE ───────────────────────────────────────────────────────────────────
out_clean     = os.path.join(HERE, "pbuy_clean.csv")
out_reentries = os.path.join(HERE, "pbuy_reentries.csv")

df.to_csv(out_clean,     index=False)
reentries.to_csv(out_reentries, index=False)

print(f"\nSaved: pbuy_clean.csv       ({len(df)} rows)")
print(f"Saved: pbuy_reentries.csv   ({len(reentries)} rows)")

print("\n--- Final shape ---")
print(df.shape)

print("\n--- Rows per category ---")
print(df.groupby("Category")[["week_index", "days_since_release", "Rank"]].agg(
    weeks=("week_index", "max"),
    first_day=("days_since_release", "min"),
    peak_rank=("Rank", "min")
))

print("\n--- First 10 rows ---")
print(df.head(10).to_string(index=False))
