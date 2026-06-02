import pandas as pd
import matplotlib.pyplot as plt
import os

HERE = os.path.dirname(os.path.abspath(__file__))
df   = pd.read_csv(os.path.join(HERE, "pbuy_clean.csv"))
df["DateCreated"] = pd.to_datetime(df["DateCreated"])

COLORS = {
    "Streaming":  "#1DB954",
    "Radio":      "#E8B84B",
    "TV":         "#E05C5C",
    "Street-POP": "#7B68EE",
}

plt.rcParams.update({
    "figure.facecolor": "#0D0D0D",
    "axes.facecolor":   "#1A1A1A",
    "axes.edgecolor":   "#444",
    "axes.labelcolor":  "#CCC",
    "xtick.color":      "#888",
    "ytick.color":      "#888",
    "text.color":       "#EEE",
    "grid.color":       "#2A2A2A",
    "grid.linestyle":   "--",
    "font.family":      "sans-serif",
})

fig = plt.figure(figsize=(16, 12))
fig.suptitle(
    "Asake — Peace Be Unto You (PBUY)\nChart Movement Across Platforms  |  June 2022",
    fontsize=15, fontweight="bold", color="white", y=0.98
)

# ── PANEL 1: first 90 days ────────────────────────────────────────────────────
ax1 = fig.add_subplot(2, 1, 1)
ax1.set_title(
    "Insights 1 & 3 — Release-week streaming dominance vs. TV clearance lag  (first 90 days)",
    fontsize=10, color="#AAA", pad=8
)

for cat in ["Streaming", "Radio", "TV"]:
    sub = df[(df["Category"] == cat) & (df["days_since_release"] <= 90)].sort_values("days_since_release")
    ax1.plot(sub["days_since_release"], sub["Rank"],
             marker="o", markersize=5, linewidth=2,
             color=COLORS[cat], label=cat, zorder=3)
    if len(sub):
        first = sub.iloc[0]
        ax1.annotate(
            f"Debut #{int(first['Rank'])}",
            xy=(first["days_since_release"], first["Rank"]),
            xytext=(first["days_since_release"] + 2, first["Rank"] + 2),
            fontsize=8, color=COLORS[cat],
            arrowprops=dict(arrowstyle="->", color=COLORS[cat], lw=0.8)
        )

tv_peak = df[(df["Category"] == "TV") & (df["days_since_release"] <= 90)].sort_values("Rank").iloc[0]
ax1.annotate(
    f"TV peaks #{int(tv_peak['Rank'])}\n(clearance resolved)",
    xy=(tv_peak["days_since_release"], tv_peak["Rank"]),
    xytext=(tv_peak["days_since_release"] + 3, tv_peak["Rank"] + 5),
    fontsize=8, color=COLORS["TV"],
    arrowprops=dict(arrowstyle="->", color=COLORS["TV"], lw=0.8)
)

radio_peak = df[df["Category"] == "Radio"].sort_values("Rank").iloc[0]
ax1.annotate(
    "Radio hits #1\n(programmed escalation)",
    xy=(radio_peak["days_since_release"], radio_peak["Rank"]),
    xytext=(radio_peak["days_since_release"] + 3, radio_peak["Rank"] + 6),
    fontsize=8, color=COLORS["Radio"],
    arrowprops=dict(arrowstyle="->", color=COLORS["Radio"], lw=0.8)
)

ax1.invert_yaxis()
ax1.set_ylabel("Chart Rank  (lower = better)", fontsize=9)
ax1.set_xlabel("Days since release", fontsize=9)
ax1.yaxis.set_major_locator(plt.MultipleLocator(5))
ax1.grid(True)
ax1.legend(loc="lower right", framealpha=0.2, fontsize=9)
ax1.axvline(0, color="#555", linestyle=":", linewidth=1)
ax1.text(0.5, 33, "Release day", fontsize=7, color="#777")

# ── PANEL 2: full run ─────────────────────────────────────────────────────────
ax2 = fig.add_subplot(2, 1, 2)
ax2.set_title(
    "Insight 2 — Full lifespan: Radio decay vs. Streaming long tail vs. Street-POP resilience",
    fontsize=10, color="#AAA", pad=8
)

for cat in ["Streaming", "Radio", "TV", "Street-POP"]:
    sub = df[df["Category"] == cat].sort_values("days_since_release")
    ax2.plot(sub["days_since_release"], sub["Rank"],
             marker="o", markersize=3, linewidth=1.8,
             color=COLORS[cat], label=cat, zorder=3)

ax2.axvspan(7, 35, alpha=0.06, color=COLORS["Radio"])
ax2.text(8, 95, "Radio lock-in\n(heavy rotation)", fontsize=7, color=COLORS["Radio"], alpha=0.8)
ax2.axvline(196, color="#555", linestyle=":", linewidth=1)
ax2.text(197, 95, "Chart renamed\n'Official Radio'", fontsize=7, color="#666")

ax2.invert_yaxis()
ax2.set_ylabel("Chart Rank  (lower = better)", fontsize=9)
ax2.set_xlabel("Days since release", fontsize=9)
ax2.yaxis.set_major_locator(plt.MultipleLocator(10))
ax2.grid(True)
ax2.legend(loc="lower right", framealpha=0.2, fontsize=9)

plt.tight_layout(rect=[0, 0, 1, 0.96])

out = os.path.join(HERE, "pbuy_chart.png")
plt.savefig(out, dpi=150, bbox_inches="tight")
print(f"Saved: {out}")
