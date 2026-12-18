import os
import json
import numpy as np
import pandas as pd
import scipy.stats as stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

# ── paths ──────────────────────────────────────────────────────────────────────
DATA   = r"c:\projects\ibm\Pokemon_clean.csv"
OUT_J  = r"c:\projects\ibm\stats_results.json"
OUT_CH = r"c:\projects\ibm\charts\stats"
os.makedirs(OUT_CH, exist_ok=True)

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

# ── load ───────────────────────────────────────────────────────────────────────
df = pd.read_csv(DATA)
df["Legendary"] = df["Legendary"].astype(str).str.strip().str.lower() == "true"

leg  = df[df["Legendary"] == True]
norm = df[df["Legendary"] == False]
STAT_COLS = ["Total", "HP", "Attack", "Defense", "Sp_Atk", "Sp_Def", "Speed"]

# ── descriptive stats ──────────────────────────────────────────────────────────
def desc(subset):
    out = {}
    for col in STAT_COLS:
        s = subset[col]
        m = float(s.mean())
        sd = float(s.std())
        out[col] = {
            "mean":   round(m,  2),
            "median": round(float(s.median()), 2),
            "std":    round(sd, 2),
            "cv":     round(sd / m * 100, 2) if m != 0 else None,
            "min":    round(float(s.min()), 2),
            "max":    round(float(s.max()), 2),
        }
    return out

desc_legendary = desc(leg)
desc_normal    = desc(norm)

# ── t-test Total ───────────────────────────────────────────────────────────────
t_res = stats.ttest_ind(leg["Total"], norm["Total"], equal_var=False)
pooled_std = np.sqrt((leg["Total"].std()**2 + norm["Total"].std()**2) / 2)
cohens_d   = (leg["Total"].mean() - norm["Total"].mean()) / pooled_std
ttest_total = {
    "t_stat":    round(float(t_res.statistic), 4),
    "p_value":   round(float(t_res.pvalue), 6),
    "cohens_d":  round(float(cohens_d), 4),
    "conclusion": "Reject H0" if t_res.pvalue < 0.05 else "Fail to reject H0",
}

# ── ANOVA speed by Type_1 ──────────────────────────────────────────────────────
groups_speed = [g["Speed"].values for _, g in df.groupby("Type_1")]
f_res = stats.f_oneway(*groups_speed)
anova_speed = {
    "f_stat":    round(float(f_res.statistic), 4),
    "p_value":   round(float(f_res.pvalue), 6),
    "conclusion": "Reject H0" if f_res.pvalue < 0.05 else "Fail to reject H0",
}

# ── chi2 legendary vs generation ──────────────────────────────────────────────
ct = pd.crosstab(df["Generation"], df["Legendary"])
chi2_res = stats.chi2_contingency(ct)
n = ct.values.sum()
cramers_v = np.sqrt(chi2_res[0] / (n * (min(ct.shape) - 1)))
chi2_legendary_gen = {
    "chi2":      round(float(chi2_res[0]), 4),
    "p_value":   round(float(chi2_res[1]), 6),
    "cramers_v": round(float(cramers_v), 4),
    "conclusion": "Reject H0" if chi2_res[1] < 0.05 else "Fail to reject H0",
}

# ── confidence intervals ───────────────────────────────────────────────────────
def ci95(series):
    n_ = len(series)
    m_ = series.mean()
    se = stats.sem(series)
    lo, hi = stats.t.interval(0.95, df=n_ - 1, loc=m_, scale=se)
    return {"n": n_, "mean": round(float(m_), 2),
            "ci_lower": round(float(lo), 2), "ci_upper": round(float(hi), 2)}

ci_legendary_total = ci95(leg["Total"])
ci_normal_total    = ci95(norm["Total"])

# ── bootstrap median ──────────────────────────────────────────────────────────
rng = np.random.default_rng(42)
def bootstrap_median(series, n=1000):
    meds = [np.median(rng.choice(series.values, size=len(series), replace=True))
            for _ in range(n)]
    return meds

bs_leg  = bootstrap_median(leg["Total"])
bs_norm = bootstrap_median(norm["Total"])

bootstrap_median_legendary = {
    "p2_5":  round(float(np.percentile(bs_leg,  2.5)), 2),
    "p97_5": round(float(np.percentile(bs_leg, 97.5)), 2),
}
bootstrap_median_normal = {
    "p2_5":  round(float(np.percentile(bs_norm,  2.5)), 2),
    "p97_5": round(float(np.percentile(bs_norm, 97.5)), 2),
}

results = {
    "descriptive_legendary":        desc_legendary,
    "descriptive_normal":           desc_normal,
    "ttest_total":                  ttest_total,
    "anova_speed":                  anova_speed,
    "chi2_legendary_gen":           chi2_legendary_gen,
    "ci_legendary_total":           ci_legendary_total,
    "ci_normal_total":              ci_normal_total,
    "bootstrap_median_legendary":   bootstrap_median_legendary,
    "bootstrap_median_normal":      bootstrap_median_normal,
}
with open(OUT_J, "w") as f:
    json.dump(results, f, indent=2)
print(f"Saved {OUT_J}")

# ── S1: grouped bar of mean stats ─────────────────────────────────────────────
labels   = STAT_COLS
leg_means  = [desc_legendary[c]["mean"] for c in labels]
norm_means = [desc_normal[c]["mean"]    for c in labels]
x  = np.arange(len(labels))
w  = 0.35
fig, ax = plt.subplots(figsize=(11, 6))
apply_dark(fig, ax)
ax.bar(x - w/2, leg_means,  w, label="Legendary", color="#9B59B6", edgecolor=GRID)
ax.bar(x + w/2, norm_means, w, label="Normal",    color="#4FC3F7", edgecolor=GRID)
ax.set_xticks(x); ax.set_xticklabels(labels, color=TXT)
ax.set_ylabel("Mean Value", color=TXT)
ax.set_title("Mean Stats: Legendary vs Normal", color=TXT, fontsize=13, pad=12)
leg_h = ax.legend(facecolor=AX, edgecolor=GRID, labelcolor=TXT)
plt.tight_layout()
plt.savefig(os.path.join(OUT_CH, "S1_group_means_bar.png"), dpi=120, facecolor=BG)
plt.close(); print("S1 done")

# ── S2: violin + CI bars ───────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 6))
apply_dark(fig, ax)
vp = ax.violinplot([leg["Total"].values, norm["Total"].values],
                   positions=[1, 2], showmedians=True, showextrema=True)
for pc in vp["bodies"]:
    pc.set_facecolor("#9B59B6"); pc.set_alpha(0.6)
vp["cmedians"].set_color(TXT)
vp["cmaxes"].set_color(TXT); vp["cmins"].set_color(TXT)
vp["cbars"].set_color(TXT)
# CI bars
for pos, ci in [(1, ci_legendary_total), (2, ci_normal_total)]:
    ax.plot([pos, pos], [ci["ci_lower"], ci["ci_upper"]],
            color="#FFEE58", linewidth=3, solid_capstyle="round", zorder=5)
    ax.scatter(pos, ci["mean"], color="#FFEE58", zorder=6, s=60)
ax.set_xticks([1, 2]); ax.set_xticklabels(["Legendary", "Normal"], color=TXT)
ax.set_ylabel("Total", color=TXT)
ax.set_title("Total Distribution: Legendary vs Normal (with 95% CI)", color=TXT, fontsize=12)
plt.tight_layout()
plt.savefig(os.path.join(OUT_CH, "S2_ttest_violin.png"), dpi=120, facecolor=BG)
plt.close(); print("S2 done")

# ── S3: bootstrap histograms ───────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(9, 5))
apply_dark(fig, ax)
ax.hist(bs_leg,  bins=40, color="#9B59B6", alpha=0.65, label="Legendary", edgecolor=GRID)
ax.hist(bs_norm, bins=40, color="#4FC3F7", alpha=0.65, label="Normal",    edgecolor=GRID)
ax.set_xlabel("Bootstrap Median of Total", color=TXT)
ax.set_ylabel("Frequency", color=TXT)
ax.set_title("Bootstrap Median Distributions (1000 resamples)", color=TXT, fontsize=12)
leg_h2 = ax.legend(facecolor=AX, edgecolor=GRID, labelcolor=TXT)
plt.tight_layout()
plt.savefig(os.path.join(OUT_CH, "S3_bootstrap_hist.png"), dpi=120, facecolor=BG)
plt.close(); print("S3 done")

# ── S4: box plot Speed per Type_1 ─────────────────────────────────────────────
type_speed = [(t, g["Speed"].values) for t, g in df.groupby("Type_1")]
type_speed.sort(key=lambda x: np.median(x[1]))
labels_s = [t for t, _ in type_speed]
data_s   = [v for _, v in type_speed]
fig, ax = plt.subplots(figsize=(12, 7))
apply_dark(fig, ax)
bp = ax.boxplot(data_s, orientation="horizontal", patch_artist=True,
                medianprops={"color": "#FFEE58", "linewidth": 2},
                whiskerprops={"color": TXT}, capprops={"color": TXT},
                flierprops={"marker": "o", "markerfacecolor": GRID, "markersize": 3, "linestyle": "none"})
colors_bp = plt.cm.tab20(np.linspace(0, 1, len(data_s)))
for patch, c in zip(bp["boxes"], colors_bp):
    patch.set_facecolor(c); patch.set_alpha(0.75)
ax.set_yticks(range(1, len(labels_s) + 1)); ax.set_yticklabels(labels_s, color=TXT, fontsize=8)
ax.set_xlabel("Speed", color=TXT)
ax.set_title("Speed Distribution by Type (sorted by median)", color=TXT, fontsize=12)
plt.tight_layout()
plt.savefig(os.path.join(OUT_CH, "S4_anova_box.png"), dpi=120, facecolor=BG)
plt.close(); print("S4 done")

# ── S5: Q-Q plots ─────────────────────────────────────────────────────────────
qq_cols = ["Total", "HP", "Attack", "Speed"]
fig, axes = plt.subplots(2, 2, figsize=(10, 8))
apply_dark(fig, axes.flatten())
for ax, col in zip(axes.flatten(), qq_cols):
    (osm, osr), (slope, intercept, r) = stats.probplot(df[col], dist="norm")
    ax.scatter(osm, osr, color="#4FC3F7", s=8, alpha=0.6)
    line_x = np.array([min(osm), max(osm)])
    ax.plot(line_x, slope * line_x + intercept, color="#FF6B35", linewidth=1.5)
    ax.set_title(f"Q-Q: {col}", color=TXT, fontsize=10)
    ax.set_xlabel("Theoretical Quantiles", color=TXT, fontsize=8)
    ax.set_ylabel("Sample Quantiles",      color=TXT, fontsize=8)
fig.suptitle("Normality Q-Q Plots", color=TXT, fontsize=13, y=1.01)
plt.tight_layout()
plt.savefig(os.path.join(OUT_CH, "S5_normality_qq.png"), dpi=120, facecolor=BG, bbox_inches="tight")
plt.close(); print("S5 done")

print("=== make_stats_charts.py complete ===")
