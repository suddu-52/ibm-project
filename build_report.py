import base64, json, os

def img64(path):
    with open(path, 'rb') as f:
        return base64.b64encode(f.read()).decode()

charts = {
    'type1':     img64('charts/chart1_type1_distribution.png'),
    'gen':       img64('charts/chart2_stats_by_generation.png'),
    'radar':     img64('charts/chart3_legendary_radar.png'),
    'hist':      img64('charts/chart4_total_distribution.png'),
    'type_avg':  img64('charts/chart5_type_avg_total.png'),
    'corr':      img64('charts/chart6_correlation_heatmap.png'),
    'pie':       img64('charts/chart7_legendary_pie.png'),
    # manipulation charts
    'M1_type_heatmap': img64('charts/manip/M1_stats_by_type_heatmap.png'),
    'M2_top_types':    img64('charts/manip/M2_top_types_bar.png'),
    'M3_bulk_top10':   img64('charts/manip/M3_bulk_top10.png'),
    'M4_speed_tier':   img64('charts/manip/M4_speed_tier_pie.png'),
    'M5_total_band':   img64('charts/manip/M5_total_band_bar.png'),
    'M6_pivot':        img64('charts/manip/M6_pivot_heatmap.png'),
    # statistics charts
    'S1_group_means':  img64('charts/stats/S1_group_means_bar.png'),
    'S2_violin':       img64('charts/stats/S2_ttest_violin.png'),
    'S3_bootstrap':    img64('charts/stats/S3_bootstrap_hist.png'),
    'S4_anova_box':    img64('charts/stats/S4_anova_box.png'),
    'S5_qq':           img64('charts/stats/S5_normality_qq.png'),
    # visualisation charts
    'V1_radar':        img64('charts/viz/V1_radar_legendary.png'),
    'V2_box_type':     img64('charts/viz/V2_box_total_by_type.png'),
    'V3_atk_def':      img64('charts/viz/V3_scatter_atk_def.png'),
    'V4_hp_spd':       img64('charts/viz/V4_scatter_hp_speed.png'),
    'V5_gen_line':     img64('charts/viz/V5_gen_line.png'),
    'V6_type_count':   img64('charts/viz/V6_type_count_bar.png'),
    # correlation charts
    'corr_heatmap':    img64('charts/corr/1_heatmap.png'),
    'corr_scatter6':   img64('charts/corr/2_scatter_top6.png'),
    'corr_spatkspdef': img64('charts/corr/3_scatter_Sp_Atk_vs_Sp_Def.png'),
    'corr_atkdef':     img64('charts/corr/3_scatter_Attack_vs_Defense.png'),
    'corr_atkspd':     img64('charts/corr/3_scatter_Attack_vs_Speed.png'),
    'corr_hpdef':      img64('charts/corr/3_scatter_HP_vs_Defense.png'),
    # distribution charts
    'dist_hist_grid':  img64('charts/dist/A_hist_grid.png'),
    'dist_boxplot_all':img64('charts/dist/B_boxplot_all.png'),
    'dist_Total':      img64('charts/dist/C_Total.png'),
    'dist_HP':         img64('charts/dist/C_HP.png'),
    'dist_Attack':     img64('charts/dist/C_Attack.png'),
    'dist_Defense':    img64('charts/dist/C_Defense.png'),
    'dist_SpAtk':      img64('charts/dist/C_Sp_Atk.png'),
    'dist_SpDef':      img64('charts/dist/C_Sp_Def.png'),
    'dist_Speed':      img64('charts/dist/C_Speed.png'),
    'dist_type1_bar':  img64('charts/dist/D_type1_bar.png'),
    'dist_gen_bar':    img64('charts/dist/D_generation_bar.png'),
    'dist_leg_pie':    img64('charts/dist/D_legendary_pie.png'),
}

with open('analysis_results.json') as f:
    r = json.load(f)

with open('pokemon_rows.json') as f:
    all_rows = json.load(f)

with open('dist_stats.json') as f:
    ds = json.load(f)

with open('corr_pairs.json') as f:
    corr_pairs = json.load(f)

with open('manip_results.json') as f:
    mr = json.load(f)

with open('stats_results.json') as f:
    sr = json.load(f)

TYPE_BADGE = {
    'Fire':'#FF6B35','Water':'#4FC3F7','Grass':'#66BB6A','Electric':'#FFEE58',
    'Psychic':'#EC407A','Ice':'#80DEEA','Dragon':'#7E57C2','Dark':'#8D6E63',
    'Fighting':'#EF5350','Poison':'#AB47BC','Ground':'#BCAAA4','Flying':'#90CAF9',
    'Bug':'#8BC34A','Rock':'#9E9E9E','Ghost':'#5C6BC0','Steel':'#90A4AE',
    'Normal':'#A5D6A7','Fairy':'#F48FB1','None':'#4b5563',
}

def badge(t):
    c = TYPE_BADGE.get(t, '#4b5563')
    text_c = '#1a1a2e' if t in ('Electric','Ice','Ground','Flying','Bug','Normal','Fairy','Steel') else '#fff'
    return f'<span style="background:{c};color:{text_c};padding:2px 8px;border-radius:12px;font-size:11px;font-weight:600">{t}</span>'

def kpi(label, value, sub=''):
    sub_html = f'<div class="kpi-sub">{sub}</div>' if sub else ''
    return f'<div class="kpi"><div class="kpi-val">{value}</div><div class="kpi-label">{label}</div>{sub_html}</div>'

def row5(items, val_key, val_label):
    rows = ''
    for i, x in enumerate(items):
        rows += f'<tr><td class="rank">#{i+1}</td><td>{x["Name"]}</td><td>{badge(x["Type_1"])}</td><td class="stat">{x[val_key]}</td></tr>'
    return f'<table class="top5"><thead><tr><th></th><th>Name</th><th>Type</th><th>{val_label}</th></tr></thead><tbody>{rows}</tbody></table>'

def stat_row(stat, d):
    return f'<tr><td class="sname">{stat}</td><td>{d["mean"]:.1f}</td><td>{d["std"]:.1f}</td><td>{d["min"]:.0f}</td><td>{d["25%"]:.0f}</td><td>{d["50%"]:.0f}</td><td>{d["75%"]:.0f}</td><td>{d["max"]:.0f}</td></tr>'

stats_rows = ''.join(stat_row(s, r['desc'][s]) for s in ['Total','HP','Attack','Defense','Sp_Atk','Sp_Def','Speed'])

gen_items = ''.join(
    f'<div class="gen-bar"><div class="gen-label">Gen {g}</div>'
    f'<div class="gen-track"><div class="gen-fill" style="width:{v/166*100:.0f}%">{v}</div></div></div>'
    for g, v in r['generation_counts'].items()
)

legendary_pct = round(r['legendary_counts']['True'] / 800 * 100, 1)

def leg_badge(val):
    if str(val).lower() == 'true':
        return '<span style="background:#7c3aed;color:#e9d5ff;padding:1px 7px;border-radius:10px;font-size:11px;font-weight:700">★ Yes</span>'
    return '<span style="background:#1f2937;color:#6b7280;padding:1px 7px;border-radius:10px;font-size:11px">No</span>'

data_rows_html = ''
for row in all_rows:
    data_rows_html += (
        f'<tr>'
        f'<td class="tc">{row["#"]}</td>'
        f'<td class="tname">{row["Name"]}</td>'
        f'<td>{badge(row["Type_1"])}</td>'
        f'<td>{badge(row["Type_2"])}</td>'
        f'<td class="tnum bold-col">{row["Total"]}</td>'
        f'<td class="tnum">{row["HP"]}</td>'
        f'<td class="tnum">{row["Attack"]}</td>'
        f'<td class="tnum">{row["Defense"]}</td>'
        f'<td class="tnum">{row["Sp_Atk"]}</td>'
        f'<td class="tnum">{row["Sp_Def"]}</td>'
        f'<td class="tnum">{row["Speed"]}</td>'
        f'<td class="tnum">{row["Generation"]}</td>'
        f'<td>{leg_badge(row["Legendary"])}</td>'
        f'</tr>'
    )

legendary_diff_rows = "".join(
    f'<tr><td class="sname">{s}</td>'
    f'<td style="color:#a78bfa;font-weight:700">{r["legendary_avg"][s]}</td>'
    f'<td style="color:#34d399;font-weight:700">{r["normal_avg"][s]}</td>'
    f'<td style="color:#f87171;font-weight:700">+{r["legendary_avg"][s]-r["normal_avg"][s]:.1f}</td></tr>'
    for s in ["Total","HP","Attack","Defense","Sp_Atk","Sp_Def","Speed"]
)

# ── Distribution stat cards (Python-generated, one per numeric stat) ─────────
STAT_CHART_KEYS = {
    'Total':'dist_Total','HP':'dist_HP','Attack':'dist_Attack',
    'Defense':'dist_Defense','Sp. Atk':'dist_SpAtk','Sp. Def':'dist_SpDef','Speed':'dist_Speed'
}
STAT_COLORS_HEX = {
    'Total':'#7c3aed','HP':'#2563eb','Attack':'#dc2626',
    'Defense':'#16a34a','Sp. Atk':'#d97706','Sp. Def':'#0891b2','Speed':'#9333ea'
}
STAT_DESC = {
    'Total':   'Sum of all 6 stats — the best single measure of overall power.',
    'HP':      'Damage absorbed before fainting. Blissey (255) is a massive outlier.',
    'Attack':  'Raw physical damage. Right-skewed with a long tail to 190.',
    'Defense': 'Physical damage resistance. Shuckle (230) is a defensive wall outlier.',
    'Sp. Atk': 'Special/elemental attack power. Mirrors Attack in shape.',
    'Sp. Def': 'Special damage resistance. Similar spread to Defense.',
    'Speed':   'Turn order. Near-normal shape — the most balanced spread of all stats.',
}

def shape_class(shape):
    if 'Right'  in shape: return 'shape-right'
    if 'Left'   in shape: return 'shape-left'
    return 'shape-normal'

def skew_class(v):
    if v > 0.3:  return 'dist-skew-pos'
    if v < -0.3: return 'dist-skew-neg'
    return 'dist-skew-zero'

dist_cards_list = []
for col, ck in STAT_CHART_KEYS.items():
    d = ds[col]
    sc = shape_class(d['shape'])
    skc = skew_class(d['skew'])
    color = STAT_COLORS_HEX[col]
    desc  = STAT_DESC[col]
    card = f'''          <div class="dist-stat-card">
            <div class="dist-stat-header">
              <span class="dist-stat-name" style="color:{color}">{col}</span>
              <span class="dist-shape-pill {sc}">{d['shape']}</span>
            </div>
            <div class="dist-stat-nums">
              <div class="dist-num-cell"><div class="dist-num-val">{d['mean']}</div><div class="dist-num-lbl">Mean</div></div>
              <div class="dist-num-cell"><div class="dist-num-val">{d['median']}</div><div class="dist-num-lbl">Median</div></div>
              <div class="dist-num-cell"><div class="dist-num-val">{d['std']}</div><div class="dist-num-lbl">Std Dev</div></div>
              <div class="dist-num-cell"><div class="dist-num-val">{d['min']}–{d['max']}</div><div class="dist-num-lbl">Range</div></div>
            </div>
            <div class="dist-stat-extra">
              <div class="dist-extra-item"><div class="dist-extra-lbl">Q1 / Q3</div><div class="dist-extra-val">{d['q1']} / {d['q3']}</div></div>
              <div class="dist-extra-item"><div class="dist-extra-lbl">IQR</div><div class="dist-extra-val">{d['iqr']}</div></div>
              <div class="dist-extra-item"><div class="dist-extra-lbl">Skewness</div><div class="dist-extra-val {skc}">{d['skew']:+.2f}</div></div>
              <div class="dist-extra-item"><div class="dist-extra-lbl">Outliers</div><div class="dist-extra-val {'dist-outlier-val' if d['outliers']>0 else ''}">{d['outliers']}</div></div>
            </div>
            <div style="padding:8px 14px 6px;font-size:11px;color:#8b949e;border-bottom:1px solid #21262d">{desc}</div>
            <div class="dist-stat-chart"><img src="data:image/png;base64,{{charts['{ck}']}}" alt="{col} distribution"></div>
          </div>'''
    dist_cards_list.append(card)

dist_cards = '\n'.join(dist_cards_list)

# ── Correlation pair table rows ───────────────────────────────────────────────
def strength_pill(s, d):
    if s == 'Strong':
        col = '#34d399' if d == 'Positive' else '#f87171'
        bg  = '#052e16' if d == 'Positive' else '#2a0f0f'
        bdr = '#0a4a26' if d == 'Positive' else '#4a1515'
    elif s == 'Moderate':
        col = '#fbbf24'; bg = '#2a1a00'; bdr = '#4a3000'
    else:
        col = '#8b949e'; bg = '#1c2128'; bdr = '#30363d'
    arrow = '↑' if d == 'Positive' else '↓'
    return f'<span style="background:{bg};color:{col};border:1px solid {bdr};font-size:10px;font-weight:700;padding:2px 7px;border-radius:4px">{arrow} {s}</span>'

corr_rows_html = ''
for i, p in enumerate(corr_pairs):
    bar_w = int(p['abs'] * 100)
    bar_c = '#34d399' if p['pearson'] > 0 else '#f87171'
    corr_rows_html += (
        f'<tr>'
        f'<td style="color:#6e7681;font-size:11px;padding:7px 10px">{i+1}</td>'
        f'<td style="font-weight:700;color:#a78bfa;padding:7px 10px">{p["col1"]}</td>'
        f'<td style="font-weight:700;color:#a78bfa;padding:7px 10px">{p["col2"]}</td>'
        f'<td style="padding:7px 10px"><div style="display:flex;align-items:center;gap:8px">'
        f'<div style="width:{bar_w}px;max-width:80px;height:6px;background:{bar_c};border-radius:3px;flex-shrink:0"></div>'
        f'<span style="font-weight:700;color:{bar_c};font-size:12px">{p["pearson"]:+.3f}</span></div></td>'
        f'<td style="padding:7px 10px;color:#c9d1d9;font-size:12px">{p["spearman"]:+.3f}</td>'
        f'<td style="padding:7px 10px">{strength_pill(p["strength"], p["direction"])}</td>'
        f'</tr>'
    )

# ── Section 5: Manipulation — derived column table rows ──────────────────────
derived_rows = '''
<tr><td style="color:#a78bfa;font-weight:700;padding:7px 12px">bulk_score</td><td style="padding:7px 12px;color:#c9d1d9">HP + Defense + Sp_Def</td><td style="padding:7px 12px;color:#8b949e">Total physical + special durability</td><td style="padding:7px 12px;color:#fbbf24">Numeric</td></tr>
<tr><td style="color:#a78bfa;font-weight:700;padding:7px 12px">attack_ratio</td><td style="padding:7px 12px;color:#c9d1d9">Attack / (Attack + Sp_Atk + 1)</td><td style="padding:7px 12px;color:#8b949e">0=special specialist, 1=physical specialist</td><td style="padding:7px 12px;color:#fbbf24">Numeric</td></tr>
<tr><td style="color:#a78bfa;font-weight:700;padding:7px 12px">speed_tier</td><td style="padding:7px 12px;color:#c9d1d9">pd.qcut(Speed, 4)</td><td style="padding:7px 12px;color:#8b949e">Slow / Moderate / Fast / Very Fast</td><td style="padding:7px 12px;color:#2dd4bf">Ordinal</td></tr>
<tr><td style="color:#a78bfa;font-weight:700;padding:7px 12px">total_band</td><td style="padding:7px 12px;color:#c9d1d9">pd.cut(Total, [0,300,400,500,600,900])</td><td style="padding:7px 12px;color:#8b949e">Weak / Below Avg / Average / Strong / Elite</td><td style="padding:7px 12px;color:#2dd4bf">Ordinal</td></tr>
<tr><td style="color:#a78bfa;font-weight:700;padding:7px 12px">is_mega</td><td style="padding:7px 12px;color:#c9d1d9">"Mega" in Name</td><td style="padding:7px 12px;color:#8b949e">True if this is a Mega Evolution form</td><td style="padding:7px 12px;color:#fb923c">Boolean</td></tr>
'''

# stats by type table rows (top 10 by Total)
type_stats_sorted = sorted(mr['stats_by_type'], key=lambda x: -x['Total'])
type_rows = ''
for i, t in enumerate(type_stats_sorted):
    bar = int(t['Total'] / 600 * 100)
    color = '#a78bfa' if i == 0 else '#c9d1d9'
    type_rows += (
        f'<tr>'
        f'<td style="padding:7px 10px;font-size:11px;color:#6e7681">{i+1}</td>'
        f'<td style="padding:7px 10px;font-weight:700;color:{color}">{t["Type_1"]}</td>'
        f'<td style="padding:7px 10px;color:#8b949e">{t["Total_count"]}</td>'
        f'<td style="padding:7px 10px"><div style="display:flex;align-items:center;gap:6px">'
        f'<div style="width:{bar}px;max-width:80px;height:5px;background:#a78bfa;border-radius:3px"></div>'
        f'<span style="font-weight:700;color:{color}">{t["Total"]}</span></div></td>'
        f'<td style="padding:7px 10px;color:#c9d1d9">{t["Attack"]}</td>'
        f'<td style="padding:7px 10px;color:#c9d1d9">{t["Defense"]}</td>'
        f'<td style="padding:7px 10px;color:#c9d1d9">{t["Speed"]}</td>'
        f'</tr>'
    )

# bulk top 10 rows
bulk_rows = ''
for i, b in enumerate(mr['bulk_top10']):
    bulk_rows += (
        f'<tr>'
        f'<td style="padding:7px 10px;font-size:11px;color:#6e7681">{i+1}</td>'
        f'<td style="padding:7px 10px;font-weight:700;color:#e6edf3">{b["Name"]}</td>'
        f'<td style="padding:7px 10px">{badge(b["Type_1"])}</td>'
        f'<td style="padding:7px 10px;font-weight:800;color:#34d399">{b["bulk_score"]}</td>'
        f'<td style="padding:7px 10px;color:#c9d1d9">{b["HP"]}</td>'
        f'<td style="padding:7px 10px;color:#c9d1d9">{b["Defense"]}</td>'
        f'<td style="padding:7px 10px;color:#c9d1d9">{b["Sp_Def"]}</td>'
        f'</tr>'
    )

# total_band summary
tb = mr['total_band_counts']
total_band_rows = ''.join(
    f'<tr><td style="padding:7px 12px;font-weight:700;color:#a78bfa">{k}</td>'
    f'<td style="padding:7px 12px;color:#c9d1d9">{v}</td>'
    f'<td style="padding:7px 12px;color:#8b949e">{v/800*100:.1f}%</td></tr>'
    for k, v in [('Weak (≤300)',tb['Weak']),('Below Avg (301–400)',tb['Below Avg']),
                 ('Average (401–500)',tb['Average']),('Strong (501–600)',tb['Strong']),
                 ('Elite (601+)',tb['Elite'])]
)

# pivot table HTML
piv = mr['pivot_gen_legendary']
pivot_rows = ''
for gen in ['1','2','3','4','5','6']:
    norm = piv['false'][gen]; leg = piv['true'][gen]; tot = norm + leg
    pct = round(leg/tot*100,1)
    pivot_rows += (
        f'<tr><td style="padding:7px 12px;font-weight:700;color:#a78bfa">Gen {gen}</td>'
        f'<td style="padding:7px 12px;color:#34d399">{norm}</td>'
        f'<td style="padding:7px 12px;color:#c084fc">{leg}</td>'
        f'<td style="padding:7px 12px;color:#fbbf24">{tot}</td>'
        f'<td style="padding:7px 12px;color:#8b949e">{pct}%</td></tr>'
    )

# ── Section 6: Statistics test rows ──────────────────────────────────────────
def test_card(test_name, h0, h1, stat_label, stat_val, p_val, effect_label, effect_val, decision, verdict_color):
    dec_color = '#34d399' if 'Reject' in decision else '#fbbf24'
    return f'''<div class="stat-test-card">
  <div class="stat-test-name">{test_name}</div>
  <div class="stat-test-grid">
    <div class="stat-test-row"><div class="stk">H₀</div><div class="stv">{h0}</div></div>
    <div class="stat-test-row"><div class="stk">H₁</div><div class="stv">{h1}</div></div>
    <div class="stat-test-row"><div class="stk">{stat_label}</div><div class="stv" style="color:#a78bfa;font-weight:700">{stat_val}</div></div>
    <div class="stat-test-row"><div class="stk">p-value</div><div class="stv" style="color:{dec_color};font-weight:700">{p_val}</div></div>
    <div class="stat-test-row"><div class="stk">{effect_label}</div><div class="stv" style="color:#fbbf24;font-weight:700">{effect_val}</div></div>
    <div class="stat-test-row"><div class="stk">Decision</div><div class="stv" style="color:{dec_color};font-weight:800">{decision}</div></div>
  </div>
</div>'''

ttest_card = test_card(
    '🔬 Welch\'s t-test — Legendary vs Non-Legendary Total',
    'Mean Total of Legendary = Mean Total of Non-Legendary',
    'Mean Total of Legendary ≠ Mean Total of Non-Legendary',
    't-statistic', f'{sr["ttest_total"]["t_stat"]:.2f}',
    f'{sr["ttest_total"]["p_value"]:.2e}' if sr["ttest_total"]["p_value"] == 0 else f'{sr["ttest_total"]["p_value"]:.4f}',
    'Cohen\'s d', f'{sr["ttest_total"]["cohens_d"]:.3f} (Very Large)',
    sr['ttest_total']['conclusion'] + ' H₀',
    '#34d399'
)

anova_card = test_card(
    '📊 One-way ANOVA — Speed across 18 Types',
    'Mean Speed is equal across all Type_1 groups',
    'At least one Type_1 group has a different mean Speed',
    'F-statistic', f'{sr["anova_speed"]["f_stat"]:.4f}',
    f'{sr["anova_speed"]["p_value"]:.2e}' if sr["anova_speed"]["p_value"] == 0 else f'{sr["anova_speed"]["p_value"]:.4f}',
    'Effect', 'Significant (p < 0.001)',
    sr['anova_speed']['conclusion'] + ' H₀',
    '#34d399'
)

chi2_card = test_card(
    '📋 Chi-Square — Legendary Status vs Generation',
    'Legendary distribution is independent of Generation',
    'Legendary distribution depends on Generation',
    'χ² statistic', f'{sr["chi2_legendary_gen"]["chi2"]:.4f}',
    f'{sr["chi2_legendary_gen"]["p_value"]:.4f}',
    'Cramér\'s V', f'{sr["chi2_legendary_gen"]["cramers_v"]:.4f} (Weak)',
    sr['chi2_legendary_gen']['conclusion'] + ' H₀ — Not significant',
    '#fbbf24'
)

# descriptive group comparison rows
desc_rows = ''
for stat in ['Total','HP','Attack','Defense','Sp_Atk','Sp_Def','Speed']:
    l = sr['descriptive_legendary'][stat]
    n = sr['descriptive_normal'][stat]
    diff = round(l['mean'] - n['mean'], 1)
    desc_rows += (
        f'<tr>'
        f'<td style="padding:7px 10px;font-weight:700;color:#a78bfa">{stat}</td>'
        f'<td style="padding:7px 10px;color:#c084fc;font-weight:600">{l["mean"]}</td>'
        f'<td style="padding:7px 10px;color:#c084fc">{l["cv"]}%</td>'
        f'<td style="padding:7px 10px;color:#60a5fa;font-weight:600">{n["mean"]}</td>'
        f'<td style="padding:7px 10px;color:#60a5fa">{n["cv"]}%</td>'
        f'<td style="padding:7px 10px;color:#34d399;font-weight:700">+{diff}</td>'
        f'</tr>'
    )

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pokémon — Data Analysis Report</title>
<style>
/* ── Reset ───────────────────────────────────────────────────── */
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{height:100%;overflow:hidden}}
body{{font-family:-apple-system,"Segoe UI",system-ui,sans-serif;background:#0d1117;color:#c9d1d9;font-size:14px;line-height:1.6;display:flex;flex-direction:column}}

/* ── Top header bar ──────────────────────────────────────────── */
#topbar{{
  background:linear-gradient(135deg,#1e1b4b 0%,#4c1d95 55%,#831843 100%);
  color:#fff;padding:18px 32px 16px;flex-shrink:0;
  display:flex;align-items:center;justify-content:space-between;gap:16px;
  border-bottom:1px solid #30363d;
}}
#topbar-left h1{{font-size:20px;font-weight:800;letter-spacing:-0.3px;color:#fff}}
#topbar-left p{{font-size:12px;opacity:0.7;margin-top:2px;color:#e2e8f0}}
.hbadge{{background:rgba(255,255,255,0.12);border:1px solid rgba(255,255,255,0.22);border-radius:20px;padding:3px 11px;font-size:11px;font-weight:600;color:#e2e8f0;white-space:nowrap}}
.badge-row{{display:flex;gap:7px;flex-wrap:wrap;justify-content:flex-end}}

/* ── Shell (left + center) ───────────────────────────────────── */
#shell{{display:flex;flex:1;overflow:hidden;min-height:0}}

/* ── LEFT NAV PANEL (30%) ────────────────────────────────────── */
#nav{{
  width:30%;min-width:220px;max-width:320px;
  background:#0d1117;border-right:1px solid #21262d;
  display:flex;flex-direction:column;overflow:hidden;flex-shrink:0;
}}
#nav-inner{{overflow-y:auto;flex:1;padding:20px 0 20px}}
#nav-inner::-webkit-scrollbar{{width:4px}}
#nav-inner::-webkit-scrollbar-thumb{{background:#30363d;border-radius:2px}}

/* Dataset mini-stats in sidebar */
.nav-dataset{{padding:16px 18px 14px;margin:0 12px 8px;background:#161b22;border:1px solid #21262d;border-radius:10px}}
.nav-dataset-title{{font-size:10px;text-transform:uppercase;letter-spacing:.6px;color:#8b949e;font-weight:700;margin-bottom:10px}}
.nav-ds-grid{{display:grid;grid-template-columns:1fr 1fr;gap:8px}}
.nav-ds-item{{text-align:center}}
.nav-ds-val{{font-size:18px;font-weight:800;color:#a78bfa}}
.nav-ds-lbl{{font-size:10px;color:#6e7681;text-transform:uppercase;letter-spacing:.4px}}

/* Chapter groups */
.nav-group{{margin:0 12px 4px}}
.nav-group-label{{font-size:10px;text-transform:uppercase;letter-spacing:.7px;color:#6e7681;font-weight:700;padding:10px 8px 5px}}
.nav-link{{
  display:flex;align-items:center;gap:10px;
  padding:8px 10px;border-radius:7px;cursor:pointer;
  font-size:13px;color:#8b949e;font-weight:500;
  transition:background .15s,color .15s;border:none;background:transparent;
  width:100%;text-align:left;
}}
.nav-link:hover{{background:#161b22;color:#c9d1d9}}
.nav-link.active{{background:#1c2128;color:#a78bfa;font-weight:700}}
.nav-link .nav-icon{{font-size:15px;width:22px;text-align:center;flex-shrink:0}}
.nav-link .nav-step{{
  display:inline-flex;align-items:center;justify-content:center;
  width:18px;height:18px;border-radius:50%;background:#21262d;
  font-size:9px;font-weight:800;color:#6e7681;flex-shrink:0;margin-left:auto;
}}
.nav-link.active .nav-step{{background:#4c1d95;color:#e9d5ff}}

/* Progress bar */
#progress-bar{{height:3px;background:#21262d;flex-shrink:0}}
#progress-fill{{height:100%;background:linear-gradient(90deg,#4c1d95,#a78bfa);width:0%;transition:width .3s ease}}

/* ── CENTER CONTENT PANEL (70%) ──────────────────────────────── */
#content{{flex:1;overflow-y:auto;background:#0d1117;padding:0}}
#content::-webkit-scrollbar{{width:6px}}
#content::-webkit-scrollbar-track{{background:#0d1117}}
#content::-webkit-scrollbar-thumb{{background:#30363d;border-radius:3px}}

/* ── Sections ────────────────────────────────────────────────── */
.section{{padding:32px 36px 20px;min-height:100vh;border-bottom:1px solid #21262d}}
.section:last-child{{border-bottom:none;min-height:auto}}

/* Section hero bar */
.section-hero{{display:flex;align-items:flex-start;gap:14px;margin-bottom:22px;padding-bottom:16px;border-bottom:2px solid #21262d}}
.section-hero-icon{{font-size:30px;line-height:1;flex-shrink:0;margin-top:3px}}
.section-hero-title{{font-size:22px;font-weight:800;color:#e6edf3;letter-spacing:-0.3px}}
.section-hero-sub{{font-size:13px;color:#8b949e;margin-top:3px}}
.chapter-tag{{display:inline-block;background:#1c2128;border:1px solid #30363d;color:#a78bfa;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.6px;padding:2px 8px;border-radius:4px;margin-bottom:6px}}

/* ── KPI ── */
.kpi-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:12px;margin-bottom:20px}}
.kpi{{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:16px 12px;text-align:center}}
.kpi-val{{font-size:24px;font-weight:800;color:#a78bfa}}
.kpi-label{{font-size:10px;color:#8b949e;margin-top:3px;font-weight:600;text-transform:uppercase;letter-spacing:.5px}}
.kpi-sub{{font-size:10px;color:#6e7681;margin-top:2px}}

/* ── Card ── */
.card{{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:20px 22px;margin-bottom:18px}}
h3{{font-size:14px;font-weight:700;margin:0 0 12px;color:#c9d1d9}}
.two-col{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}
.three-col{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:18px}}

/* ── Charts ── */
img.chart{{width:100%;border-radius:6px;border:1px solid #21262d}}

/* ── Insight callout ── */
.insight{{background:#0f1923;border-left:3px solid #a78bfa;border-radius:0 8px 8px 0;padding:12px 16px;margin:14px 0;font-size:13px;color:#c9d1d9}}
.insight strong{{color:#a78bfa}}

/* ── Stat table ── */
table.desc{{width:100%;border-collapse:collapse;font-size:13px}}
table.desc th{{background:#0d1117;text-align:center;padding:8px 10px;font-size:11px;color:#8b949e;border-bottom:2px solid #21262d;text-transform:uppercase;letter-spacing:.4px}}
table.desc td{{text-align:center;padding:7px 10px;border-bottom:1px solid #21262d;color:#c9d1d9}}
table.desc td.sname{{text-align:left;font-weight:700;color:#a78bfa}}
table.desc tr:hover td{{background:#1c2128}}

/* ── Top 5 table ── */
table.top5{{width:100%;border-collapse:collapse;font-size:13px}}
table.top5 th{{background:#0d1117;text-align:left;padding:7px 10px;font-size:11px;color:#8b949e;border-bottom:2px solid #21262d;text-transform:uppercase;letter-spacing:.5px}}
table.top5 td{{padding:7px 10px;border-bottom:1px solid #21262d;color:#c9d1d9}}
table.top5 td.rank{{font-weight:800;color:#6e7681;width:28px}}
table.top5 td.stat{{font-weight:700;color:#a78bfa;text-align:right}}
table.top5 tr:hover td{{background:#1c2128}}

/* ── Full dataset table ── */
.table-wrapper{{overflow-y:auto;max-height:296px;border:1px solid #21262d;border-radius:8px}}
.table-wrapper::-webkit-scrollbar{{width:5px;height:5px}}
.table-wrapper::-webkit-scrollbar-track{{background:#0d1117}}
.table-wrapper::-webkit-scrollbar-thumb{{background:#30363d;border-radius:3px}}
table.dataset{{width:100%;border-collapse:collapse;font-size:12px;min-width:900px}}
table.dataset thead th{{position:sticky;top:0;z-index:2;text-align:center;padding:9px 10px;font-size:10px;text-transform:uppercase;letter-spacing:.4px;border-bottom:2px solid #30363d;white-space:nowrap}}
table.dataset thead th:nth-child(2){{text-align:left}}
table.dataset tbody tr:nth-child(even){{background:#0d1117}}
table.dataset tbody tr:nth-child(odd){{background:#161b22}}
table.dataset tbody tr:hover td{{background:#1c2128}}
table.dataset td{{padding:6px 10px;color:#c9d1d9;text-align:center;white-space:nowrap;border-bottom:1px solid #21262d}}
table.dataset td.tc{{color:#6e7681;font-size:10px}}
table.dataset td.tname{{text-align:left;font-weight:600;color:#e6edf3;white-space:normal;min-width:130px}}
table.dataset td.tnum{{font-variant-numeric:tabular-nums}}
table.dataset td.bold-col{{font-weight:700;color:#a78bfa}}
.row-counter{{font-size:11px;color:#6e7681;margin-bottom:8px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:6px}}

/* ── Column type legend ── */
.col-legend{{display:flex;gap:10px;flex-wrap:wrap;align-items:center}}
.col-legend-dot{{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:4px;flex-shrink:0}}
.col-legend-item{{display:flex;align-items:center;font-size:11px;color:#8b949e}}

/* column header colour classes */
.th-key{{background:#1a1500;color:#fbbf24}}
.th-cat{{background:#0d1f1f;color:#2dd4bf}}
.th-num{{background:#160d2e;color:#a78bfa}}
.th-ord{{background:#0d1526;color:#60a5fa}}
.th-bool{{background:#1a0d0a;color:#fb923c}}

/* column dictionary */
.col-dict{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:0;margin-top:18px;border:1px solid #21262d;border-radius:8px;overflow:hidden}}
.col-dict-row{{display:flex;align-items:flex-start;gap:10px;padding:9px 14px;border-bottom:1px solid #21262d;background:#161b22}}
.col-dict-row:last-child{{border-bottom:none}}
.col-dict-row:nth-child(even){{background:#0d1117}}
.col-pill{{font-size:10px;font-weight:700;padding:2px 8px;border-radius:4px;white-space:nowrap;flex-shrink:0;margin-top:2px}}
.col-pill-key{{background:#2d2000;color:#fbbf24;border:1px solid #3d2f00}}
.col-pill-cat{{background:#002424;color:#2dd4bf;border:1px solid #004040}}
.col-pill-num{{background:#1a0d3a;color:#a78bfa;border:1px solid #2d1760}}
.col-pill-ord{{background:#001528;color:#60a5fa;border:1px solid #002850}}
.col-pill-bool{{background:#2a0f07;color:#fb923c;border:1px solid #3d1a0a}}
.col-dict-name{{font-size:12px;font-weight:700;color:#e6edf3;white-space:nowrap}}
.col-dict-desc{{font-size:11px;color:#8b949e;margin-top:1px;line-height:1.4}}

/* ── Generation bars ── */
.gen-bar{{display:flex;align-items:center;gap:10px;margin-bottom:8px}}
.gen-label{{width:48px;font-size:12px;font-weight:700;color:#c9d1d9;flex-shrink:0}}
.gen-track{{flex:1;background:#0d1117;border-radius:6px;overflow:hidden;border:1px solid #21262d}}
.gen-fill{{background:linear-gradient(90deg,#4c1d95,#a78bfa);height:24px;border-radius:6px;display:flex;align-items:center;justify-content:flex-end;padding-right:8px;font-size:11px;font-weight:700;color:#e9d5ff;min-width:28px}}

/* ── Cleaning section ── */
.audit-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px;margin-bottom:20px}}
.audit-kpi{{background:#161b22;border:1px solid #21262d;border-radius:8px;padding:14px 12px;text-align:center}}
.audit-kpi-val{{font-size:22px;font-weight:800}}
.audit-kpi-lbl{{font-size:10px;color:#8b949e;margin-top:3px;text-transform:uppercase;letter-spacing:.5px;font-weight:600}}
.audit-val-green{{color:#34d399}}.audit-val-yellow{{color:#fbbf24}}.audit-val-red{{color:#f87171}}

/* issue cards */
.issue-card{{border:1px solid #21262d;border-radius:10px;overflow:hidden;margin-bottom:16px}}
.issue-header{{display:flex;align-items:center;gap:10px;padding:12px 16px;border-bottom:1px solid #21262d}}
.issue-badge{{font-size:10px;font-weight:800;padding:3px 9px;border-radius:4px;text-transform:uppercase;letter-spacing:.5px;flex-shrink:0}}
.badge-fixed{{background:#052e16;color:#34d399;border:1px solid #0a4a26}}
.badge-info{{background:#001528;color:#60a5fa;border:1px solid #002850}}
.issue-title{{font-size:13px;font-weight:700;color:#e6edf3}}
.issue-col{{font-size:11px;color:#8b949e;margin-left:auto;white-space:nowrap}}
.issue-body{{padding:14px 16px;background:#0d1117}}
.issue-reason{{font-size:12px;color:#8b949e;margin-bottom:12px;line-height:1.5}}
.before-after{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}
.ba-box{{border-radius:6px;padding:10px 12px}}
.ba-before{{background:#1a0d0a;border:1px solid #3d1a0a}}
.ba-after{{background:#052e16;border:1px solid #0a4a26}}
.ba-label{{font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:.6px;margin-bottom:6px}}
.ba-label-before{{color:#f87171}}.ba-label-after{{color:#34d399}}
.ba-val{{font-size:12px;color:#c9d1d9;line-height:1.6}}
.ba-code{{font-family:monospace;font-size:11px;background:#21262d;color:#a78bfa;padding:6px 10px;border-radius:4px;margin-top:8px;display:block;line-height:1.6}}

/* diff table */
.diff-tbl{{width:100%;border-collapse:collapse;font-size:12px;margin-top:8px}}
.diff-tbl th{{background:#1c2128;color:#8b949e;padding:5px 10px;text-align:left;font-size:10px;text-transform:uppercase;letter-spacing:.4px;border-bottom:1px solid #30363d}}
.diff-tbl td{{padding:6px 10px;border-bottom:1px solid #21262d;color:#c9d1d9}}
.diff-tbl tr:last-child td{{border-bottom:none}}
.diff-old{{color:#f87171;text-decoration:line-through;font-weight:600}}
.diff-new{{color:#34d399;font-weight:600}}

/* passed checks */
.pass-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:0;border:1px solid #21262d;border-radius:8px;overflow:hidden}}
.pass-row{{display:flex;align-items:flex-start;gap:9px;padding:9px 14px;border-bottom:1px solid #21262d;background:#161b22}}
.pass-row:last-child{{border-bottom:none}}
.pass-row:nth-child(even){{background:#0d1117}}
.pass-tick{{color:#34d399;font-size:14px;flex-shrink:0;margin-top:1px}}
.pass-check{{font-size:12px;font-weight:600;color:#c9d1d9}}
.pass-result{{font-size:11px;color:#8b949e;margin-top:1px}}

/* ── Distribution section ── */
.dist-stat-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px;margin-bottom:4px}}
.dist-stat-card{{background:#161b22;border:1px solid #21262d;border-radius:10px;overflow:hidden}}
.dist-stat-header{{display:flex;align-items:center;justify-content:space-between;padding:10px 14px 8px;border-bottom:1px solid #21262d}}
.dist-stat-name{{font-size:13px;font-weight:800;color:#e6edf3}}
.dist-shape-pill{{font-size:10px;font-weight:700;padding:2px 8px;border-radius:4px;text-transform:uppercase;letter-spacing:.4px}}
.shape-normal{{background:#0a2a1a;color:#34d399;border:1px solid #0f4a2a}}
.shape-right{{background:#2a1a0a;color:#fb923c;border:1px solid #4a2a0a}}
.shape-left{{background:#0a1a2a;color:#60a5fa;border:1px solid #0a2a4a}}
.dist-stat-nums{{display:grid;grid-template-columns:repeat(4,1fr);gap:0;border-bottom:1px solid #21262d}}
.dist-num-cell{{text-align:center;padding:7px 4px;border-right:1px solid #21262d}}
.dist-num-cell:last-child{{border-right:none}}
.dist-num-val{{font-size:13px;font-weight:800;color:#a78bfa}}
.dist-num-lbl{{font-size:9px;color:#6e7681;text-transform:uppercase;letter-spacing:.4px;margin-top:1px}}
.dist-stat-extra{{display:flex;gap:0;border-bottom:1px solid #21262d}}
.dist-extra-item{{flex:1;text-align:center;padding:5px 4px;border-right:1px solid #21262d;font-size:11px}}
.dist-extra-item:last-child{{border-right:none}}
.dist-extra-lbl{{color:#6e7681;font-size:9px;text-transform:uppercase}}
.dist-extra-val{{color:#c9d1d9;font-weight:600;margin-top:1px}}
.dist-skew-pos{{color:#fb923c}}.dist-skew-neg{{color:#60a5fa}}.dist-skew-zero{{color:#34d399}}
.dist-outlier-val{{color:#f87171}}
.dist-stat-chart{{padding:0}}
.dist-stat-chart img{{width:100%;display:block;border-radius:0 0 10px 10px}}
.dist-tab-bar{{display:flex;gap:0;border-bottom:2px solid #21262d;margin-bottom:16px}}
.dist-tab{{padding:8px 18px;font-size:12px;font-weight:600;color:#8b949e;cursor:pointer;border-bottom:3px solid transparent;margin-bottom:-2px;background:transparent;border-top:none;border-left:none;border-right:none}}
.dist-tab.active{{color:#a78bfa;border-bottom-color:#a78bfa}}
.dist-panel{{display:none}}.dist-panel.active{{display:block}}

/* ── Correlation section ── */
.corr-pair-table{{width:100%;border-collapse:collapse;font-size:13px}}
.corr-pair-table th{{background:#0d1117;text-align:left;padding:8px 10px;font-size:10px;color:#8b949e;border-bottom:2px solid #21262d;text-transform:uppercase;letter-spacing:.4px;white-space:nowrap}}
.corr-pair-table td{{border-bottom:1px solid #21262d;vertical-align:middle}}
.corr-pair-table tr:hover td{{background:#1c2128}}
.corr-story-grid{{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:0}}
.corr-story-card{{background:#161b22;border:1px solid #21262d;border-radius:10px;overflow:hidden}}
.corr-story-header{{padding:10px 14px 8px;border-bottom:1px solid #21262d;display:flex;align-items:center;justify-content:space-between}}
.corr-story-title{{font-size:12px;font-weight:700;color:#e6edf3}}
.corr-r-badge{{font-size:12px;font-weight:800;padding:2px 8px;border-radius:4px}}
.corr-story-desc{{padding:10px 14px;font-size:11px;color:#8b949e;line-height:1.5;border-bottom:1px solid #21262d}}
.corr-story-chart img{{width:100%;display:block}}
.corr-legend-row{{display:flex;gap:16px;flex-wrap:wrap;font-size:11px;color:#8b949e;margin-top:8px;align-items:center}}
.corr-legend-dot{{width:9px;height:9px;border-radius:50%;display:inline-block;margin-right:4px}}

code{{background:#21262d;color:#f97316;padding:1px 5px;border-radius:4px;font-size:12px}}
strong{{color:#e6edf3}}
.section-label{{font-size:10px;color:#8b949e;text-transform:uppercase;font-weight:700;letter-spacing:.6px;margin-bottom:12px}}

/* ── Footer ── */
#footer{{background:#161b22;border-top:1px solid #21262d;text-align:center;padding:14px;font-size:11px;color:#6e7681;flex-shrink:0}}

/* ── Student / Project panel ── */
#s-btn{{
  width:36px;height:36px;border-radius:50%;border:2px solid rgba(255,255,255,0.35);
  background:linear-gradient(135deg,#4c1d95,#7c3aed);
  color:#fff;font-size:15px;font-weight:900;cursor:pointer;
  display:flex;align-items:center;justify-content:center;flex-shrink:0;
  transition:transform .15s,box-shadow .15s;letter-spacing:-0.5px;
  box-shadow:0 0 0 0 rgba(167,139,250,0);
}}
#s-btn:hover{{transform:scale(1.12);box-shadow:0 0 0 4px rgba(167,139,250,0.3)}}
#s-overlay{{
  display:none;position:fixed;inset:0;background:rgba(0,0,0,0.55);
  z-index:9998;backdrop-filter:blur(2px);
}}
#s-panel{{
  position:fixed;top:50%;left:50%;transform:translate(-50%,-50%) scale(0.92);
  width:min(520px,92vw);background:#161b22;border:1px solid #30363d;
  border-radius:14px;z-index:9999;overflow:hidden;
  opacity:0;transition:opacity .2s,transform .2s;pointer-events:none;
}}
#s-panel.open{{opacity:1;transform:translate(-50%,-50%) scale(1);pointer-events:auto}}
#s-overlay.open{{display:block}}
.sp-header{{
  background:linear-gradient(135deg,#1e1b4b 0%,#4c1d95 55%,#831843 100%);
  padding:18px 20px 14px;display:flex;align-items:flex-start;justify-content:space-between;
}}
.sp-title{{font-size:16px;font-weight:800;color:#fff;letter-spacing:-0.3px}}
.sp-sub{{font-size:11px;color:rgba(255,255,255,0.65);margin-top:3px}}
.sp-close{{background:rgba(255,255,255,0.12);border:none;color:#fff;width:28px;height:28px;border-radius:50%;font-size:16px;cursor:pointer;display:flex;align-items:center;justify-content:center;flex-shrink:0;margin-top:1px}}
.sp-close:hover{{background:rgba(255,255,255,0.22)}}
.sp-body{{padding:18px 20px 20px}}
.sp-section-title{{font-size:10px;text-transform:uppercase;letter-spacing:.7px;color:#6e7681;font-weight:700;margin-bottom:10px;padding-bottom:5px;border-bottom:1px solid #21262d}}
.sp-grid{{display:grid;grid-template-columns:120px 1fr;gap:0;margin-bottom:16px;border:1px solid #21262d;border-radius:7px;overflow:hidden}}
.sp-row{{display:contents}}
.sp-key{{background:#0d1117;padding:7px 12px;font-size:11px;font-weight:700;color:#8b949e;text-transform:uppercase;letter-spacing:.4px;border-bottom:1px solid #21262d}}
.sp-val{{background:#161b22;padding:7px 12px;font-size:12px;color:#e6edf3;font-weight:600;border-bottom:1px solid #21262d}}
.sp-row:last-child .sp-key,
.sp-row:last-child .sp-val{{border-bottom:none}}
.sp-proj-title{{font-size:14px;font-weight:800;color:#a78bfa;margin-bottom:6px;line-height:1.3}}
.sp-proj-desc{{font-size:12px;color:#8b949e;line-height:1.6;margin-bottom:12px}}
.sp-link{{display:inline-flex;align-items:center;gap:5px;font-size:11px;color:#60a5fa;text-decoration:none;border:1px solid #1d4ed8;background:#0c1a3a;padding:4px 10px;border-radius:5px}}
.sp-link:hover{{background:#1e3a8a;color:#93c5fd}}
.sp-divider{{height:1px;background:#21262d;margin:14px 0}}

/* ── Section 5-8 shared ── */
.section-tbl{{width:100%;border-collapse:collapse;font-size:12.5px}}
.section-tbl th{{background:#0d1117;padding:8px 10px;font-size:10px;color:#8b949e;border-bottom:2px solid #21262d;text-transform:uppercase;letter-spacing:.4px;text-align:left}}
.section-tbl td{{border-bottom:1px solid #21262d;vertical-align:middle}}
.section-tbl tr:hover td{{background:#1c2128}}
.derived-pill{{display:inline-block;font-size:10px;font-weight:700;padding:2px 7px;border-radius:4px;background:#1a0d3a;color:#a78bfa;border:1px solid #2d1760}}

/* stat test cards */
.stat-test-card{{background:#161b22;border:1px solid #21262d;border-radius:10px;overflow:hidden;margin-bottom:16px}}
.stat-test-name{{background:#0d1117;padding:10px 16px;font-size:13px;font-weight:700;color:#e6edf3;border-bottom:1px solid #21262d}}
.stat-test-grid{{display:grid;grid-template-columns:1fr 1fr;gap:0}}
.stat-test-row{{display:contents}}
.stk{{padding:7px 14px;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:#8b949e;background:#0d1117;border-bottom:1px solid #21262d;border-right:1px solid #21262d}}
.stv{{padding:7px 14px;font-size:12px;color:#c9d1d9;border-bottom:1px solid #21262d}}
.stat-test-row:last-child .stk,.stat-test-row:last-child .stv{{border-bottom:none}}

/* CI display */
.ci-box{{background:#0f1923;border:1px solid #21262d;border-radius:8px;padding:14px 18px;margin-bottom:12px}}
.ci-label{{font-size:10px;text-transform:uppercase;letter-spacing:.6px;color:#8b949e;font-weight:700;margin-bottom:8px}}
.ci-bar-track{{background:#1c2128;border-radius:4px;height:10px;position:relative;margin:4px 0 2px}}
.ci-bar-fill{{height:10px;border-radius:4px;position:absolute}}
.ci-numbers{{display:flex;justify-content:space-between;font-size:11px;color:#8b949e;margin-top:3px}}
.ci-mean{{font-size:14px;font-weight:800;color:#a78bfa}}

/* insight cards */
.insight-card{{border-radius:10px;padding:16px 18px;margin-bottom:14px;border-left:4px solid}}
.insight-card-1{{background:#0a1a0a;border-left-color:#34d399}}
.insight-card-2{{background:#1a0d3a;border-left-color:#a78bfa}}
.insight-card-3{{background:#1a1a0a;border-left-color:#fbbf24}}
.insight-card-4{{background:#0a1a2a;border-left-color:#60a5fa}}
.insight-card-5{{background:#2a0a1a;border-left-color:#f87171}}
.insight-num{{font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:.6px;margin-bottom:5px}}
.insight-headline{{font-size:15px;font-weight:800;color:#e6edf3;margin-bottom:5px;line-height:1.3}}
.insight-number{{font-size:22px;font-weight:900;margin-bottom:4px}}
.insight-so-what{{font-size:12px;color:#8b949e;line-height:1.5}}
.answer-box{{background:linear-gradient(135deg,#0a2a1a,#0a1a2a);border:1px solid #21262d;border-radius:10px;padding:20px 22px;margin-bottom:16px}}
.answer-box-title{{font-size:11px;text-transform:uppercase;letter-spacing:.6px;color:#8b949e;font-weight:700;margin-bottom:8px}}
.answer-box-text{{font-size:14px;color:#e6edf3;line-height:1.7}}
</style>
</head>
<body>

<!-- ══ TOP BAR ══════════════════════════════════════════════════════════════ -->
<div id="topbar">
  <div id="topbar-left">
    <h1>🎮 Pokémon Dataset — Data Analysis Report</h1>
    <p>800 Pokémon · 6 Generations · Python: pandas + matplotlib</p>
  </div>
  <div class="badge-row">
    <span class="hbadge">800 Pokémon</span>
    <span class="hbadge">18 Types</span>
    <span class="hbadge">6 Generations</span>
    <span class="hbadge">65 Legendaries</span>
  </div>
  <button id="s-btn" onclick="togglePanel()" title="Student & Project Info">S</button>
</div>

<!-- ══ STUDENT / PROJECT PANEL ════════════════════════════════════════════════ -->
<div id="s-overlay" onclick="togglePanel()"></div>
<div id="s-panel">
  <div class="sp-header">
    <div>
      <div class="sp-title">🎓 Student &amp; Project Info</div>
      <div class="sp-sub">Pokémon Stats Analysis — Academic Submission</div>
    </div>
    <button class="sp-close" onclick="togglePanel()">✕</button>
  </div>
  <div class="sp-body">

    <!-- Student details -->
    <div class="sp-section-title">Student Details</div>
    <div class="sp-grid">
      <div class="sp-row"><div class="sp-key">Name</div><div class="sp-val">Sudarshan Hegde</div></div>
      <div class="sp-row"><div class="sp-key">Reg. No</div><div class="sp-val">26250203</div></div>
      <div class="sp-row"><div class="sp-key">Branch</div><div class="sp-val">MCA</div></div>
      <div class="sp-row"><div class="sp-key">Year</div><div class="sp-val">1st Year</div></div>
      <div class="sp-row"><div class="sp-key">College</div><div class="sp-val">St. Aloysius College</div></div>
      <div class="sp-row"><div class="sp-key">Date</div><div class="sp-val">19 / 12 / 2026</div></div>
    </div>

    <div class="sp-divider"></div>

    <!-- Project details -->
    <div class="sp-section-title">Project Details</div>
    <div class="sp-proj-title">Pokémon Stats: Are Legendaries Really That Strong?</div>
    <div class="sp-proj-desc">
      This project performs an end-to-end exploratory data analysis on the complete Pokémon dataset
      spanning 800 Pokémon across 6 game generations (1996–2013). The analysis investigates whether
      Legendary Pokémon are statistically dominant across all battle stats, how different elemental
      types are distributed, what correlations exist between stats like Attack, Defense and Speed,
      and whether game designers have maintained consistent stat balance across generations.
      The pipeline is built entirely in Python using <strong style="color:#e6edf3">pandas</strong>,
      <strong style="color:#e6edf3">matplotlib</strong>, and
      <strong style="color:#e6edf3">scipy</strong> — from raw CSV ingestion through cleaning,
      descriptive statistics, distribution analysis, and correlation — with results rendered
      in a fully self-contained dark-mode HTML report.
    </div>
    <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
      <div style="font-size:11px;color:#8b949e">Data Source: <strong style="color:#c9d1d9">Kaggle</strong> · CC0 Public Domain</div>
      <a class="sp-link" href="https://www.kaggle.com/datasets/abcsds/pokemon" target="_blank">
        🔗 Open Dataset on Kaggle
      </a>
    </div>

  </div>
</div>
<div id="progress-bar"><div id="progress-fill"></div></div>

<!-- ══ SHELL ═════════════════════════════════════════════════════════════════ -->
<div id="shell">

  <!-- ══ LEFT NAV (30%) ═══════════════════════════════════════════════════════ -->
  <nav id="nav">
    <div id="nav-inner">

      <!-- Mini dataset card -->
      <div class="nav-dataset">
        <div class="nav-dataset-title">Dataset Overview</div>
        <div class="nav-ds-grid">
          <div class="nav-ds-item"><div class="nav-ds-val">800</div><div class="nav-ds-lbl">Pokémon</div></div>
          <div class="nav-ds-item"><div class="nav-ds-val">13</div><div class="nav-ds-lbl">Columns</div></div>
          <div class="nav-ds-item"><div class="nav-ds-val">18</div><div class="nav-ds-lbl">Types</div></div>
          <div class="nav-ds-item"><div class="nav-ds-val">65</div><div class="nav-ds-lbl">Legendaries</div></div>
          <div class="nav-ds-item"><div class="nav-ds-val">6</div><div class="nav-ds-lbl">Generations</div></div>
          <div class="nav-ds-item"><div class="nav-ds-val">435</div><div class="nav-ds-lbl">Avg Total</div></div>
        </div>
      </div>

      <!-- Chapter 1 -->
      <div class="nav-group">
        <div class="nav-group-label">The Data</div>
        <button class="nav-link active" onclick="goTo('s-dataset')">
          <span class="nav-icon">🗂️</span> About Data <span class="nav-step">1</span>
        </button>
        <button class="nav-link" onclick="goTo('s-glance')">
          <span class="nav-icon">📊</span> At a Glance <span class="nav-step">2</span>
        </button>
        <button class="nav-link" onclick="goTo('s-cleaning')">
          <span class="nav-icon">🧹</span> Cleaning Report <span class="nav-step">3</span>
        </button>
      </div>

      <!-- Chapter 2 -->
      <div class="nav-group">
        <div class="nav-group-label">Analysis</div>
        <button class="nav-link" onclick="goTo('s-stats')">
          <span class="nav-icon">📈</span> Descriptive Stats <span class="nav-step">4</span>
        </button>
        <button class="nav-link" onclick="goTo('s-distribution')">
          <span class="nav-icon">📊</span> Distribution <span class="nav-step">5</span>
        </button>
        <button class="nav-link" onclick="goTo('s-correlation')">
          <span class="nav-icon">🔗</span> Correlation <span class="nav-step">6</span>
        </button>
        <button class="nav-link" onclick="goTo('s-manipulation')">
          <span class="nav-icon">⚙️</span> Manipulation <span class="nav-step">7</span>
        </button>
        <button class="nav-link" onclick="goTo('s-statistics')">
          <span class="nav-icon">🧮</span> Statistics &amp; Tests <span class="nav-step">8</span>
        </button>
        <button class="nav-link" onclick="goTo('s-visualisation')">
          <span class="nav-icon">🖼️</span> Visualisation <span class="nav-step">9</span>
        </button>
        <button class="nav-link" onclick="goTo('s-insights')">
          <span class="nav-icon">💡</span> Insights <span class="nav-step">10</span>
        </button>
      </div>

      <!-- Chapter 3 -->
      <div class="nav-group">
        <div class="nav-group-label">Deep Dives</div>
        <button class="nav-link" onclick="goTo('s-legendary')">
          <span class="nav-icon">⭐</span> Legendary Power <span class="nav-step">11</span>
        </button>
        <button class="nav-link" onclick="goTo('s-types')">
          <span class="nav-icon">🎨</span> Type Analysis <span class="nav-step">12</span>
        </button>
        <button class="nav-link" onclick="goTo('s-generations')">
          <span class="nav-icon">🕹️</span> Generations <span class="nav-step">13</span>
        </button>
        <button class="nav-link" onclick="goTo('s-rankings')">
          <span class="nav-icon">🏆</span> Top Rankings <span class="nav-step">14</span>
        </button>
      </div>

    </div>
  </nav>

  <!-- ══ CENTER CONTENT (70%) ══════════════════════════════════════════════════ -->
  <div id="content">

    <!-- ── 1. About Data ──────────────────────────────────────────────────── -->
    <div class="section" id="s-dataset">
      <div class="chapter-tag">Section 1 · About the Data</div>

      <!-- title + description -->
      <div class="section-hero">
        <div class="section-hero-icon">🗂️</div>
        <div>
          <div class="section-hero-title">The Pokémon Dataset</div>
          <div class="section-hero-sub">
            A complete catalogue of <strong style="color:#e6edf3">800 Pokémon</strong> spanning
            <strong style="color:#e6edf3">6 game generations</strong> (1996 – 2013).
            Each row is <em>one Pokémon form</em> — base forms and Mega Evolutions are listed separately.
            The dataset records each Pokémon's elemental types, six battle stats, and whether it carries
            Legendary status. Source: <strong style="color:#e6edf3">Kaggle — The Complete Pokémon Dataset</strong>
            (CC0 Public Domain).
          </div>
        </div>
      </div>

      <!-- data table -->
      <div class="card">
        <div class="row-counter">
          <span>📄 <strong style="color:#c9d1d9">800 rows</strong> × <strong style="color:#c9d1d9">13 columns</strong> &nbsp;·&nbsp; 7 rows visible · scroll for more</span>
          <div class="col-legend">
            <span class="col-legend-item"><span class="col-legend-dot" style="background:#fbbf24"></span>Unique Key</span>
            <span class="col-legend-item"><span class="col-legend-dot" style="background:#2dd4bf"></span>Categorical</span>
            <span class="col-legend-item"><span class="col-legend-dot" style="background:#a78bfa"></span>Numerical</span>
            <span class="col-legend-item"><span class="col-legend-dot" style="background:#60a5fa"></span>Ordinal</span>
            <span class="col-legend-item"><span class="col-legend-dot" style="background:#fb923c"></span>Boolean</span>
          </div>
        </div>
        <div class="table-wrapper">
          <table class="dataset">
            <thead><tr>
              <th class="th-key">#</th>
              <th class="th-key" style="text-align:left">Name</th>
              <th class="th-cat">Type 1</th>
              <th class="th-cat">Type 2</th>
              <th class="th-num">Total</th>
              <th class="th-num">HP</th>
              <th class="th-num">Attack</th>
              <th class="th-num">Defense</th>
              <th class="th-num">Sp.Atk</th>
              <th class="th-num">Sp.Def</th>
              <th class="th-num">Speed</th>
              <th class="th-ord">Gen</th>
              <th class="th-bool">Legendary</th>
            </tr></thead>
            <tbody>{data_rows_html}</tbody>
          </table>
        </div>
      </div>

      <!-- column dictionary -->
      <div class="card">
        <h3>📖 Column Dictionary</h3>
        <div class="col-dict">
          <div class="col-dict-row">
            <span class="col-pill col-pill-key">#</span>
            <div><div class="col-dict-name">#  —  Pokédex Number</div><div class="col-dict-desc">Official national ID of the species. Mega forms share the same number as their base form — <em>not unique</em>.</div></div>
          </div>
          <div class="col-dict-row">
            <span class="col-pill col-pill-key">KEY</span>
            <div><div class="col-dict-name">Name  —  Pokémon Name</div><div class="col-dict-desc">Full name of the form. The only truly unique identifier — 800 distinct values across all 800 rows.</div></div>
          </div>
          <div class="col-dict-row">
            <span class="col-pill col-pill-cat">CAT</span>
            <div><div class="col-dict-name">Type 1  —  Primary Type</div><div class="col-dict-desc">The core elemental type (Fire, Water, Grass…). Always present. Defines the Pokémon's main strengths and weaknesses.</div></div>
          </div>
          <div class="col-dict-row">
            <span class="col-pill col-pill-cat">CAT</span>
            <div><div class="col-dict-name">Type 2  —  Secondary Type</div><div class="col-dict-desc">An optional second type. Missing for 386 single-type Pokémon (48.3%) — filled as "None" after cleaning.</div></div>
          </div>
          <div class="col-dict-row">
            <span class="col-pill col-pill-num">NUM</span>
            <div><div class="col-dict-name">Total  —  Base Stat Total</div><div class="col-dict-desc">Sum of all six battle stats below. The single best number for ranking overall power. Range: 180 – 780.</div></div>
          </div>
          <div class="col-dict-row">
            <span class="col-pill col-pill-num">NUM</span>
            <div><div class="col-dict-name">HP  —  Hit Points</div><div class="col-dict-desc">How much damage a Pokémon absorbs before fainting. Higher HP = more durable in battle. Range: 1 – 255.</div></div>
          </div>
          <div class="col-dict-row">
            <span class="col-pill col-pill-num">NUM</span>
            <div><div class="col-dict-name">Attack  —  Physical Attack</div><div class="col-dict-desc">Governs the power of physical moves (e.g. Tackle, Earthquake). Range: 5 – 190.</div></div>
          </div>
          <div class="col-dict-row">
            <span class="col-pill col-pill-num">NUM</span>
            <div><div class="col-dict-name">Defense  —  Physical Defense</div><div class="col-dict-desc">Reduces damage taken from physical moves. High Defense = tanky against physical attackers. Range: 5 – 230.</div></div>
          </div>
          <div class="col-dict-row">
            <span class="col-pill col-pill-num">NUM</span>
            <div><div class="col-dict-name">Sp. Atk  —  Special Attack</div><div class="col-dict-desc">Power of elemental/special moves (Flamethrower, Psychic…). Range: 10 – 194.</div></div>
          </div>
          <div class="col-dict-row">
            <span class="col-pill col-pill-num">NUM</span>
            <div><div class="col-dict-name">Sp. Def  —  Special Defense</div><div class="col-dict-desc">Reduces damage from special moves. Works in tandem with Sp. Atk for the "special side" of battle. Range: 20 – 230.</div></div>
          </div>
          <div class="col-dict-row">
            <span class="col-pill col-pill-num">NUM</span>
            <div><div class="col-dict-name">Speed  —  Speed</div><div class="col-dict-desc">Determines who moves first each turn. The most independent stat — fast Pokémon are often frail. Range: 5 – 180.</div></div>
          </div>
          <div class="col-dict-row">
            <span class="col-pill col-pill-ord">ORD</span>
            <div><div class="col-dict-name">Generation  —  Game Generation</div><div class="col-dict-desc">Which generation of games introduced this Pokémon: Gen 1 (1996, Red/Blue) through Gen 6 (2013, X/Y).</div></div>
          </div>
          <div class="col-dict-row">
            <span class="col-pill col-pill-bool">BOOL</span>
            <div><div class="col-dict-name">Legendary  —  Legendary Status</div><div class="col-dict-desc">True if officially classified as Legendary or Mythical. Only 65 of 800 Pokémon (8.1%) carry this flag.</div></div>
          </div>
        </div>
      </div>

    </div>

    <!-- ── 2. At a Glance ──────────────────────────────────────────────────── -->
    <div class="section" id="s-glance">
      <div class="chapter-tag">Chapter 1 · The Data</div>
      <div class="section-hero">
        <div class="section-hero-icon">📊</div>
        <div>
          <div class="section-hero-title">Dataset at a Glance</div>
          <div class="section-hero-sub">Key numbers before we dive in.</div>
        </div>
      </div>
      <div class="kpi-grid">
        {kpi('Total Pokémon','800')}
        {kpi('Columns','13')}
        {kpi('Generations','6')}
        {kpi('Primary Types','18')}
        {kpi('Legendaries',f'{r["legendary_counts"]["True"]}',f'{legendary_pct}% of total')}
        {kpi('Avg Total Stat','435.1','base stat score')}
        {kpi('Max Total','780','Mega Mewtwo X/Y')}
        {kpi('Highest HP','255','Blissey')}
      </div>
      <div class="insight"><strong>Quick read:</strong> The dataset spans <strong>6 generations</strong> of Pokémon games. Only <strong>8.1%</strong> are Legendary — but as we'll see, they dominate every stat category by a large margin.</div>
    </div>

    <!-- ── 3. Data Cleaning ────────────────────────────────────────────────── -->
    <div class="section" id="s-cleaning">
      <div class="chapter-tag">Section 2 · Data Cleaning</div>
      <div class="section-hero">
        <div class="section-hero-icon">🧹</div>
        <div>
          <div class="section-hero-title">Data Cleaning Report</div>
          <div class="section-hero-sub">13 quality checks ran on the raw file. 3 issues found and fixed. 0 rows dropped. Dataset is clean and ready for analysis.</div>
        </div>
      </div>

      <!-- audit summary KPIs -->
      <div class="audit-grid">
        <div class="audit-kpi"><div class="audit-kpi-val audit-val-green">13</div><div class="audit-kpi-lbl">Checks Run</div></div>
        <div class="audit-kpi"><div class="audit-kpi-val audit-val-yellow">3</div><div class="audit-kpi-lbl">Issues Found</div></div>
        <div class="audit-kpi"><div class="audit-kpi-val audit-val-green">3</div><div class="audit-kpi-lbl">Issues Fixed</div></div>
        <div class="audit-kpi"><div class="audit-kpi-val audit-val-green">0</div><div class="audit-kpi-lbl">Rows Dropped</div></div>
        <div class="audit-kpi"><div class="audit-kpi-val audit-val-green">800</div><div class="audit-kpi-lbl">Rows After</div></div>
        <div class="audit-kpi"><div class="audit-kpi-val audit-val-green">13</div><div class="audit-kpi-lbl">Cols After</div></div>
      </div>

      <!-- ISSUE 1 — Missing Values -->
      <div class="issue-card">
        <div class="issue-header" style="background:#161b22">
          <span class="issue-badge badge-fixed">✔ Fixed</span>
          <span class="issue-title">Missing Values in <code>Type 2</code></span>
          <span class="issue-col">Column: Type 2 &nbsp;·&nbsp; Severity: Expected</span>
        </div>
        <div class="issue-body">
          <div class="issue-reason">Single-type Pokémon have no second type — this is by design, not a data error. Rather than dropping 386 rows, the missing values are filled with the string <code>"None"</code> so the column stays usable for filtering and grouping.</div>
          <div class="before-after">
            <div class="ba-box ba-before">
              <div class="ba-label ba-label-before">⚠ Before</div>
              <div class="ba-val"><strong style="color:#f87171">386 NaN values</strong> (48.3% of rows)<br>pandas dtype: <code>object</code> with nulls</div>
              <code class="ba-code">df['Type 2'].isnull().sum()  →  386</code>
            </div>
            <div class="ba-box ba-after">
              <div class="ba-label ba-label-after">✔ After</div>
              <div class="ba-val"><strong style="color:#34d399">0 nulls</strong> — filled with <code>"None"</code><br>All 800 rows now have a valid Type 2 value</div>
              <code class="ba-code">df['Type 2'] = df['Type 2'].fillna('None')</code>
            </div>
          </div>
        </div>
      </div>

      <!-- ISSUE 2 — Special Characters -->
      <div class="issue-card">
        <div class="issue-header" style="background:#161b22">
          <span class="issue-badge badge-fixed">✔ Fixed</span>
          <span class="issue-title">Special Characters &amp; Formatting in <code>Name</code></span>
          <span class="issue-col">Column: Name &nbsp;·&nbsp; Severity: Minor</span>
        </div>
        <div class="issue-body">
          <div class="issue-reason">3 names contained non-ASCII symbols (♀, ♂) or missing spaces (Zygarde50%). The ♀/♂ characters cause silent encoding failures in many downstream tools. Replaced with the standard competitive-notation equivalents (-F, -M).</div>
          <div class="before-after">
            <div class="ba-box ba-before">
              <div class="ba-label ba-label-before">⚠ Before — 3 problem names</div>
              <table class="diff-tbl">
                <thead><tr><th>#</th><th>Name (raw)</th><th>Issue</th></tr></thead>
                <tbody>
                  <tr><td>29</td><td class="diff-old">Nidoran♀</td><td style="color:#8b949e">♀ symbol</td></tr>
                  <tr><td>32</td><td class="diff-old">Nidoran♂</td><td style="color:#8b949e">♂ symbol</td></tr>
                  <tr><td>718</td><td class="diff-old">Zygarde50% Forme</td><td style="color:#8b949e">missing space</td></tr>
                </tbody>
              </table>
            </div>
            <div class="ba-box ba-after">
              <div class="ba-label ba-label-after">✔ After — standardised</div>
              <table class="diff-tbl">
                <thead><tr><th>#</th><th>Name (clean)</th><th>Change</th></tr></thead>
                <tbody>
                  <tr><td>29</td><td class="diff-new">Nidoran-F</td><td style="color:#8b949e">♀ → -F</td></tr>
                  <tr><td>32</td><td class="diff-new">Nidoran-M</td><td style="color:#8b949e">♂ → -M</td></tr>
                  <tr><td>718</td><td class="diff-new">Zygarde 50% Forme</td><td style="color:#8b949e">space added</td></tr>
                </tbody>
              </table>
              <code class="ba-code">df['Name'].str.replace('♀','-F').str.replace('♂','-M')<br>df['Name'].str.replace('Zygarde50%','Zygarde 50%')</code>
            </div>
          </div>
        </div>
      </div>

      <!-- ISSUE 3 — Column names -->
      <div class="issue-card">
        <div class="issue-header" style="background:#161b22">
          <span class="issue-badge badge-fixed">✔ Fixed</span>
          <span class="issue-title">Column Name Formatting — Spaces &amp; Dots</span>
          <span class="issue-col">Column: All &nbsp;·&nbsp; Severity: Minor</span>
        </div>
        <div class="issue-body">
          <div class="issue-reason">Column names like <code>Sp. Atk</code> and <code>Type 1</code> contain spaces and dots. These break Python's <code>df.column_name</code> dot-notation and require bracket syntax everywhere. Renamed to Python-safe identifiers.</div>
          <div class="before-after">
            <div class="ba-box ba-before">
              <div class="ba-label ba-label-before">⚠ Before</div>
              <div class="ba-val" style="font-family:monospace;font-size:11px;line-height:2">
                <span class="diff-old">Type 1</span> &nbsp; <span class="diff-old">Type 2</span> &nbsp; <span class="diff-old">Sp. Atk</span> &nbsp; <span class="diff-old">Sp. Def</span>
              </div>
            </div>
            <div class="ba-box ba-after">
              <div class="ba-label ba-label-after">✔ After</div>
              <div class="ba-val" style="font-family:monospace;font-size:11px;line-height:2">
                <span class="diff-new">Type_1</span> &nbsp; <span class="diff-new">Type_2</span> &nbsp; <span class="diff-new">Sp_Atk</span> &nbsp; <span class="diff-new">Sp_Def</span>
              </div>
              <code class="ba-code">df.columns = [c.replace(' ','_').replace('.','') for c in df.columns]</code>
            </div>
          </div>
        </div>
      </div>

      <!-- PASSED CHECKS -->
      <div class="card" style="margin-top:4px">
        <h3 style="margin-bottom:14px">✅ Checks That Passed — No Action Needed</h3>
        <div class="pass-grid">
          <div class="pass-row"><span class="pass-tick">✓</span><div><div class="pass-check">Duplicate rows</div><div class="pass-result">0 fully duplicated rows found</div></div></div>
          <div class="pass-row"><span class="pass-tick">✓</span><div><div class="pass-check">Duplicate Names (Primary Key)</div><div class="pass-result">800 unique names — primary key is clean</div></div></div>
          <div class="pass-row"><span class="pass-tick">✓</span><div><div class="pass-check">Whitespace in string columns</div><div class="pass-result">0 leading/trailing spaces in Name, Type 1, Type 2</div></div></div>
          <div class="pass-row"><span class="pass-tick">✓</span><div><div class="pass-check">Valid Type values</div><div class="pass-result">All 18 types are valid — no typos or unknowns</div></div></div>
          <div class="pass-row"><span class="pass-tick">✓</span><div><div class="pass-check">Stat ranges (negatives / zeros)</div><div class="pass-result">No negatives or zeros in any of the 7 stat columns</div></div></div>
          <div class="pass-row"><span class="pass-tick">✓</span><div><div class="pass-check">Total column integrity</div><div class="pass-result">Total = HP + Atk + Def + SpA + SpD + Speed for all 800 rows</div></div></div>
          <div class="pass-row"><span class="pass-tick">✓</span><div><div class="pass-check">Generation values</div><div class="pass-result">Only values 1–6 — no invalid entries</div></div></div>
          <div class="pass-row"><span class="pass-tick">✓</span><div><div class="pass-check">Legendary column dtype</div><div class="pass-result">Already native boolean — no "True"/"False" string conversion needed</div></div></div>
          <div class="pass-row"><span class="pass-tick">✓</span><div><div class="pass-check">Pokédex # range</div><div class="pass-result">Values 1–721 only — no negatives or zeros</div></div></div>
          <div class="pass-row"><span class="pass-tick">✓</span><div><div class="pass-check">Type case consistency</div><div class="pass-result">All 18 types use Title Case in both Type 1 and Type 2 — consistent</div></div></div>
        </div>
      </div>

      <div class="insight" style="margin-top:16px"><strong>Verdict:</strong> This is a high-quality, well-structured dataset. The 3 issues found are all <strong>minor</strong> — no rows were dropped, no values were imputed, and no statistics were affected. The raw dataset and cleaned version are identical in shape (800 × 13).</div>
    </div>

    <!-- ── 4. Descriptive Stats ────────────────────────────────────────────── -->
    <div class="section" id="s-stats">
      <div class="chapter-tag">Chapter 2 · Statistics</div>
      <div class="section-hero">
        <div class="section-hero-icon">📈</div>
        <div>
          <div class="section-hero-title">Descriptive Statistics</div>
          <div class="section-hero-sub">Mean, spread and range for all 7 battle stats across 800 Pokémon.</div>
        </div>
      </div>
      <div class="card">
        <table class="desc">
          <thead><tr><th>Stat</th><th>Mean</th><th>Std Dev</th><th>Min</th><th>25%</th><th>Median</th><th>75%</th><th>Max</th></tr></thead>
          <tbody>{stats_rows}</tbody>
        </table>
      </div>
      <div class="insight"><strong>Key takeaway:</strong> <strong>Attack</strong> has the highest average (79) but also the widest spread (std 32). <strong>Speed</strong> is the most variable stat in terms of range — from 5 (nearly immobile) to 180 (Deoxys Speed Forme). The <strong>Total</strong> score spans from 180 to 780, a 4× gap between the weakest and strongest Pokémon.</div>
    </div>

    <!-- ── 5. Distribution ────────────────────────────────────────────────── -->
    <div class="section" id="s-distribution">
      <div class="chapter-tag">Section 3 · Data Distribution</div>
      <div class="section-hero">
        <div class="section-hero-icon">📊</div>
        <div>
          <div class="section-hero-title">Data Distribution</div>
          <div class="section-hero-sub">Shape, spread and outliers for every column — histograms with KDE curves, stacked box plots, and categorical frequency charts.</div>
        </div>
      </div>

      <!-- tab bar -->
      <div class="dist-tab-bar">
        <button class="dist-tab active" onclick="showDistTab('numeric')">📈 Numeric Stats (7)</button>
        <button class="dist-tab" onclick="showDistTab('overview')">🔭 Overview Charts</button>
        <button class="dist-tab" onclick="showDistTab('categorical')">🏷️ Categorical (3)</button>
      </div>

      <!-- ── TAB 1: Numeric individual cards ── -->
      <div class="dist-panel active" id="dist-numeric">
        <div class="dist-stat-grid">
{dist_cards}
        </div>
      </div>

      <!-- ── TAB 2: Overview — histogram grid + combined box plot ── -->
      <div class="dist-panel" id="dist-overview">
        <div class="card">
          <h3>Histogram Grid — All 7 Stats</h3>
          <img class="chart" src="data:image/png;base64,{charts['dist_hist_grid']}" alt="Histogram grid">
          <div style="font-size:11px;color:#8b949e;margin-top:8px">Blue dashed = Mean &nbsp;·&nbsp; Amber dotted = Median &nbsp;·&nbsp; Amber curve = KDE density</div>
        </div>
        <div class="card">
          <h3>Box Plot — All 7 Stats Side by Side</h3>
          <img class="chart" src="data:image/png;base64,{charts['dist_boxplot_all']}" alt="Box plot all stats">
          <div style="font-size:11px;color:#8b949e;margin-top:8px">Amber line = Median &nbsp;·&nbsp; Red dots = Outliers (IQR method) &nbsp;·&nbsp; Whiskers = 1.5× IQR</div>
        </div>
        <div class="insight"><strong>Pattern:</strong> Most stats peak in the 50–100 range then tail right — except <strong>Total</strong> which is roughly bell-shaped. The combined box plot shows <strong>HP</strong> has the most extreme outliers (Blissey: 255 HP) while <strong>Speed</strong> and <strong>Total</strong> have clean tails with almost no outliers.</div>
      </div>

      <!-- ── TAB 3: Categorical ── -->
      <div class="dist-panel" id="dist-categorical">
        <div class="card">
          <h3>Type 1 — Frequency Distribution (18 categories)</h3>
          <img class="chart" src="data:image/png;base64,{charts['dist_type1_bar']}" alt="Type 1 bar">
          <div class="insight" style="margin-top:12px"><strong>Water dominates (112)</strong> and Normal is second (98). Flying is the rarest primary type (4) — it appears almost exclusively as a secondary type. The distribution is uneven, suggesting game designers favour certain types as primary.</div>
        </div>
        <div class="two-col">
          <div class="card">
            <h3>Generation — Frequency Distribution (6 categories)</h3>
            <img class="chart" src="data:image/png;base64,{charts['dist_gen_bar']}" alt="Generation bar">
            <div class="insight" style="margin-top:12px"><strong>Gen 1 (166)</strong> introduced the most Pokémon. Gen 6 (82) introduced the fewest. Gen 3 (160) and Gen 5 (165) are close to Gen 1, while Gen 2 (106) and Gen 4 (121) were smaller updates.</div>
          </div>
          <div class="card">
            <h3>Legendary — Distribution (Boolean)</h3>
            <img class="chart" src="data:image/png;base64,{charts['dist_leg_pie']}" alt="Legendary pie">
            <div class="insight" style="margin-top:12px">Strongly <strong>imbalanced</strong>: 91.9% Non-Legendary vs 8.1% Legendary. Any model trained on this data must account for class imbalance.</div>
          </div>
        </div>
      </div>

    </div>

    <!-- ── 6. Correlation ─────────────────────────────────────────────────── -->
    <div class="section" id="s-correlation">
      <div class="chapter-tag">Section 4 · Data Correlation</div>
      <div class="section-hero">
        <div class="section-hero-icon">🔗</div>
        <div>
          <div class="section-hero-title">Data Correlation</div>
          <div class="section-hero-sub">How does one stat influence another? Pearson &amp; Spearman coefficients, ranked pairs, scatter plots with regression lines, and plain-English stories for each key relationship.</div>
        </div>
      </div>

      <!-- ── HOW TO READ ── -->
      <div style="background:#0f1923;border:1px solid #21262d;border-radius:8px;padding:12px 16px;margin-bottom:18px;display:flex;gap:24px;flex-wrap:wrap;font-size:12px;color:#8b949e">
        <span><strong style="color:#34d399">r = +1.0</strong> → perfect positive — as X rises, Y rises equally</span>
        <span><strong style="color:#fbbf24">r = 0.0</strong> → no relationship — X tells us nothing about Y</span>
        <span><strong style="color:#f87171">r = −1.0</strong> → perfect negative — as X rises, Y falls equally</span>
        <span><strong style="color:#a78bfa">|r| &gt; 0.6</strong> = Strong &nbsp;·&nbsp; <strong style="color:#fbbf24">0.3–0.6</strong> = Moderate &nbsp;·&nbsp; <strong style="color:#8b949e">&lt; 0.3</strong> = Weak</span>
      </div>

      <!-- ── HEATMAP ── -->
      <div class="card">
        <h3>Correlation Matrix — All 7 Stats (Pearson r)</h3>
        <img class="chart" src="data:image/png;base64,{charts['corr_heatmap']}" alt="Correlation heatmap">
        <div style="font-size:11px;color:#8b949e;margin-top:8px;text-align:center">
          🟢 Green = positive correlation &nbsp;·&nbsp; 🔴 Red = negative &nbsp;·&nbsp; Darker = stronger &nbsp;·&nbsp; Diagonal is always 1.00 (a stat vs itself)
        </div>
      </div>

      <!-- ── ALL PAIRS RANKED TABLE ── -->
      <div class="card">
        <h3>All 21 Pairs — Ranked by Strength</h3>
        <div style="overflow-x:auto;max-height:360px;overflow-y:auto;border:1px solid #21262d;border-radius:6px">
          <table class="corr-pair-table">
            <thead style="position:sticky;top:0;z-index:2">
              <tr>
                <th>#</th><th>Column A</th><th>Column B</th>
                <th>Pearson r ↕</th><th>Spearman r</th><th>Strength</th>
              </tr>
            </thead>
            <tbody>{corr_rows_html}</tbody>
          </table>
        </div>
        <div style="font-size:11px;color:#6e7681;margin-top:8px">
          Pearson r measures linear correlation. Spearman r measures rank-order (monotonic) correlation — more robust to outliers.
          Pairs involving <strong style="color:#a78bfa">Total</strong> are excluded from scatter analysis as Total is a derived sum.
        </div>
      </div>

      <!-- ── SCATTER OVERVIEW ── -->
      <div class="card">
        <h3>Top 6 Pairs — Scatter Plot Overview</h3>
        <img class="chart" src="data:image/png;base64,{charts['corr_scatter6']}" alt="Scatter top 6">
        <div class="corr-legend-row">
          <span><span class="corr-legend-dot" style="background:#3b82f6"></span>Non-Legendary</span>
          <span><span class="corr-legend-dot" style="background:#7c3aed"></span>Legendary</span>
          <span style="color:#fbbf24">── Regression line</span>
          <span>Purple cluster (Legendaries) always sits in the top-right — confirming their across-the-board strength.</span>
        </div>
      </div>

      <!-- ── STORY CARDS (4 key pairs) ── -->
      <h3 style="margin:4px 0 14px;color:#c9d1d9">Deep Dive — 4 Key Relationships</h3>
      <div class="corr-story-grid">

        <div class="corr-story-card">
          <div class="corr-story-header">
            <span class="corr-story-title">Sp. Atk vs Sp. Def</span>
            <span class="corr-r-badge" style="background:#0a2a1a;color:#34d399;border:1px solid #0f4a2a">r = +0.506 · Moderate ↑</span>
          </div>
          <div class="corr-story-desc">
            Pokémon designed around <strong style="color:#e6edf3">special combat</strong> (elemental moves) tend to be strong on both the offensive and defensive side. A Pokémon with high Sp. Atk is likely to also have above-average Sp. Def — but it's not guaranteed. Many Pokémon are "one-sided" (high Sp. Atk, low Sp. Def or vice versa), which keeps the r below 0.6.
          </div>
          <div class="corr-story-chart"><img src="data:image/png;base64,{charts['corr_spatkspdef']}" alt="Sp Atk vs Sp Def"></div>
        </div>

        <div class="corr-story-card">
          <div class="corr-story-header">
            <span class="corr-story-title">Attack vs Defense</span>
            <span class="corr-r-badge" style="background:#2a1a00;color:#fbbf24;border:1px solid #4a3000">r = +0.439 · Moderate ↑</span>
          </div>
          <div class="corr-story-desc">
            Physical attackers and physical tanks share some overlap — many balanced Pokémon have moderate scores in both. However, <strong style="color:#e6edf3">specialists</strong> break this relationship: glass-cannon attackers (high Attack, low Defense) and pure walls (high Defense, low Attack) pull the correlation down. The moderate r confirms that knowing a Pokémon's Attack gives you only partial information about its Defense.
          </div>
          <div class="corr-story-chart"><img src="data:image/png;base64,{charts['corr_atkdef']}" alt="Attack vs Defense"></div>
        </div>

        <div class="corr-story-card">
          <div class="corr-story-header">
            <span class="corr-story-title">Attack vs Speed</span>
            <span class="corr-r-badge" style="background:#2a1a00;color:#fbbf24;border:1px solid #4a3000">r = +0.381 · Moderate ↑</span>
          </div>
          <div class="corr-story-desc">
            Fast Pokémon tend to also hit hard — game designers often pair Speed with offensive stats to create "sweeper" archetypes. However, the relationship is weak enough that there are plenty of <strong style="color:#e6edf3">slow powerhouses</strong> (high Attack, low Speed) and <strong style="color:#e6edf3">fast but weak</strong> scouts (high Speed, low Attack). Speed is the most independently designed stat.
          </div>
          <div class="corr-story-chart"><img src="data:image/png;base64,{charts['corr_atkspd']}" alt="Attack vs Speed"></div>
        </div>

        <div class="corr-story-card">
          <div class="corr-story-header">
            <span class="corr-story-title">HP vs Defense</span>
            <span class="corr-r-badge" style="background:#2a1a00;color:#fbbf24;border:1px solid #4a3000">r = +0.247 · Weak ↑</span>
          </div>
          <div class="corr-story-desc">
            Surprisingly weak. You might expect <strong style="color:#e6edf3">bulky Pokémon</strong> to have both high HP and high Defense — but game designers deliberately separate them. Blissey has 255 HP but only 10 Defense. Shuckle has 230 Defense but only 20 HP. The two dimensions of physical bulk are designed to be distinct, forcing players to choose between HP-tanks and Defense-tanks.
          </div>
          <div class="corr-story-chart"><img src="data:image/png;base64,{charts['corr_hpdef']}" alt="HP vs Defense"></div>
        </div>

      </div>

      <div class="insight" style="margin-top:16px">
        <strong>Key takeaway:</strong> All correlations in this dataset are <strong>positive</strong> — no pair shows a meaningful trade-off. This is because stronger Pokémon (especially Legendaries) are simply better at everything. When you remove Legendaries, correlations weaken considerably. <strong>Speed</strong> has the lowest average correlation with other stats (r ≈ 0.38), making it the most independently designed dimension of Pokémon strength.
      </div>
    </div>

    <!-- ══ SECTION 7 — DATA MANIPULATION ═══════════════════════════════════════ -->
    <div class="section" id="s-manipulation">
      <div class="chapter-tag">Section 7 · Data Manipulation</div>
      <div class="section-hero">
        <div class="section-hero-icon">⚙️</div>
        <div>
          <div class="section-hero-title">Data Manipulation</div>
          <div class="section-hero-sub">Derived columns, groupby aggregations, pivot tables, and engineered features that make the data question-ready.</div>
        </div>
      </div>

      <!-- derived columns -->
      <div class="card">
        <h3>5 Derived Columns Added</h3>
        <table class="section-tbl">
          <thead><tr><th>Column</th><th>Formula</th><th>Meaning</th><th>Type</th></tr></thead>
          <tbody>{derived_rows}</tbody>
        </table>
      </div>

      <!-- stats by type table + heatmap -->
      <div class="card">
        <h3>Average Stats by Type — All 18 Types</h3>
        <img class="chart" src="data:image/png;base64,{charts['M1_type_heatmap']}" alt="Stats by type heatmap">
        <div style="font-size:11px;color:#8b949e;margin-top:8px">Green = high value · Red = low value · Each row is one primary type · Each column is one stat</div>
      </div>

      <div class="two-col">
        <div class="card">
          <h3>Avg Total per Type — Ranked</h3>
          <img class="chart" src="data:image/png;base64,{charts['M2_top_types']}" alt="Top types bar">
          <div class="insight" style="margin-top:10px"><strong>Dragon (550.5)</strong> leads by a wide margin, followed by Steel and Psychic. Bug (378.9) is the weakest average type by far.</div>
        </div>
        <div class="card">
          <h3>All Types — Grouped Stats Table</h3>
          <div style="overflow-y:auto;max-height:300px;border:1px solid #21262d;border-radius:6px">
            <table class="section-tbl">
              <thead style="position:sticky;top:0"><tr><th>#</th><th>Type</th><th>Count</th><th>Avg Total</th><th>Atk</th><th>Def</th><th>Spd</th></tr></thead>
              <tbody>{type_rows}</tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- bulk top 10 -->
      <div class="two-col">
        <div class="card">
          <h3>Top 10 — Bulk Score (HP + Def + Sp.Def)</h3>
          <img class="chart" src="data:image/png;base64,{charts['M3_bulk_top10']}" alt="Bulk top 10">
          <div class="insight" style="margin-top:10px"><strong>Shuckle</strong> leads with bulk 480 — but only 20 HP and no Speed or Attack to speak of. Pure defensive wall.</div>
        </div>
        <div class="card">
          <h3>Bulk Top 10 — Table</h3>
          <table class="section-tbl">
            <thead><tr><th>#</th><th>Name</th><th>Type</th><th>Bulk</th><th>HP</th><th>Def</th><th>SpDef</th></tr></thead>
            <tbody>{bulk_rows}</tbody>
          </table>
        </div>
      </div>

      <!-- total band + speed tier + pivot -->
      <div class="three-col">
        <div class="card">
          <h3>Total Band Distribution</h3>
          <img class="chart" src="data:image/png;base64,{charts['M5_total_band']}" alt="Total band">
          <table class="section-tbl" style="margin-top:10px">
            <thead><tr><th>Band</th><th>Count</th><th>%</th></tr></thead>
            <tbody>{total_band_rows}</tbody>
          </table>
        </div>
        <div class="card">
          <h3>Speed Tier (Quartile Bins)</h3>
          <img class="chart" src="data:image/png;base64,{charts['M4_speed_tier']}" alt="Speed tier">
        </div>
        <div class="card">
          <h3>Pivot — Generation × Legendary</h3>
          <img class="chart" src="data:image/png;base64,{charts['M6_pivot']}" alt="Pivot heatmap">
          <table class="section-tbl" style="margin-top:10px">
            <thead><tr><th>Gen</th><th>Normal</th><th>Legendary</th><th>Total</th><th>Leg%</th></tr></thead>
            <tbody>{pivot_rows}</tbody>
          </table>
        </div>
      </div>

      <div class="insight"><strong>Key manipulation insight:</strong> Gen 3 introduced the most Legendaries (18) — nearly 11% of that generation. Bug type has the most Pokémon (69) but the lowest average Total. Dragon has the highest average Total but only 32 Pokémon — an intentionally rare, powerful type.</div>
    </div>

    <!-- ══ SECTION 8 — STATISTICS & TESTS ══════════════════════════════════════ -->
    <div class="section" id="s-statistics">
      <div class="chapter-tag">Section 8 · Inferential Statistics</div>
      <div class="section-hero">
        <div class="section-hero-icon">🧮</div>
        <div>
          <div class="section-hero-title">Statistics &amp; Hypothesis Tests</div>
          <div class="section-hero-sub">Descriptive group stats, 95% confidence intervals, bootstrap CI, t-test, ANOVA, and chi-square — with p-values, effect sizes, and plain-English decisions.</div>
        </div>
      </div>

      <!-- group descriptive -->
      <div class="card">
        <h3>Descriptive Stats — Legendary vs Non-Legendary (Mean &amp; CV)</h3>
        <table class="section-tbl">
          <thead><tr><th>Stat</th><th style="color:#c084fc">Leg. Mean</th><th style="color:#c084fc">Leg. CV</th><th style="color:#60a5fa">Norm. Mean</th><th style="color:#60a5fa">Norm. CV</th><th style="color:#34d399">Gap</th></tr></thead>
          <tbody>{desc_rows}</tbody>
        </table>
        <div style="font-size:11px;color:#8b949e;margin-top:8px">CV = Coefficient of Variation (std/mean × 100%). Lower CV = more consistent group.</div>
      </div>

      <!-- grouped bar chart -->
      <div class="card">
        <h3>Mean Stats — Legendary vs Non-Legendary</h3>
        <img class="chart" src="data:image/png;base64,{charts['S1_group_means']}" alt="Group means bar">
      </div>

      <!-- CI section -->
      <div class="card">
        <h3>95% Confidence Intervals — Mean Total</h3>
        <div class="two-col">
          <div class="ci-box">
            <div class="ci-label">⭐ Legendary (n=65)</div>
            <div class="ci-mean">{sr['ci_legendary_total']['mean']}</div>
            <div class="ci-bar-track" style="margin:8px 0 4px">
              <div class="ci-bar-fill" style="background:#c084fc;left:30%;width:40%"></div>
            </div>
            <div class="ci-numbers"><span>{sr['ci_legendary_total']['ci_lower']:.1f}</span><span style="color:#a78bfa;font-weight:700">Mean = {sr['ci_legendary_total']['mean']}</span><span>{sr['ci_legendary_total']['ci_upper']:.1f}</span></div>
            <div style="font-size:11px;color:#8b949e;margin-top:6px">95% CI: [{sr['ci_legendary_total']['ci_lower']:.2f}, {sr['ci_legendary_total']['ci_upper']:.2f}]</div>
          </div>
          <div class="ci-box">
            <div class="ci-label">🔵 Non-Legendary (n=735)</div>
            <div class="ci-mean" style="color:#60a5fa">{sr['ci_normal_total']['mean']}</div>
            <div class="ci-bar-track" style="margin:8px 0 4px">
              <div class="ci-bar-fill" style="background:#3b82f6;left:30%;width:40%"></div>
            </div>
            <div class="ci-numbers"><span>{sr['ci_normal_total']['ci_lower']:.1f}</span><span style="color:#60a5fa;font-weight:700">Mean = {sr['ci_normal_total']['mean']}</span><span>{sr['ci_normal_total']['ci_upper']:.1f}</span></div>
            <div style="font-size:11px;color:#8b949e;margin-top:6px">95% CI: [{sr['ci_normal_total']['ci_lower']:.2f}, {sr['ci_normal_total']['ci_upper']:.2f}]</div>
          </div>
        </div>
        <div style="font-size:12px;color:#8b949e;margin-top:4px">The two CIs do <strong style="color:#f87171">not overlap at all</strong> — the difference in Total between Legendary and Normal is statistically certain, not chance.</div>
      </div>

      <!-- bootstrap -->
      <div class="two-col">
        <div class="card">
          <h3>Bootstrap 95% CI — Median Total</h3>
          <img class="chart" src="data:image/png;base64,{charts['S3_bootstrap']}" alt="Bootstrap">
          <div style="font-size:12px;color:#8b949e;margin-top:8px">
            Legendary median bootstrap CI: <strong style="color:#c084fc">[{sr['bootstrap_median_legendary']['p2_5']:.0f}, {sr['bootstrap_median_legendary']['p97_5']:.0f}]</strong><br>
            Normal median bootstrap CI: <strong style="color:#60a5fa">[{sr['bootstrap_median_normal']['p2_5']:.0f}, {sr['bootstrap_median_normal']['p97_5']:.0f}]</strong>
          </div>
        </div>
        <div class="card">
          <h3>Violin Plot — Total Distribution by Group</h3>
          <img class="chart" src="data:image/png;base64,{charts['S2_violin']}" alt="Violin">
        </div>
      </div>

      <!-- hypothesis tests -->
      <div class="card">
        <h3>Hypothesis Tests — 3 Questions Answered</h3>
        {ttest_card}
        {anova_card}
        {chi2_card}
        <div class="insight" style="margin-top:4px"><strong>Not significant finding:</strong> The chi-square test shows Legendary distribution across generations is <strong>NOT significant</strong> (p = {sr['chi2_legendary_gen']['p_value']:.3f}, Cramér's V = {sr['chi2_legendary_gen']['cramers_v']:.3f}). Game designers spread Legendaries fairly evenly — no generation was dramatically more Legendary than others.</div>
      </div>

      <!-- ANOVA box + Q-Q -->
      <div class="two-col">
        <div class="card">
          <h3>ANOVA — Speed per Type (Box Plot)</h3>
          <img class="chart" src="data:image/png;base64,{charts['S4_anova_box']}" alt="ANOVA box">
          <div style="font-size:11px;color:#8b949e;margin-top:6px">F = {sr['anova_speed']['f_stat']:.2f}, p &lt; 0.001 — Speed differs significantly across types. Flying type is fastest on average.</div>
        </div>
        <div class="card">
          <h3>Normality — Q-Q Plots</h3>
          <img class="chart" src="data:image/png;base64,{charts['S5_qq']}" alt="Q-Q plots">
          <div style="font-size:11px;color:#8b949e;margin-top:6px">Deviation from the diagonal = departure from normality. HP and Defense show right-skewed tails.</div>
        </div>
      </div>
    </div>

    <!-- ══ SECTION 9 — VISUALISATION ════════════════════════════════════════════ -->
    <div class="section" id="s-visualisation">
      <div class="chapter-tag">Section 9 · Visualisation</div>
      <div class="section-hero">
        <div class="section-hero-icon">🖼️</div>
        <div>
          <div class="section-hero-title">Story Charts</div>
          <div class="section-hero-sub">The best charts that answer the project question — each with a title that states the finding, not just the topic.</div>
        </div>
      </div>

      <div class="two-col">
        <div class="card">
          <h3>Legendary vs Normal — Radar Profile</h3>
          <img class="chart" src="data:image/png;base64,{charts['V1_radar']}" alt="Radar">
          <div class="insight" style="margin-top:8px">Legendaries fill <strong>every axis</strong> of the radar — they don't specialize, they excel at everything simultaneously.</div>
        </div>
        <div class="card">
          <h3>Total by Type — Dragon Stands Alone</h3>
          <img class="chart" src="data:image/png;base64,{charts['V2_box_type']}" alt="Box by type">
          <div class="insight" style="margin-top:8px">Dragon has the highest median Total AND least spread — a consistently powerful type. Bug has the lowest median.</div>
        </div>
      </div>

      <div class="card">
        <h3>Attack vs Defense — Type-Coloured Scatter</h3>
        <img class="chart" src="data:image/png;base64,{charts['V3_atk_def']}" alt="Attack vs Defense">
        <div style="font-size:11px;color:#8b949e;margin-top:8px">r = +0.439 — moderate positive. Ground and Rock types cluster top-right (physical). Psychic and Dragon push the correlation up via Legendaries.</div>
      </div>

      <div class="two-col">
        <div class="card">
          <h3>HP vs Speed — Legendaries Dominate Both</h3>
          <img class="chart" src="data:image/png;base64,{charts['V4_hp_spd']}" alt="HP vs Speed">
          <div class="insight" style="margin-top:8px">Legendaries (purple) cluster top-right — high HP and high Speed. Normal Pokémon with high Speed tend to have low HP (glass cannon pattern).</div>
        </div>
        <div class="card">
          <h3>Avg Total by Generation — Remarkably Flat</h3>
          <img class="chart" src="data:image/png;base64,{charts['V5_gen_line']}" alt="Gen line">
          <div class="insight" style="margin-top:8px">Despite 6 generations of new games, avg Total varies by less than 30 points. Game designers deliberately maintained balance.</div>
        </div>
      </div>

      <div class="card">
        <h3>Pokémon Count by Type — Water Dominates</h3>
        <img class="chart" src="data:image/png;base64,{charts['V6_type_count']}" alt="Type count">
        <div style="font-size:11px;color:#8b949e;margin-top:8px">Water (112) is the most common type. Flying (4) is rarest as a primary type — it's almost always a secondary type.</div>
      </div>
    </div>

    <!-- ══ SECTION 10 — INSIGHTS & CONCLUSION ═══════════════════════════════════ -->
    <div class="section" id="s-insights">
      <div class="chapter-tag">Section 10 · Insights &amp; Conclusion</div>
      <div class="section-hero">
        <div class="section-hero-icon">💡</div>
        <div>
          <div class="section-hero-title">Insights &amp; Conclusion</div>
          <div class="section-hero-sub">5 data-backed insights, the final answer to the project question, limitations, and next steps.</div>
        </div>
      </div>

      <!-- 5 insights -->
      <div class="insight-card insight-card-1">
        <div class="insight-num" style="color:#34d399">📌 Insight 1 — Most Important</div>
        <div class="insight-headline">Legendaries are +220 Total points stronger than regular Pokémon</div>
        <div class="insight-number" style="color:#34d399">+220.2</div>
        <div class="insight-so-what">Legendary mean Total = 637.4 vs Normal 417.2. t = 25.83, p &lt; 0.001, Cohen's d = 2.53 (Very Large effect). <strong style="color:#e6edf3">So what?</strong> Legendaries are not just "a bit better" — they are categorically, statistically different. Any competitive team analysis must treat them as a completely separate class.</div>
      </div>

      <div class="insight-card insight-card-2">
        <div class="insight-num" style="color:#a78bfa">📌 Insight 2</div>
        <div class="insight-headline">Dragon type averages 550.5 Total — highest of all 18 types</div>
        <div class="insight-number" style="color:#a78bfa">550.5</div>
        <div class="insight-so-what">Dragon has 32 Pokémon (4% of dataset) but averages as high as many Legendaries. Psychic (500.1) and Steel (487.5) follow. <strong style="color:#e6edf3">So what?</strong> Type alone is a strong signal of power — a Dragon-type Pokémon is a priori much stronger than a Bug-type (378.9 avg), regardless of level.</div>
      </div>

      <div class="insight-card insight-card-3">
        <div class="insight-num" style="color:#fbbf24">📌 Insight 3</div>
        <div class="insight-headline">Speed is the most independently designed stat (avg r = 0.38)</div>
        <div class="insight-number" style="color:#fbbf24">r̄ = 0.38</div>
        <div class="insight-so-what">Speed has the lowest average Pearson correlation with other stats. ANOVA confirms Speed differs significantly across types (F = 4.89, p &lt; 0.001). <strong style="color:#e6edf3">So what?</strong> You cannot predict a Pokémon's Speed from its Attack or Defense. Speed must be evaluated on its own — a fast but weak Pokémon and a slow but powerful one are completely valid archetypes.</div>
      </div>

      <div class="insight-card insight-card-4">
        <div class="insight-num" style="color:#60a5fa">📌 Insight 4</div>
        <div class="insight-headline">HP and Defense are only weakly correlated (r = 0.247)</div>
        <div class="insight-number" style="color:#60a5fa">r = 0.247</div>
        <div class="insight-so-what">Blissey: 255 HP, 10 Defense. Shuckle: 20 HP, 230 Defense. Two completely different bulk strategies. <strong style="color:#e6edf3">So what?</strong> "Tanky" means two completely different things in Pokémon. A team builder must choose between HP-based durability and Defense-based physical resilience — they don't come packaged together.</div>
      </div>

      <div class="insight-card insight-card-5">
        <div class="insight-num" style="color:#f87171">📌 Insight 5</div>
        <div class="insight-headline">Stat balance is flat across all 6 generations (Δ &lt; 30 Total)</div>
        <div class="insight-number" style="color:#f87171">&lt; 30 pts</div>
        <div class="insight-so-what">Average Total varies by less than 30 points across Gen 1–6 (chi-square Legendary × Generation: p = {sr['chi2_legendary_gen']['p_value']:.3f}, not significant). <strong style="color:#e6edf3">So what?</strong> Game designers deliberately resisted power creep. No generation is objectively "harder" or "easier" to build competitive teams with — the balance holds.</div>
      </div>

      <!-- Final answer -->
      <div class="answer-box">
        <div class="answer-box-title">🎯 Final Answer — The Project Question</div>
        <div style="font-style:italic;color:#8b949e;font-size:12px;margin-bottom:10px">"How do types and generations differ in stats, and how different are legendaries?"</div>
        <div class="answer-box-text">
          <strong>Legendaries</strong> are categorically stronger in every stat by +220 Total on average (p &lt; 0.001, Cohen's d = 2.53) — they are a separate power class, not an outlier group.
          <strong>Types differ substantially</strong>: Dragon averages 550.5 Total while Bug averages only 378.9 — a 171-point gap driven by game design intent, not randomness.
          <strong>Generations are remarkably balanced</strong>: despite 17 years of games, average Total varies by less than 30 points across all 6 generations, confirming that Game Freak deliberately maintained stat balance.
        </div>
      </div>

      <!-- limitations -->
      <div class="two-col">
        <div class="card">
          <h3>⚠️ Limitations</h3>
          <ul style="font-size:12px;color:#8b949e;line-height:1.9;padding-left:16px">
            <li>Dataset covers only Gen 1–6 (up to 2013) — excludes 300+ Gen 7–9 Pokémon</li>
            <li>Mega Evolutions inflate type averages — Dragon's avg is boosted by Mega Rayquaza</li>
            <li>Base stats ≠ in-game performance — IVs, EVs, natures, moves, and abilities are excluded</li>
            <li>Competitive tiers are not represented — a 450 Total Pokémon can outperform a 600 Total with the right moveset</li>
            <li>No time dimension — cannot track stat inflation/deflation over game patches</li>
          </ul>
        </div>
        <div class="card">
          <h3>🚀 Next Steps</h3>
          <ul style="font-size:12px;color:#8b949e;line-height:1.9;padding-left:16px">
            <li>Add Gen 7–9 data to test whether power creep has begun</li>
            <li>Build a logistic regression model to predict Legendary status from stats</li>
            <li>Separate Mega forms into their own group and re-run type analysis</li>
            <li>Merge with competitive tier data (Smogon OU/UU) to validate real-world usage vs stats</li>
            <li>Add move pool data to analyze coverage alongside base stats</li>
          </ul>
        </div>
      </div>

    </div>

    <!-- ── 11. Legendary ───────────────────────────────────────────────────── -->
    <div class="section" id="s-legendary">
      <div class="chapter-tag">Chapter 3 · Insights</div>
      <div class="section-hero">
        <div class="section-hero-icon">⭐</div>
        <div>
          <div class="section-hero-title">Legendary Power Gap</div>
          <div class="section-hero-sub">How much stronger are Legendary Pokémon — stat by stat?</div>
        </div>
      </div>
      <div class="two-col">
        <div class="card">
          <h3>Radar — Avg Stats Comparison</h3>
          <img class="chart" src="data:image/png;base64,{charts['radar']}" alt="Radar chart">
        </div>
        <div class="card">
          <h3>Legendary vs Normal — Every Stat</h3>
          <table class="desc">
            <thead><tr><th>Stat</th><th style="color:#a78bfa">Legendary</th><th style="color:#34d399">Normal</th><th>Gap</th></tr></thead>
            <tbody>{legendary_diff_rows}</tbody>
          </table>
          <br>
          <img class="chart" src="data:image/png;base64,{charts['pie']}" alt="Pie chart">
        </div>
      </div>
      <div class="insight"><strong>The gap is enormous:</strong> Legendaries average <strong>637 Total</strong> vs <strong>417 for Normal</strong> — a <strong>+220 point advantage</strong>. Their Sp. Atk leads all categories with a +53.7 gap. Despite being only 8.1% of all Pokémon, Legendaries completely dominate competitive play.</div>
    </div>

    <!-- ── 8. Types ───────────────────────────────────────────────────────── -->
    <div class="section" id="s-types">
      <div class="chapter-tag">Chapter 3 · Insights</div>
      <div class="section-hero">
        <div class="section-hero-icon">🎨</div>
        <div>
          <div class="section-hero-title">Type Analysis</div>
          <div class="section-hero-sub">Which types are most common — and which hit hardest?</div>
        </div>
      </div>
      <div class="two-col">
        <div class="card">
          <h3>Pokémon Count by Primary Type</h3>
          <img class="chart" src="data:image/png;base64,{charts['type1']}" alt="Type distribution">
        </div>
        <div class="card">
          <h3>Top 10 Types by Average Total Stat</h3>
          <img class="chart" src="data:image/png;base64,{charts['type_avg']}" alt="Type avg total">
        </div>
      </div>
      <div class="insight"><strong>Interesting split:</strong> <strong>Water</strong> (112) and <strong>Normal</strong> (98) are the most common types — but neither ranks near the top for average power. <strong>Dragon</strong> and <strong>Psychic</strong> are far fewer in number but rank highest on average Total — they are the "elite" types by design.</div>
    </div>

    <!-- ── 9. Generations ─────────────────────────────────────────────────── -->
    <div class="section" id="s-generations">
      <div class="chapter-tag">Chapter 3 · Insights</div>
      <div class="section-hero">
        <div class="section-hero-icon">🕹️</div>
        <div>
          <div class="section-hero-title">Generation Analysis</div>
          <div class="section-hero-sub">How did Pokémon evolve across the 6 game generations?</div>
        </div>
      </div>
      <div class="two-col">
        <div class="card">
          <h3>Pokémon Added per Generation</h3>
          <div style="margin-top:8px">{gen_items}</div>
        </div>
        <div class="card">
          <h3>Average Key Stats by Generation</h3>
          <img class="chart" src="data:image/png;base64,{charts['gen']}" alt="Generation stats">
        </div>
      </div>
      <div class="insight"><strong>Gen 1 vs later:</strong> Gen 1 introduced the most Pokémon (166). Stats are remarkably <strong>consistent across generations</strong> — game designers deliberately balanced each new generation to feel equivalent to the original, maintaining Attack and Defense averages within ~5 points of each other.</div>
    </div>

    <!-- ── 10. Rankings ───────────────────────────────────────────────────── -->
    <div class="section" id="s-rankings">
      <div class="chapter-tag">Chapter 3 · Insights</div>
      <div class="section-hero">
        <div class="section-hero-icon">🏆</div>
        <div>
          <div class="section-hero-title">Top 5 Pokémon Rankings</div>
          <div class="section-hero-sub">The strongest by Total power, raw Attack, and pure Speed.</div>
        </div>
      </div>
      <div class="three-col">
        <div class="card">
          <h3>⚡ Highest Total</h3>
          {row5(r['top5_total'], 'Total', 'Total')}
        </div>
        <div class="card">
          <h3>⚔️ Highest Attack</h3>
          {row5(r['top5_attack'], 'Attack', 'Attack')}
        </div>
        <div class="card">
          <h3>💨 Highest Speed</h3>
          {row5(r['top5_speed'], 'Speed', 'Speed')}
        </div>
      </div>
      <div class="insight"><strong>Mega Mewtwo dominates:</strong> Mega Mewtwo X holds the highest Attack (190) and ties for the highest Total (780) alongside Mega Rayquaza. <strong>Deoxys Speed Forme</strong> at 180 Speed is a pure speed specialist — its Total is only 600, trading bulk for unmatched quickness.</div>
    </div>

  </div><!-- end #content -->
</div><!-- end #shell -->

<div id="footer">Made with IBM Bob &nbsp;·&nbsp; Python analysis: pandas · numpy · matplotlib &nbsp;·&nbsp; Dataset: Pokémon (800 records)</div>

<script>
(function(){{
  var sections = ['s-dataset','s-glance','s-cleaning','s-stats','s-distribution','s-correlation','s-manipulation','s-statistics','s-visualisation','s-insights','s-legendary','s-types','s-generations','s-rankings'];
  var content  = document.getElementById('content');
  var fill     = document.getElementById('progress-fill');
  var links    = document.querySelectorAll('.nav-link');
  var total    = sections.length;

  function setActive(id){{
    links.forEach(function(l){{
      l.classList.toggle('active', l.getAttribute('onclick').indexOf(id) > -1);
    }});
    var idx = sections.indexOf(id);
    fill.style.width = ((idx+1)/total*100) + '%';
  }}

  window.goTo = function(id){{
    var el = document.getElementById(id);
    if(el) content.scrollTo({{top: el.offsetTop, behavior:'smooth'}});
    setActive(id);
  }};

  window.showDistTab = function(tab){{
    document.querySelectorAll('.dist-panel').forEach(function(p){{p.classList.remove('active')}});
    document.querySelectorAll('.dist-tab').forEach(function(t){{t.classList.remove('active')}});
    document.getElementById('dist-'+tab).classList.add('active');
    event.target.classList.add('active');
  }};

  // Highlight nav on scroll
  content.addEventListener('scroll', function(){{
    var scrollTop = content.scrollTop + 80;
    var active = sections[0];
    sections.forEach(function(id){{
      var el = document.getElementById(id);
      if(el && el.offsetTop <= scrollTop) active = id;
    }});
    setActive(active);
  }});
  window.togglePanel = function(){{
    var panel   = document.getElementById('s-panel');
    var overlay = document.getElementById('s-overlay');
    var open    = panel.classList.contains('open');
    if(open){{
      panel.classList.remove('open');
      overlay.classList.remove('open');
      setTimeout(function(){{overlay.style.display='none'}}, 200);
    }} else {{
      overlay.style.display = 'block';
      setTimeout(function(){{
        panel.classList.add('open');
        overlay.classList.add('open');
      }}, 10);
    }}
  }};
}})();
</script>
</body>
</html>"""

with open('pokemon_analysis_report.html', 'w', encoding='utf-8') as f:
    f.write(html)

print(f"✅ Split-panel report written → pokemon_analysis_report.html  ({len(html)//1024} KB)")
