import os
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable

# ── paths ──────────────────────────────────────────────────────────────────────
DATA   = r"c:\projects\ibm\Pokemon_clean.csv"
OUT_J  = r"c:\projects\ibm\manip_results.json"
OUT_CH = r"c:\projects\ibm\charts\manip"
os.makedirs(OUT_CH, exist_ok=True)

# ── dark theme ─────────────────────────────────────────────────────────────────
BG   = "#161b22"
AX   = "#0d1117"
TXT  = "#c9d1d9"
GRID = "#21262d"

def apply_dark(fig, axes):
    fig.patch.set_facecolor(BG)
    for ax in (axes if hasattr(axes, "__iter__") else [axes]):
        ax.set_facecolor(AX)
        ax.tick_params(colors=TXT)
        ax.xaxis.label.set_color(TXT)
        ax.yaxis.label.set_color(TXT)
        ax.title.set_color(TXT)
        for spine in ax.spines.values():
            spine.set_edgecolor(GRID)
        ax.grid(color=GRID, linestyle="--", linewidth=0.5)

# ── load & enrich ──────────────────────────────────────────────────────────────
df = pd.read_csv(DATA)

df["bulk_score"]   = df["HP"] + df["Defense"] + df["Sp_Def"]
df["attack_ratio"] = (df["Attack"] / (df["Attack"] + df["Sp_Atk"] + 1)).round(2)
df["speed_tier"]   = pd.qcut(df["Speed"], 4, labels=["Slow", "Moderate", "Fast", "Very Fast"])
df["total_band"]   = pd.cut(df["Total"], bins=[0, 300, 400, 500, 600, 900],
                            labels=["Weak", "Below Avg", "Average", "Strong", "Elite"])
df["is_mega"]      = df["Name"].str.contains("Mega", case=False).astype(bool)

# ── groupby summaries ──────────────────────────────────────────────────────────
STAT_COLS = ["Total", "HP", "Attack", "Defense", "Sp_Atk", "Sp_Def", "Speed"]

def group_stats(df, by):
    agg = df.groupby(by)[STAT_COLS].agg(["mean", "count"])
    agg.columns = ["_".join(c) for c in agg.columns]
    # keep only one count column
    count_col = "Total_count"
    keep = [c for c in agg.columns if c.endswith("_mean")] + [count_col]
    agg = agg[keep].rename(columns={c: c.replace("_mean", "") for c in agg.columns})
    return agg.round(1).reset_index().to_dict(orient="records")

stats_by_type      = group_stats(df, "Type_1")
stats_by_gen       = group_stats(df, "Generation")
stats_by_legendary = group_stats(df, "Legendary")

# top5 by type
top5_by_type = (
    df.sort_values("Total", ascending=False)
      .groupby("Type_1")
      .head(5)[["Type_1", "Name", "Total"]]
      .sort_values(["Type_1", "Total"], ascending=[True, False])
      .to_dict(orient="records")
)

speed_tier_counts = df["speed_tier"].value_counts().to_dict()
total_band_counts = df["total_band"].value_counts().to_dict()

bulk_top10 = (
    df.nlargest(10, "bulk_score")[["Name", "Type_1", "bulk_score", "HP", "Defense", "Sp_Def"]]
      .to_dict(orient="records")
)

pivot_gen_leg = (
    df.pivot_table(index="Generation", columns="Legendary", values="Name", aggfunc="count")
      .fillna(0).astype(int)
)

results = {
    "stats_by_type":       stats_by_type,
    "stats_by_gen":        stats_by_gen,
    "stats_by_legendary":  stats_by_legendary,
    "top5_by_type":        top5_by_type,
    "speed_tier_counts":   {str(k): int(v) for k, v in speed_tier_counts.items()},
    "total_band_counts":   {str(k): int(v) for k, v in total_band_counts.items()},
    "bulk_top10":          bulk_top10,
    "pivot_gen_legendary": pivot_gen_leg.to_dict(),
}
with open(OUT_J, "w") as f:
    json.dump(results, f, indent=2, default=str)
print(f"Saved {OUT_J}")

# ── M1: heatmap of avg stats per Type_1 ───────────────────────────────────────
pivot = df.groupby("Type_1")[STAT_COLS].mean().round(1)
fig, ax = plt.subplots(figsize=(12, 8))
apply_dark(fig, ax)
im = ax.imshow(pivot.values, aspect="auto", cmap="RdYlGn")
ax.set_xticks(range(len(STAT_COLS))); ax.set_xticklabels(STAT_COLS, color=TXT, fontsize=9)
ax.set_yticks(range(len(pivot))); ax.set_yticklabels(pivot.index, color=TXT, fontsize=8)
for i in range(pivot.shape[0]):
    for j in range(pivot.shape[1]):
        ax.text(j, i, f"{pivot.values[i, j]:.0f}", ha="center", va="center",
                color="black", fontsize=7, fontweight="bold")
cbar = fig.colorbar(im, ax=ax)
cbar.ax.yaxis.set_tick_params(color=TXT)
plt.setp(cbar.ax.yaxis.get_ticklabels(), color=TXT)
ax.set_title("Average Stats per Type", color=TXT, fontsize=13, pad=12)
ax.set_xlabel("Stat", color=TXT); ax.set_ylabel("Type", color=TXT)
plt.tight_layout()
plt.savefig(os.path.join(OUT_CH, "M1_stats_by_type_heatmap.png"), dpi=120, facecolor=BG)
plt.close(); print("M1 done")

# ── M2: horizontal bar avg Total per Type_1 ───────────────────────────────────
avg_total = df.groupby("Type_1")["Total"].mean().sort_values()
colors = ["#f78166" if t == avg_total.idxmax() else "#3b82d4" for t in avg_total.index]
fig, ax = plt.subplots(figsize=(10, 7))
apply_dark(fig, ax)
bars = ax.barh(avg_total.index, avg_total.values, color=colors, edgecolor=GRID)
for bar, val in zip(bars, avg_total.values):
    ax.text(val + 2, bar.get_y() + bar.get_height() / 2,
            f"{val:.1f}", va="center", color=TXT, fontsize=8)
ax.set_title("Average Total by Type", color=TXT, fontsize=13, pad=12)
ax.set_xlabel("Avg Total", color=TXT); ax.set_ylabel("Type", color=TXT)
plt.tight_layout()
plt.savefig(os.path.join(OUT_CH, "M2_top_types_bar.png"), dpi=120, facecolor=BG)
plt.close(); print("M2 done")

# ── M3: bulk top10 horizontal bar ─────────────────────────────────────────────
bulk = df.nlargest(10, "bulk_score").sort_values("bulk_score")
TYPE_PALETTE = {
    "Fire":"#FF6B35","Water":"#4FC3F7","Grass":"#66BB6A","Electric":"#FFEE58",
    "Psychic":"#EC407A","Ice":"#80DEEA","Dragon":"#9B59B6","Dark":"#8D6E63",
    "Fighting":"#EF5350","Poison":"#AB47BC","Ground":"#BCAAA4","Flying":"#90CAF9",
    "Bug":"#8BC34A","Rock":"#9E9E9E","Ghost":"#5C6BC0","Steel":"#90A4AE",
    "Normal":"#A5D6A7","Fairy":"#F48FB1",
}
bar_colors = [TYPE_PALETTE.get(t, "#aaaaaa") for t in bulk["Type_1"]]
fig, ax = plt.subplots(figsize=(10, 6))
apply_dark(fig, ax)
ax.barh(bulk["Name"], bulk["bulk_score"], color=bar_colors, edgecolor=GRID)
ax.set_title("Top 10 Pokémon by Bulk Score", color=TXT, fontsize=13, pad=12)
ax.set_xlabel("Bulk Score (HP+Def+SpDef)", color=TXT)
plt.tight_layout()
plt.savefig(os.path.join(OUT_CH, "M3_bulk_top10.png"), dpi=120, facecolor=BG)
plt.close(); print("M3 done")

# ── M4: speed tier pie ─────────────────────────────────────────────────────────
st_counts = df["speed_tier"].value_counts().sort_index()
fig, ax = plt.subplots(figsize=(7, 7))
fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
wedge_colors = ["#4FC3F7", "#66BB6A", "#FFEE58", "#FF6B35"]
wedges, texts, autotexts = ax.pie(
    st_counts.values, labels=st_counts.index,
    colors=wedge_colors, autopct="%1.1f%%",
    textprops={"color": TXT}, startangle=140,
    wedgeprops={"edgecolor": AX, "linewidth": 1.5}
)
for at in autotexts:
    at.set_color(AX); at.set_fontweight("bold")
ax.set_title("Speed Tier Distribution", color=TXT, fontsize=13, pad=14)
plt.tight_layout()
plt.savefig(os.path.join(OUT_CH, "M4_speed_tier_pie.png"), dpi=120, facecolor=BG)
plt.close(); print("M4 done")

# ── M5: total band bar ─────────────────────────────────────────────────────────
tb_order = ["Weak", "Below Avg", "Average", "Strong", "Elite"]
tb_counts = df["total_band"].value_counts().reindex(tb_order, fill_value=0)
fig, ax = plt.subplots(figsize=(8, 5))
apply_dark(fig, ax)
bar_c = ["#EF5350","#FFEE58","#66BB6A","#4FC3F7","#AB47BC"]
bars = ax.bar(tb_counts.index, tb_counts.values, color=bar_c, edgecolor=GRID)
for b in bars:
    ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1,
            str(int(b.get_height())), ha="center", color=TXT, fontsize=9)
ax.set_title("Total Band Distribution", color=TXT, fontsize=13, pad=12)
ax.set_xlabel("Band", color=TXT); ax.set_ylabel("Count", color=TXT)
plt.tight_layout()
plt.savefig(os.path.join(OUT_CH, "M5_total_band_bar.png"), dpi=120, facecolor=BG)
plt.close(); print("M5 done")

# ── M6: pivot heatmap Generation vs Legendary ─────────────────────────────────
piv = df.pivot_table(index="Generation", columns="Legendary",
                     values="Name", aggfunc="count").fillna(0).astype(int)
fig, ax = plt.subplots(figsize=(6, 5))
apply_dark(fig, ax)
im2 = ax.imshow(piv.values, cmap="Blues", aspect="auto")
ax.set_xticks(range(len(piv.columns))); ax.set_xticklabels(piv.columns, color=TXT)
ax.set_yticks(range(len(piv.index)));   ax.set_yticklabels(piv.index, color=TXT)
ax.set_xlabel("Legendary", color=TXT); ax.set_ylabel("Generation", color=TXT)
for i in range(piv.shape[0]):
    for j in range(piv.shape[1]):
        ax.text(j, i, str(piv.values[i, j]), ha="center", va="center",
                color=TXT, fontsize=11, fontweight="bold")
cbar2 = fig.colorbar(im2, ax=ax)
plt.setp(cbar2.ax.yaxis.get_ticklabels(), color=TXT)
ax.set_title("Generation vs Legendary Count", color=TXT, fontsize=13, pad=12)
plt.tight_layout()
plt.savefig(os.path.join(OUT_CH, "M6_pivot_heatmap.png"), dpi=120, facecolor=BG)
plt.close(); print("M6 done")

print("=== make_manip_charts.py complete ===")
