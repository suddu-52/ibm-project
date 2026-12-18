import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import warnings, os
warnings.filterwarnings('ignore')
os.makedirs('charts/dist', exist_ok=True)

df = pd.read_csv('Pokemon.csv', encoding='utf-8')
df['Type 2'] = df['Type 2'].fillna('None')

# colour palette
C_HIST  = '#7c3aed'   # purple fill
C_HIST2 = '#a78bfa'   # lighter purple
C_BOX   = '#4c1d95'
C_MED   = '#f59e0b'   # median line
C_OUT   = '#f87171'   # outlier dots
BG      = '#161b22'
AX_BG   = '#0d1117'
GRID_C  = '#21262d'
TEXT_C  = '#c9d1d9'

STAT_COLS = ['Total','HP','Attack','Defense','Sp. Atk','Sp. Def','Speed']

def style_ax(ax):
    ax.set_facecolor(AX_BG)
    ax.tick_params(colors=TEXT_C, labelsize=9)
    for spine in ax.spines.values():
        spine.set_edgecolor(GRID_C)
    ax.xaxis.label.set_color(TEXT_C)
    ax.yaxis.label.set_color(TEXT_C)
    ax.title.set_color(TEXT_C)
    ax.grid(True, color=GRID_C, linewidth=0.5, linestyle='--', alpha=0.6)

def save(name):
    plt.tight_layout()
    plt.savefig(f'charts/dist/{name}.png', dpi=130, bbox_inches='tight',
                facecolor=BG, edgecolor='none')
    plt.close()

# ══════════════════════════════════════════════════════════════════════════════
# CHART A — Histogram grid: all 7 numeric stats (2 rows × 4 cols)
# ══════════════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(2, 4, figsize=(16, 7))
fig.patch.set_facecolor(BG)
fig.suptitle('Distribution of All Numeric Stats — Histograms', color=TEXT_C,
             fontsize=14, fontweight='bold', y=1.01)

for i, col in enumerate(STAT_COLS):
    ax = axes[i // 4][i % 4]
    vals = df[col]
    n, bins, patches = ax.hist(vals, bins=25, color=C_HIST, edgecolor=BG, linewidth=0.4, alpha=0.9)
    # overlay KDE-like smoothed line
    from scipy.stats import gaussian_kde
    kde = gaussian_kde(vals, bw_method=0.3)
    x = np.linspace(vals.min(), vals.max(), 300)
    ax2 = ax.twinx()
    ax2.plot(x, kde(x), color=C_MED, linewidth=2)
    ax2.set_yticks([])
    ax2.set_facecolor(AX_BG)
    for spine in ax2.spines.values(): spine.set_edgecolor(GRID_C)
    # mean & median lines
    ax.axvline(vals.mean(),   color='#60a5fa', linewidth=1.4, linestyle='--', label=f'Mean {vals.mean():.0f}')
    ax.axvline(vals.median(), color=C_MED,     linewidth=1.4, linestyle=':',  label=f'Median {vals.median():.0f}')
    ax.set_title(col, fontsize=11, fontweight='bold', color=TEXT_C)
    ax.set_xlabel('Value', fontsize=8)
    ax.set_ylabel('Count', fontsize=8)
    ax.legend(fontsize=7, facecolor='#1c2128', edgecolor=GRID_C, labelcolor=TEXT_C)
    style_ax(ax)

# hide last empty subplot
axes[1][3].set_visible(False)
save('A_hist_grid')

# ══════════════════════════════════════════════════════════════════════════════
# CHART B — Box plot: all 7 stats side by side
# ══════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(13, 6))
fig.patch.set_facecolor(BG)
data = [df[c].values for c in STAT_COLS]
bp = ax.boxplot(data, patch_artist=True, notch=False,
                medianprops=dict(color=C_MED, linewidth=2.5),
                whiskerprops=dict(color='#8b949e', linewidth=1.2),
                capprops=dict(color='#8b949e', linewidth=1.5),
                flierprops=dict(marker='o', markerfacecolor=C_OUT, markersize=4,
                                markeredgewidth=0, alpha=0.6),
                boxprops=dict(linewidth=1.2))
colors = ['#7c3aed','#2563eb','#dc2626','#16a34a','#d97706','#0891b2','#9333ea']
for patch, color in zip(bp['boxes'], colors):
    patch.set_facecolor(color)
    patch.set_alpha(0.75)
ax.set_xticklabels(STAT_COLS, fontsize=10, color=TEXT_C)
ax.set_ylabel('Stat Value', fontsize=10)
ax.set_title('Box Plot — All 7 Numeric Stats', fontsize=13, fontweight='bold', color=TEXT_C)
style_ax(ax)
save('B_boxplot_all')

# ══════════════════════════════════════════════════════════════════════════════
# CHART C — Individual stat: histogram + box (stacked) for each of 7 stats
# ══════════════════════════════════════════════════════════════════════════════
STAT_COLORS = {
    'Total':'#7c3aed','HP':'#2563eb','Attack':'#dc2626',
    'Defense':'#16a34a','Sp. Atk':'#d97706','Sp. Def':'#0891b2','Speed':'#9333ea'
}

for col in STAT_COLS:
    fig = plt.figure(figsize=(9, 5))
    fig.patch.set_facecolor(BG)
    gs = gridspec.GridSpec(2, 1, height_ratios=[4, 1], hspace=0.08)
    ax_hist = fig.add_subplot(gs[0])
    ax_box  = fig.add_subplot(gs[1], sharex=ax_hist)

    vals = df[col]
    color = STAT_COLORS[col]

    # histogram
    ax_hist.hist(vals, bins=28, color=color, edgecolor=BG, linewidth=0.3, alpha=0.85)
    ax_hist.axvline(vals.mean(),   color='#60a5fa', lw=1.5, ls='--', label=f'Mean = {vals.mean():.1f}')
    ax_hist.axvline(vals.median(), color=C_MED,     lw=1.5, ls=':',  label=f'Median = {vals.median():.1f}')
    ax_hist.axvline(vals.quantile(.25), color='#34d399', lw=1, ls=':', alpha=0.7, label=f'Q1 = {vals.quantile(.25):.0f}')
    ax_hist.axvline(vals.quantile(.75), color='#34d399', lw=1, ls=':', alpha=0.7, label=f'Q3 = {vals.quantile(.75):.0f}')
    ax_hist.set_ylabel('Count', color=TEXT_C, fontsize=9)
    ax_hist.set_title(f'{col}  —  Distribution', fontsize=12, fontweight='bold', color=TEXT_C, pad=8)
    ax_hist.legend(fontsize=8, facecolor='#1c2128', edgecolor=GRID_C, labelcolor=TEXT_C, loc='upper right')
    ax_hist.tick_params(labelbottom=False)
    style_ax(ax_hist)

    # box plot (horizontal)
    bp2 = ax_box.boxplot(vals, vert=False, patch_artist=True, notch=False,
                         medianprops=dict(color=C_MED, linewidth=2),
                         whiskerprops=dict(color='#8b949e', linewidth=1.2),
                         capprops=dict(color='#8b949e', linewidth=1.5),
                         flierprops=dict(marker='o', markerfacecolor=C_OUT, markersize=4,
                                         markeredgewidth=0, alpha=0.7),
                         boxprops=dict(linewidth=1.2))
    bp2['boxes'][0].set_facecolor(color)
    bp2['boxes'][0].set_alpha(0.75)
    ax_box.set_yticks([])
    ax_box.set_xlabel(col, color=TEXT_C, fontsize=9)
    style_ax(ax_box)
    ax_box.grid(False)

    safe = col.replace(' ','_').replace('.','')
    save(f'C_{safe}')

# ══════════════════════════════════════════════════════════════════════════════
# CHART D — Categorical: Type 1 bar + pie for Legendary
# ══════════════════════════════════════════════════════════════════════════════
# Type 1 — horizontal bar (count)
fig, ax = plt.subplots(figsize=(9, 7))
fig.patch.set_facecolor(BG)
t1 = df['Type 1'].value_counts().sort_values()
TYPE_COLORS = {
    'Fire':'#FF6B35','Water':'#4FC3F7','Grass':'#66BB6A','Electric':'#FFEE58',
    'Psychic':'#EC407A','Ice':'#80DEEA','Dragon':'#9B59B6','Dark':'#8D6E63',
    'Fighting':'#EF5350','Poison':'#AB47BC','Ground':'#BCAAA4','Flying':'#90CAF9',
    'Bug':'#8BC34A','Rock':'#9E9E9E','Ghost':'#5C6BC0','Steel':'#90A4AE',
    'Normal':'#A5D6A7','Fairy':'#F48FB1',
}
colors_t1 = [TYPE_COLORS.get(t, '#8b949e') for t in t1.index]
bars = ax.barh(t1.index, t1.values, color=colors_t1, edgecolor=BG, linewidth=0.4)
for bar, v in zip(bars, t1.values):
    ax.text(v + 0.5, bar.get_y() + bar.get_height()/2, str(v), va='center', color=TEXT_C, fontsize=8)
ax.set_xlabel('Count', color=TEXT_C, fontsize=9)
ax.set_title('Type 1 — Frequency Distribution', fontsize=12, fontweight='bold', color=TEXT_C)
style_ax(ax)
save('D_type1_bar')

# Generation bar
fig, ax = plt.subplots(figsize=(8, 4))
fig.patch.set_facecolor(BG)
gen_counts = df['Generation'].value_counts().sort_index()
bars = ax.bar([f'Gen {g}' for g in gen_counts.index], gen_counts.values,
              color='#7c3aed', edgecolor=BG, linewidth=0.4, alpha=0.85)
for bar, v in zip(bars, gen_counts.values):
    ax.text(bar.get_x() + bar.get_width()/2, v + 1, str(v), ha='center', color=TEXT_C, fontsize=9)
ax.set_ylabel('Count', color=TEXT_C, fontsize=9)
ax.set_title('Generation — Frequency Distribution', fontsize=12, fontweight='bold', color=TEXT_C)
style_ax(ax)
save('D_generation_bar')

# Legendary pie
fig, ax = plt.subplots(figsize=(5, 5))
fig.patch.set_facecolor(BG)
leg_counts = df['Legendary'].value_counts()
ax.pie(leg_counts.values,
       labels=[f'Non-Legendary\n({leg_counts[False]})', f'Legendary\n({leg_counts[True]})'],
       colors=['#2563eb','#7c3aed'], autopct='%1.1f%%', startangle=90,
       wedgeprops={'edgecolor': BG, 'linewidth': 2},
       textprops={'color': TEXT_C, 'fontsize': 10})
ax.set_title('Legendary — Distribution', fontsize=12, fontweight='bold', color=TEXT_C)
fig.patch.set_facecolor(BG)
save('D_legendary_pie')

print('✅ All distribution charts saved → charts/dist/')
