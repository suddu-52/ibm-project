import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from scipy.stats import pearsonr, spearmanr
import json, os, itertools
import warnings; warnings.filterwarnings('ignore')
os.makedirs('charts/corr', exist_ok=True)

df = pd.read_csv('Pokemon.csv', encoding='utf-8')
df['Type 2'] = df['Type 2'].fillna('None')

BG      = '#161b22'
AX_BG   = '#0d1117'
GRID_C  = '#21262d'
TEXT_C  = '#c9d1d9'
STAT_COLS = ['Total','HP','Attack','Defense','Sp. Atk','Sp. Def','Speed']

STAT_COLORS = {
    'Total':'#a78bfa','HP':'#60a5fa','Attack':'#f87171',
    'Defense':'#34d399','Sp. Atk':'#fbbf24','Sp. Def':'#2dd4bf','Speed':'#c084fc'
}

def style_ax(ax):
    ax.set_facecolor(AX_BG)
    ax.tick_params(colors=TEXT_C, labelsize=9)
    for spine in ax.spines.values(): spine.set_edgecolor(GRID_C)
    ax.xaxis.label.set_color(TEXT_C)
    ax.yaxis.label.set_color(TEXT_C)
    ax.title.set_color(TEXT_C)
    ax.grid(True, color=GRID_C, linewidth=0.5, linestyle='--', alpha=0.5)

def save(name):
    plt.tight_layout()
    plt.savefig(f'charts/corr/{name}.png', dpi=130, bbox_inches='tight',
                facecolor=BG, edgecolor='none')
    plt.close()

# ══════════════════════════════════════════════════════════════════════════════
# 1. STYLED HEATMAP (better than the original)
# ══════════════════════════════════════════════════════════════════════════════
corr = df[STAT_COLS].corr()

fig, ax = plt.subplots(figsize=(9, 7))
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)

# custom diverging colormap: red-dark → black → green
from matplotlib.colors import LinearSegmentedColormap
cmap = LinearSegmentedColormap.from_list('dark_div',
    ['#f87171','#7f1d1d','#1c2128','#14532d','#34d399'], N=256)

im = ax.imshow(corr.values, cmap=cmap, vmin=-1, vmax=1, aspect='auto')

# grid lines
n = len(STAT_COLS)
for i in range(n+1):
    ax.axhline(i - 0.5, color=GRID_C, lw=0.8)
    ax.axvline(i - 0.5, color=GRID_C, lw=0.8)

ax.set_xticks(range(n)); ax.set_yticks(range(n))
ax.set_xticklabels(STAT_COLS, rotation=45, ha='right', fontsize=10, color=TEXT_C)
ax.set_yticklabels(STAT_COLS, fontsize=10, color=TEXT_C)

for i in range(n):
    for j in range(n):
        v = corr.values[i, j]
        txt_color = '#fff' if abs(v) > 0.4 else '#8b949e'
        weight = 'bold' if abs(v) > 0.6 else 'normal'
        ax.text(j, i, f'{v:.2f}', ha='center', va='center',
                fontsize=9, color=txt_color, fontweight=weight)

cbar = plt.colorbar(im, ax=ax, shrink=0.8, pad=0.02)
cbar.ax.yaxis.set_tick_params(color=TEXT_C, labelcolor=TEXT_C)
cbar.outline.set_edgecolor(GRID_C)
ax.set_title('Pearson Correlation Matrix — All Numeric Stats',
             fontsize=13, fontweight='bold', color=TEXT_C, pad=12)
save('1_heatmap')

# ══════════════════════════════════════════════════════════════════════════════
# 2. RANKED PAIR TABLE — compute all unique pairs
# ══════════════════════════════════════════════════════════════════════════════
pairs = []
# exclude Total from scatter (it's a derived sum of the others)
scatter_cols = ['HP','Attack','Defense','Sp. Atk','Sp. Def','Speed']
all_cols = STAT_COLS  # for the full table

for c1, c2 in itertools.combinations(all_cols, 2):
    r_p, p_p = pearsonr(df[c1], df[c2])
    r_s, _   = spearmanr(df[c1], df[c2])
    pairs.append({
        'col1': c1, 'col2': c2,
        'pearson': round(r_p, 3), 'spearman': round(r_s, 3),
        'abs': abs(r_p),
        'direction': 'Positive' if r_p > 0 else 'Negative',
        'strength': 'Strong' if abs(r_p) > 0.6 else ('Moderate' if abs(r_p) > 0.3 else 'Weak'),
        'p_val': round(p_p, 4)
    })

pairs.sort(key=lambda x: -x['abs'])

with open('corr_pairs.json', 'w') as f:
    json.dump(pairs, f, indent=2)

print("Top 10 pairs:")
for p in pairs[:10]:
    print(f"  {p['col1']:10s} vs {p['col2']:10s}  r={p['pearson']:+.3f}  ({p['strength']} {p['direction']})")

# ══════════════════════════════════════════════════════════════════════════════
# 3. SCATTER PLOTS — top 6 non-trivial pairs (excluding Total)
# ══════════════════════════════════════════════════════════════════════════════
# top 6 pairs excluding Total
top6 = [p for p in pairs if p['col1'] != 'Total' and p['col2'] != 'Total'][:6]

fig, axes = plt.subplots(2, 3, figsize=(15, 9))
fig.patch.set_facecolor(BG)
fig.suptitle('Top 6 Correlated Pairs — Scatter Plots', color=TEXT_C,
             fontsize=14, fontweight='bold', y=1.01)

for i, pair in enumerate(top6):
    ax = axes[i // 3][i % 3]
    c1, c2 = pair['col1'], pair['col2']
    x, y = df[c1], df[c2]

    # colour by legendary
    colors_scatter = ['#7c3aed' if leg else '#3b82f6' for leg in df['Legendary']]
    ax.scatter(x, y, c=colors_scatter, alpha=0.4, s=18, linewidths=0)

    # regression line
    m, b = np.polyfit(x, y, 1)
    xl = np.array([x.min(), x.max()])
    ax.plot(xl, m*xl+b, color='#fbbf24', linewidth=1.8, linestyle='--', zorder=5)

    r = pair['pearson']
    ax.set_xlabel(c1, fontsize=9)
    ax.set_ylabel(c2, fontsize=9)
    ax.set_title(f'{c1} vs {c2}   r = {r:+.3f}', fontsize=10, fontweight='bold', color=TEXT_C)
    style_ax(ax)

# legend
leg_patch  = mpatches.Patch(color='#7c3aed', label='Legendary')
norm_patch = mpatches.Patch(color='#3b82f6', label='Non-Legendary')
fig.legend(handles=[norm_patch, leg_patch], loc='lower center', ncol=2,
           facecolor='#1c2128', edgecolor=GRID_C, labelcolor=TEXT_C,
           fontsize=10, bbox_to_anchor=(0.5, -0.04))
save('2_scatter_top6')

# ══════════════════════════════════════════════════════════════════════════════
# 4. INDIVIDUAL SCATTER for the 4 most interesting pairs (with Total excluded)
# ══════════════════════════════════════════════════════════════════════════════
key_pairs = [
    ('Sp. Atk', 'Sp. Def', 'Special attackers tend to be strong defenders too'),
    ('Attack',  'Defense', 'Physical stats — are they correlated?'),
    ('Attack',  'Speed',   'Fast Pokémon — are they also powerful?'),
    ('HP',      'Defense', 'Is bulk (HP + Defense) designed together?'),
]

for c1, c2, title in key_pairs:
    fig, ax = plt.subplots(figsize=(7, 5))
    fig.patch.set_facecolor(BG)
    x, y = df[c1], df[c2]
    r_val, _ = pearsonr(x, y)
    colors_s = ['#7c3aed' if l else '#3b82f6' for l in df['Legendary']]
    ax.scatter(x, y, c=colors_s, alpha=0.45, s=22, linewidths=0)
    m, b = np.polyfit(x, y, 1)
    xl = np.array([x.min(), x.max()])
    ax.plot(xl, m*xl+b, color='#fbbf24', lw=2, ls='--')
    ax.set_xlabel(c1, fontsize=10)
    ax.set_ylabel(c2, fontsize=10)
    ax.set_title(f'{c1} vs {c2}   r = {r_val:+.3f}\n{title}', fontsize=10,
                 fontweight='bold', color=TEXT_C, pad=8)
    leg_p  = mpatches.Patch(color='#7c3aed', label='Legendary')
    norm_p = mpatches.Patch(color='#3b82f6', label='Normal')
    ax.legend(handles=[norm_p, leg_p], facecolor='#1c2128', edgecolor=GRID_C,
              labelcolor=TEXT_C, fontsize=9)
    style_ax(ax)
    safe1 = c1.replace(' ','_').replace('.','')
    safe2 = c2.replace(' ','_').replace('.','')
    save(f'3_scatter_{safe1}_vs_{safe2}')

print('\n✅ All correlation charts saved → charts/corr/')
