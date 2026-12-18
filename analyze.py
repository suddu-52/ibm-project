import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import json
import warnings
warnings.filterwarnings('ignore')

# ── Output folder ──────────────────────────────────────────────────────────────
import os
os.makedirs('charts', exist_ok=True)

# ══════════════════════════════════════════════════════════════════════════════
# 1. LOAD & CLEAN
# ══════════════════════════════════════════════════════════════════════════════
df = pd.read_csv('Pokemon.csv')

raw_shape = df.shape
raw_nulls = df.isnull().sum().to_dict()

# Fill missing Type 2 with "None"
df['Type 2'] = df['Type 2'].fillna('None')

# Rename columns for convenience
df.columns = [c.strip().replace(' ', '_').replace('.', '') for c in df.columns]
# After rename: #, Name, Type_1, Type_2, Total, HP, Attack, Defense, Sp_Atk, Sp_Def, Speed, Generation, Legendary

clean_shape = df.shape
clean_nulls = df.isnull().sum().to_dict()

STAT_COLS = ['Total', 'HP', 'Attack', 'Defense', 'Sp_Atk', 'Sp_Def', 'Speed']

# ══════════════════════════════════════════════════════════════════════════════
# 2. DESCRIPTIVE STATISTICS
# ══════════════════════════════════════════════════════════════════════════════
desc = df[STAT_COLS].describe().round(2)
desc_dict = desc.to_dict()

legendary_counts = df['Legendary'].value_counts().to_dict()
generation_counts = df['Generation'].value_counts().sort_index().to_dict()
type1_counts = df['Type_1'].value_counts().to_dict()
type2_counts = {k: v for k, v in df['Type_2'].value_counts().to_dict().items() if k != 'None'}

top5_total   = df.nlargest(5, 'Total')[['Name','Type_1','Total']].to_dict(orient='records')
top5_attack  = df.nlargest(5, 'Attack')[['Name','Type_1','Attack']].to_dict(orient='records')
top5_speed   = df.nlargest(5, 'Speed')[['Name','Type_1','Speed']].to_dict(orient='records')

legendary_df = df[df['Legendary'] == True]
normal_df    = df[df['Legendary'] == False]

legendary_avg = legendary_df[STAT_COLS].mean().round(2).to_dict()
normal_avg    = normal_df[STAT_COLS].mean().round(2).to_dict()

# ══════════════════════════════════════════════════════════════════════════════
# 3. CHARTS
# ══════════════════════════════════════════════════════════════════════════════
TYPE_COLORS = {
    'Fire':'#FF6B35','Water':'#4FC3F7','Grass':'#66BB6A','Electric':'#FFEE58',
    'Psychic':'#EC407A','Ice':'#80DEEA','Dragon':'#7E57C2','Dark':'#5D4037',
    'Fighting':'#EF5350','Poison':'#AB47BC','Ground':'#BCAAA4','Flying':'#90CAF9',
    'Bug':'#D4E157','Rock':'#BDBDBD','Ghost':'#7E57C2','Steel':'#B0BEC5',
    'Normal':'#A5D6A7','Fairy':'#F48FB1','None':'#CFD8DC',
}

def save(name):
    plt.tight_layout()
    plt.savefig(f'charts/{name}.png', dpi=130, bbox_inches='tight')
    plt.close()

# ── Chart 1: Type 1 distribution (horizontal bar) ─────────────────────────────
fig, ax = plt.subplots(figsize=(10, 7))
t1 = df['Type_1'].value_counts().sort_values()
colors = [TYPE_COLORS.get(t, '#90A4AE') for t in t1.index]
bars = ax.barh(t1.index, t1.values, color=colors, edgecolor='white', linewidth=0.5)
ax.set_xlabel('Number of Pokémon', fontsize=11)
ax.set_title('Pokémon Count by Primary Type (Type 1)', fontsize=13, fontweight='bold')
for bar, val in zip(bars, t1.values):
    ax.text(val + 0.5, bar.get_y() + bar.get_height()/2, str(val), va='center', fontsize=9)
ax.set_facecolor('#f9f9f9')
fig.patch.set_facecolor('#ffffff')
save('chart1_type1_distribution')

# ── Chart 2: Average stats by Generation (grouped bar) ───────────────────────
fig, ax = plt.subplots(figsize=(11, 6))
gen_stats = df.groupby('Generation')[['Attack','Defense','Speed','HP']].mean().round(1)
x = np.arange(len(gen_stats))
w = 0.2
stat_colors = ['#EF5350','#42A5F5','#66BB6A','#FFA726']
for i, (col, color) in enumerate(zip(['Attack','Defense','Speed','HP'], stat_colors)):
    ax.bar(x + i*w, gen_stats[col], w, label=col, color=color, edgecolor='white')
ax.set_xticks(x + w*1.5)
ax.set_xticklabels([f'Gen {g}' for g in gen_stats.index])
ax.set_ylabel('Average Stat Value')
ax.set_title('Average Key Stats by Generation', fontsize=13, fontweight='bold')
ax.legend()
ax.set_facecolor('#f9f9f9')
fig.patch.set_facecolor('#ffffff')
save('chart2_stats_by_generation')

# ── Chart 3: Legendary vs Non-Legendary – avg stats radar ───────────────────
categories = ['HP','Attack','Defense','Sp_Atk','Sp_Def','Speed']
N = len(categories)
angles = [n / float(N) * 2 * np.pi for n in range(N)]
angles += angles[:1]

fig, ax = plt.subplots(figsize=(7, 7), subplot_kw=dict(polar=True))
l_vals = [legendary_avg[c] for c in categories] + [legendary_avg[categories[0]]]
n_vals = [normal_avg[c] for c in categories] + [normal_avg[categories[0]]]
ax.plot(angles, l_vals, 'o-', linewidth=2, color='#7E57C2', label='Legendary')
ax.fill(angles, l_vals, alpha=0.25, color='#7E57C2')
ax.plot(angles, n_vals, 'o-', linewidth=2, color='#26A69A', label='Non-Legendary')
ax.fill(angles, n_vals, alpha=0.25, color='#26A69A')
ax.set_xticks(angles[:-1])
ax.set_xticklabels(categories, fontsize=11)
ax.set_title('Legendary vs Non-Legendary\nAverage Stats', fontsize=13, fontweight='bold', pad=20)
ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1))
fig.patch.set_facecolor('#ffffff')
save('chart3_legendary_radar')

# ── Chart 4: Total stat score distribution (histogram) ───────────────────────
fig, ax = plt.subplots(figsize=(9, 5))
ax.hist(normal_df['Total'], bins=30, color='#42A5F5', alpha=0.7, label='Non-Legendary', edgecolor='white')
ax.hist(legendary_df['Total'], bins=15, color='#7E57C2', alpha=0.8, label='Legendary', edgecolor='white')
ax.set_xlabel('Total Base Stat', fontsize=11)
ax.set_ylabel('Count')
ax.set_title('Distribution of Total Base Stats', fontsize=13, fontweight='bold')
ax.legend()
ax.set_facecolor('#f9f9f9')
fig.patch.set_facecolor('#ffffff')
save('chart4_total_distribution')

# ── Chart 5: Top 10 Type 1 – Average Total (bar) ─────────────────────────────
fig, ax = plt.subplots(figsize=(10, 5))
top_types = df.groupby('Type_1')['Total'].mean().sort_values(ascending=False).head(10)
colors5 = [TYPE_COLORS.get(t, '#90A4AE') for t in top_types.index]
bars5 = ax.bar(top_types.index, top_types.values, color=colors5, edgecolor='white')
ax.set_ylabel('Average Total Base Stat')
ax.set_title('Top 10 Types by Average Total Base Stat', fontsize=13, fontweight='bold')
for bar, val in zip(bars5, top_types.values):
    ax.text(bar.get_x() + bar.get_width()/2, val + 2, f'{val:.0f}', ha='center', fontsize=9)
ax.set_facecolor('#f9f9f9')
fig.patch.set_facecolor('#ffffff')
save('chart5_type_avg_total')

# ── Chart 6: Correlation heatmap ─────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 6))
corr = df[STAT_COLS].corr().round(2)
im = ax.imshow(corr.values, cmap='RdYlGn', vmin=-1, vmax=1)
ax.set_xticks(range(len(STAT_COLS)))
ax.set_yticks(range(len(STAT_COLS)))
ax.set_xticklabels(STAT_COLS, rotation=45, ha='right')
ax.set_yticklabels(STAT_COLS)
for i in range(len(STAT_COLS)):
    for j in range(len(STAT_COLS)):
        ax.text(j, i, corr.values[i, j], ha='center', va='center', fontsize=9,
                color='black' if abs(corr.values[i,j]) < 0.7 else 'white')
plt.colorbar(im, ax=ax, shrink=0.8)
ax.set_title('Stat Correlation Heatmap', fontsize=13, fontweight='bold')
fig.patch.set_facecolor('#ffffff')
save('chart6_correlation_heatmap')

# ── Chart 7: Pie – Legendary split ───────────────────────────────────────────
fig, ax = plt.subplots(figsize=(6, 6))
sizes = [legendary_counts.get(True,0), legendary_counts.get(False,0)]
labels = [f"Legendary\n({sizes[0]})", f"Non-Legendary\n({sizes[1]})"]
ax.pie(sizes, labels=labels, colors=['#7E57C2','#42A5F5'],
       autopct='%1.1f%%', startangle=90, wedgeprops={'edgecolor':'white','linewidth':2})
ax.set_title('Legendary vs Non-Legendary Split', fontsize=13, fontweight='bold')
fig.patch.set_facecolor('#ffffff')
save('chart7_legendary_pie')

# ══════════════════════════════════════════════════════════════════════════════
# 4. EXPORT JSON for HTML
# ══════════════════════════════════════════════════════════════════════════════
results = {
    "raw_shape": list(raw_shape),
    "clean_shape": list(clean_shape),
    "raw_nulls": raw_nulls,
    "clean_nulls": clean_nulls,
    "desc": {stat: {k: float(v) for k,v in vals.items()} for stat, vals in desc_dict.items()},
    "generation_counts": {str(k): v for k,v in generation_counts.items()},
    "type1_counts": type1_counts,
    "legendary_counts": {str(k): v for k,v in legendary_counts.items()},
    "top5_total": top5_total,
    "top5_attack": top5_attack,
    "top5_speed": top5_speed,
    "legendary_avg": legendary_avg,
    "normal_avg": normal_avg,
}

with open('analysis_results.json', 'w') as f:
    json.dump(results, f, indent=2, default=str)

print("✅ Analysis complete. Charts saved to ./charts/ | results in analysis_results.json")
