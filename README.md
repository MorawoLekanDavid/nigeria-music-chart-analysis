# Nigerian Music Chart Analysis

A two-part data analysis project exploring how music is consumed, programmed, and cleared across platforms in the Nigerian music industry — using real chart data from TurnTable Charts Nigeria.

---

## Project Structure

```
DA_TASK/
├── Task_1/
│   ├── raw_data/
│   │   ├── radio.csv          # Radio airplay impressions
│   │   ├── youtube.csv        # YouTube channel play data
│   │   └── audiomack.csv      # Audiomack streaming data
│   └── deliverables/
│       ├── turn_table_chart.py       # Chart builder script
│       ├── turntable_top_10.csv      # Final Top 10 output
│       └── turntable_full_scores.csv # Full ranked table
│
└── Task_2/
    ├── _select_ci_...csv      # Raw database snapshot (PBUY chart history)
    ├── pbuy_data_prep.py      # Data cleaning and preparation script
    ├── pbuy_chart.py          # Visualisation script
    ├── pbuy_clean.csv         # Cleaned, analysis-ready dataset
    ├── pbuy_reentries.csv     # Isolated 2024+ re-entry rows
    └── pbuy_chart.png         # Output chart
```

---

## Task 1 — Turntable Weekly Top 10 Chart Builder

### What it does
Builds a weekly Nigerian music chart by combining data from three platforms — Radio, YouTube, and Audiomack — into a single ranked Top 10.

### Methodology
Each platform is weighted to reflect its reach and engagement profile in the Nigerian market:

| Platform   | Weight | Rationale |
|------------|--------|-----------|
| Radio      | 50%    | Widest reach in Nigeria; dominant discovery channel across all demographics |
| YouTube    | 30%    | High-intent engagement — the viewer actively chose to watch |
| Audiomack  | 20%    | Nigeria-specific streaming; smaller but highly targeted audience |

**Scoring steps:**
1. Load and clean each platform's raw data
2. Normalise play counts to a 0–1 score per platform (`song_value / platform_max`)
3. Apply weights to produce platform points
4. Merge all three via outer join (songs missing from a platform score 0 for that platform)
5. Sum points → sort → rank

### How to run
```bash
pip install pandas gdown
python Task_1/deliverables/turn_table_chart.py
```
> The script auto-downloads raw data from Google Drive if the CSV files are not already present locally.

### Output
- `turntable_top_10.csv` — Final ranked Top 10
- `turntable_full_scores.csv` — Full scored table with per-platform breakdown

---

## Task 2 — Asake PBUY Cross-Platform Chart Analysis

### Context
A 2-week database snapshot of Asake's **"Peace Be Unto You (PBUY)"** June 2022 rollout, tracking its movement across streaming, radio, and TV chart categories over a full chart lifecycle (June 2022 – June 2023).

### Data Preparation (`pbuy_data_prep.py`)

The raw data required the following cleaning steps before analysis:

| Issue | Fix Applied |
|-------|-------------|
| 1 exact duplicate row | Dropped |
| Chart renames mid-run (`Top Radio Songs` → `Official Radio Songs`, `Top Streaming Songs` → `Official Streaming Songs`) | Merged into unified `Radio` and `Streaming` categories |
| Same category + same week captured twice on different dates | Kept earliest snapshot per category/week |
| Street-POP rows from 2024 and 2026 (re-entries) | Separated into `pbuy_reentries.csv` |
| `WeeksOnChart` resets to 1 after each chart rename | Rebuilt as continuous `week_index` per category |

Two new columns added for analysis:
- `week_index` — continuous sequential week number per category
- `days_since_release` — shared time axis anchored to June 23, 2022 for cross-category comparison

**Result:** 194 raw rows → 180 clean rows across 7 chart categories

### Visualisation (`pbuy_chart.py`)

Two-panel chart:
- **Panel 1** — First 90 days: Radio, Streaming, and TV rank trajectories on a shared axis to show the debut-day divergence and TV clearance lag
- **Panel 2** — Full lifespan: All four main categories (Streaming, Radio, TV, Street-POP) showing long-term decay and resilience patterns

![PBUY Chart](Task_2/pbuy_chart.png)

### Key Findings

- **Streaming led because it has no gatekeeper — radio lagged because it does.** PBUY debuted at #1 on Top Streaming Songs in its first charted week (June 28) while entering Top Radio Songs at #6 (June 23). Streaming is demand-driven and instant; radio operates on weekly programming cycles where songs are submitted, reviewed by music directors, and scheduled before going on air. PBUY's data is a textbook illustration of this two-speed system.

- **Radio eventually overtook streaming — because radio reaches the Nigeria streaming doesn't.** By Week 2 (June 30), PBUY had climbed to #1 on Radio while Streaming eased to #3. The early streaming spike is driven by a core online fanbase — young, urban, smartphone users. Radio's audience is orders of magnitude broader: commuters, market traders, households without data bundles, listeners in Ibadan, Abuja, and Port Harcourt. Once stations confirmed the song had traction and escalated it to heavy rotation, impressions scaled into the tens of millions across demographics that streaming does not reach.

- **TV debuted at #31 despite streaming sitting at #1 — the gap is not about popularity, it is about paperwork.** On the exact same day PBUY entered streaming at #1 (June 28), it debuted on Top TV Songs at #31. Nigerian music TV channels (SoundCity, HipTV, MTV Base Africa) require formal video submission and clearance before a visual enters rotation. PBUY launched as an audio-first drop — a deliberate strategy common in Nigeria where artists generate streaming hype before committing to video production costs. TV ranking only recovered from Week 4 onward, reaching #1 by Week 4–5, aligning exactly with the standard 2–4 week turnaround for video clearance on Nigerian music television.

---

## Requirements

```
pandas
matplotlib
gdown
```

Install all dependencies:
```bash
pip install pandas matplotlib gdown
```

---

## Tools
- **Python 3.13**
- **pandas** — data manipulation and cleaning
- **matplotlib** — visualisation
- **gdown** — Google Drive data ingestion

---

## Author
**Morawo Olalekan David**
