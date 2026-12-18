import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from scipy import stats as sp_stats

# ── paths ──────────────────────────────────────────────────────────────────────
DATA   = r"c:\projects\ibm\Pokemon_clean.csv"
OUT_CH = r"c:\projects\ibm\charts\viz"
os.makedirs(OUT_CH, exist_ok=True)

BG   = "#161b22"
AX   = "#0d1117"
TXT  = "#c9d1d9"
GRID = "#21262d"

TYPE_COLORS = {
    "Fire":"#FF6B35","Water":"#4FC3F7","Grass":"#66BB6A","Electric":"#FFEE58",
    "Psychic":"#EC407A","Ice":"#80DEEA","Dragon":"#9B59B6","Dark":"#8D6E63",
    "Fighting":"#EF5350","Poison":"#AB47BC","Ground":"#BCAAA4","Flying":"#90CAF9",
    "Bug":"#8BC34A","Rock":"#9E9E9E","Ghost":"#5C6BC0","Steel":"#90A4AE",
    "Normal":"#A5D6A7","Fairy":"#F48FB1",
}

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

# ── load ───────────────────────────────────────────────────────────────────────
df = pd.read_csv(DATA)
df["Legendary"] = df["Legendary"].astype(str).str.strip().str.lower() == "true"

leg  = df[df["Legendary"] == True]
norm = df[df["Legendary"] == False]
STAT_COLS_RADAR = ["HP", "Attack", "Defense", "Sp_Atk", "Sp_Def", "Speed"]

# ── V1: radar chart ────────────────────────────────────────────────────────────
leg_means  = leg[STAT_COLS_RADAR].mean().values
norm_means = norm[STAT_COLS_RADAR].mean().values

N = len(STAT_COLS_RADAR)
angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
# close polygon
leg_vals  = np.concatenate([leg_means,  [leg_means[0]]])
norm_vals = np.concatenate([norm_means, [norm_means[0]]])
angles    = angles + angles[:1]

fig, ax = plt.subplots(figsize=(7, 7), subplot_kw={"polar": True})
fig.patch.set_facecolor(BG)
ax.set_facecolor(AX)
ax.set_theta_offset(np.pi / 2)
ax.set_theta_direction(-1)
ax.set_xticks(angles[:-1])
ax.set_xticklabels(STAT_COLS_RADAR, color=TXT, fontsize=9)
ax.yaxis.set_tick_params(labelcolor=TXT)
ax.spines["polar"].set_edgecolor(GRID)
ax.grid(color=GRID, linestyle="--", linewidth=0.5)

ax.plot(angles, leg_vals,  color="#9B59B6", linewidth=2, label="Legendary")
ax.fill(angles, leg_vals,  color="#9B59B6", alpha=0.3)
ax.plot(angles, norm_vals, color="#4FC3F7", linewidth=2, label="Normal")
ax.fill(angles, norm_vals, color="#4FC3F7", alpha=0.3)

ax.set_title("Avg Stats: Legendary vs Normal", color=TXT, fontsize=13, pad=20)
leg_h = ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1),
                  facecolor=AX, edgecolor=GRID, labelcolor=TXT)
plt.tight_layout()
plt.savefig(os.path.join(OUT_CH, "V1_radar_legendary.png"), dpi=120, facecolor=BG, bbox_inches="tight")
plt.close(); print("V1 done")

# ── V2: horizontal box Total by Type_1 ────────────────────────────────────────
type_total = [(t, g["Total"].values) for t, g in df.groupby("Type_1")]
type_total.sort(key=lambda x: np.median(x[1]))
labels_v2  = [t for t, _ in type_total]
data_v2    = [v for _, v in type_total]
colors_v2  = [TYPE_COLORS.get(t, "#aaaaaa") for t in labels_v2]

fig, ax = plt.subplots(figsize=(12, 8))
apply_dark(fig, ax)
bp = ax.boxplot(data_v2, orientation="horizontal", patch_artist=True,
                medianprops={"color": "#FFEE58", "linewidth": 2},
                whiskerprops={"color": TXT}, capprops={"color": TXT},
                flierprops={"marker": "o", "markerfacecolor": GRID,
                            "markersize": 3, "linestyle": "none"})
for patch, c in zip(bp["boxes"], colors_v2):
    patch.set_facecolor(c); patch.set_alpha(0.8)
ax.set_yticks(range(1, len(labels_v2) + 1))
ax.set_yticklabels(labels_v2, color=TXT, fontsize=8)
ax.set_xlabel("Total", color=TXT)
ax.set_title("Total Distribution by Type (sorted by median)", color=TXT, fontsize=12)
plt.tight_layout()
plt.savefig(os.path.join(OUT_CH, "V2_box_total_by_type.png"), dpi=120, facecolor=BG)
plt.close(); print("V2 done")

# ── V3: scatter Attack vs Defense colored by Type_1 ───────────────────────────
fig, ax = plt.subplots(figsize=(11, 7))
apply_dark(fig, ax)
for t, g in df.groupby("Type_1"):
    c = TYPE_COLORS.get(t, "#aaaaaa")
    ax.scatter(g["Attack"], g["Defense"], color=c, alpha=0.65, s=25, label=t, zorder=3)
# regression line
x_a = df["Attack"].values; y_d = df["Defense"].values
slope, intercept, r, p, se = sp_stats.linregress(x_a, y_d)
x_line = np.linspace(x_a.min(), x_a.max(), 200)
ax.plot(x_line, slope * x_line + intercept, color="#FFEE58",
        linewidth=1.8, linestyle="--", label=f"Reg (r={r:.2f})", zorder=4)
ax.set_xlabel("Attack", color=TXT); ax.set_ylabel("Defense", color=TXT)
ax.set_title("Attack vs Defense by Type", color=TXT, fontsize=13)
leg_h = ax.legend(fontsize=7, facecolor=AX, edgecolor=GRID, labelcolor=TXT,
                  ncol=3, loc="upper left")
plt.tight_layout()
plt.savefig(os.path.join(OUT_CH, "V3_scatter_atk_def.png"), dpi=120, facecolor=BG)
plt.close(); print("V3 done")

# ── V4: scatter HP vs Speed colored by Legendary ─────────────────────────────
fig, ax = plt.subplots(figsize=(9, 6))
apply_dark(fig, ax)
ax.scatter(norm["HP"], norm["Speed"], color="#4FC3F7", alpha=0.5, s=20, label="Normal",    zorder=3)
ax.scatter(leg["HP"],  leg["Speed"],  color="#9B59B6", alpha=0.8, s=35, label="Legendary", zorder=4)
# regression
x_h = df["HP"].values; y_s = df["Speed"].values
slope2, intercept2, r2, p2, se2 = sp_stats.linregress(x_h, y_s)
x_line2 = np.linspace(x_h.min(), x_h.max(), 200)
ax.plot(x_line2, slope2 * x_line2 + intercept2, color="#FFEE58",
        linewidth=1.8, linestyle="--", label=f"Reg (r={r2:.2f})", zorder=5)
ax.set_xlabel("HP", color=TXT); ax.set_ylabel("Speed", color=TXT)
ax.set_title("HP vs Speed by Legendary Status", color=TXT, fontsize=13)
leg_h2 = ax.legend(facecolor=AX, edgecolor=GRID, labelcolor=TXT)
plt.tight_layout()
plt.savefig(os.path.join(OUT_CH, "V4_scatter_hp_speed.png"), dpi=120, facecolor=BG)
plt.close(); print("V4 done")

# ── V5: avg Total by Generation with std band ─────────────────────────────────
gen_stats = df.groupby("Generation")["Total"].agg(["mean", "std"]).reset_index()
fig, ax = plt.subplots(figsize=(8, 5))
apply_dark(fig, ax)
ax.plot(gen_stats["Generation"], gen_stats["mean"], color="#4FC3F7",
        linewidth=2.5, marker="o", markersize=7, zorder=4)
ax.fill_between(gen_stats["Generation"],
                gen_stats["mean"] - gen_stats["std"],
                gen_stats["mean"] + gen_stats["std"],
                color="#4FC3F7", alpha=0.2, label="±1 std", zorder=3)
ax.set_xlabel("Generation", color=TXT); ax.set_ylabel("Avg Total", color=TXT)
ax.set_title("Average Total by Generation (±1 std)", color=TXT, fontsize=13)
ax.set_xticks(gen_stats["Generation"])
leg_h3 = ax.legend(facecolor=AX, edgecolor=GRID, labelcolor=TXT)
plt.tight_layout()
plt.savefig(os.path.join(OUT_CH, "V5_gen_line.png"), dpi=120, facecolor=BG)
plt.close(); print("V5 done")

# ── V6: horizontal bar count per Type_1 ───────────────────────────────────────
type_counts = df["Type_1"].value_counts().sort_values()
bar_colors  = [TYPE_COLORS.get(t, "#aaaaaa") for t in type_counts.index]
fig, ax = plt.subplots(figsize=(10, 7))
apply_dark(fig, ax)
bars = ax.barh(type_counts.index, type_counts.values, color=bar_colors, edgecolor=GRID)
for bar, val in zip(bars, type_counts.values):
    ax.text(val + 1, bar.get_y() + bar.get_height() / 2,
            str(val), va="center", color=TXT, fontsize=8)
ax.set_xlabel("Count", color=TXT)
ax.set_title("Pokémon Count by Type_1", color=TXT, fontsize=13)
plt.tight_layout()
plt.savefig(os.path.join(OUT_CH, "V6_type_count_bar.png"), dpi=120, facecolor=BG)
plt.close(); print("V6 done")

print("=== make_viz_charts.py complete ===")
