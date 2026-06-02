import pandas as pd


# ──────────────────────────────────────────────────────────────
# 1. LOAD
# ──────────────────────────────────────────────────────────────

radio     = pd.read_csv("radio.csv")
youtube   = pd.read_csv("youtube.csv")
audiomack = pd.read_csv("audiomack.csv")


# ──────────────────────────────────────────────────────────────
# 2. CLEAN
# ──────────────────────────────────────────────────────────────

# --- RADIO ---
# renamed columns to something readable
radio = radio.rename(columns={"Imp's": "radio_plays"})
radio = radio.rename(columns={"Title": "title"})

# stripped whitespace from song titles
radio["title"] = radio["title"].str.strip()

# drop any rows with missing values
radio = radio.dropna(subset=["title", "radio_plays"])

print("Radio — rows:", len(radio))
print(radio.head(3))
print()


# --- YOUTUBE CAHNNEL---
# keep only the columns needed
youtube = youtube[["Artiste", "Song", "Difference"]].copy()
youtube = youtube.rename(columns={
    "Artiste":    "artiste",
    "Song":       "title",
    "Difference": "yt_plays"
})

youtube["title"]   = youtube["title"].str.strip()
youtube["artiste"] = youtube["artiste"].str.strip()

youtube = youtube.dropna(subset=["title", "yt_plays"])

# SUM the plays if the same song title appears more than once.
youtube = youtube.groupby("title", as_index=False).agg(
    artiste  = ("artiste",  "first"),
    yt_plays = ("yt_plays", "sum")
)

print("YouTube — rows:", len(youtube))
print(youtube.head(3))
print()


# --- AUDIOMACK ---
audiomack = audiomack[audiomack["play_date"] != 2].copy()

# keep only Nigeria plays
audiomack = audiomack[audiomack["geo"] == "NG"].copy()

# keep only the columns needed and rename them
audiomack = audiomack[["artist", "title", "total"]].copy()
audiomack = audiomack.rename(columns={
    "artist": "artiste",
    "total":  "am_plays"
})

audiomack["title"]   = audiomack["title"].str.strip()
audiomack["artiste"] = audiomack["artiste"].str.strip()

audiomack = audiomack.dropna(subset=["title", "am_plays"])

# a song appears in many rows
# aggregate: sum all plays per artist + title pair
audiomack = audiomack.groupby(["artiste", "title"], as_index=False).agg(
    am_plays = ("am_plays", "sum")
)

# some generic titles like "Intro" or "Money" are shared by many artists
# keep only the top artist per title (most played version wins)
audiomack = audiomack.sort_values("am_plays", ascending=False)
audiomack = audiomack.drop_duplicates(subset="title", keep="first")
audiomack = audiomack.reset_index(drop=True)

print("Audiomack — rows:", len(audiomack))
print(audiomack.head(3))
print()


# ──────────────────────────────────────────────────────────────
# 3. NORMALIZATION :0-1
# ──────────────────────────────────────────────────────────────
# Formula: score = song_value / max_value_on_that_platform
# The #1 song on each platform gets 1.0, everything else is proportional

radio["radio_score"]     = radio["radio_plays"]     / radio["radio_plays"].max()
youtube["yt_score"]      = youtube["yt_plays"]      / youtube["yt_plays"].max()
audiomack["am_score"]    = audiomack["am_plays"]     / audiomack["am_plays"].max()


# ──────────────────────────────────────────────────────────────
# 4. APPLY WEIGHTS
# ──────────────────────────────────────────────────────────────
# Radio      = 50%  → widest reach in Nigeria, dominant discovery channel
# YouTube    = 30%  → high-intent engagement (viewer actively chose to watch)
# Audiomack  = 20%  → Nigeria-specific streaming, smaller but targeted

radio["radio_points"]     = radio["radio_score"]     * 0.50
youtube["yt_points"]      = youtube["yt_score"]      * 0.30
audiomack["am_points"]    = audiomack["am_score"]    * 0.20


# ──────────────────────────────────────────────────────────────
# 5. MERGE
# ──────────────────────────────────────────────────────────────
# We do OUTER joins so every song from every platform is included.
# If a song is missing from a platform it gets 0 points for that platform.

# prepare slim tables for joining
radio_slim     = radio[["title", "radio_points"]]
youtube_slim   = youtube[["title", "artiste", "yt_points"]]
audiomack_slim = audiomack[["title", "artiste", "am_points"]]

# merge radio + youtube on title
chart = radio_slim.merge(youtube_slim,   on="title", how="outer")

# merge in audiomack on title
chart = chart.merge(audiomack_slim, on="title", how="outer", suffixes=("_yt", "_am"))

# consolidate the artiste column (take whichever platform has it)
chart["artiste"] = (
    chart["artiste_yt"]
    .combine_first(chart["artiste_am"])
    .fillna("Unknown")
)
chart = chart.drop(columns=["artiste_yt", "artiste_am"])

# fill missing platform points with 0
chart["radio_points"]  = chart["radio_points"].fillna(0)
chart["yt_points"]     = chart["yt_points"].fillna(0)
chart["am_points"]     = chart["am_points"].fillna(0)


# ──────────────────────────────────────────────────────────────
# 6. CALCULATE TOTAL & RANK
# ──────────────────────────────────────────────────────────────

chart["total_points"] = chart["radio_points"] + chart["yt_points"] + chart["am_points"]

chart = chart.sort_values("total_points", ascending=False).reset_index(drop=True)
chart["rank"] = chart.index + 1

# round points to 4 decimal places
chart = chart.round(4)


# ──────────────────────────────────────────────────────────────
# 7. OUTPUT
# ──────────────────────────────────────────────────────────────

top10 = chart[["rank", "title", "artiste", "total_points"]].head(10)
top10 = top10.rename(columns={"total_points": "chart_points"})

print("=" * 60)
print("   TURNTABLE WEEKLY TOP 10")
print("   Weights: Radio 50% | YouTube 30% | Audiomack 20%")
print("=" * 60)
print(top10.to_string(index=False))
print("=" * 60)

# save full table and top 10
chart.to_csv("turntable_full_scores.csv", index=False)
top10.to_csv("turntable_top_10.csv", index=False)

print("\nSaved: turntable_full_scores.csv")
print("Saved: turntable_top10.csv")