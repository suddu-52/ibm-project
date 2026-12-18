import os

charts_to_check = [
    'charts/dist/A_hist_grid.png',
    'charts/dist/B_boxplot_all.png',
    'charts/dist/C_Total.png',
    'charts/dist/C_HP.png',
    'charts/dist/C_Attack.png',
    'charts/dist/C_Defense.png',
    'charts/dist/C_Sp_Atk.png',
    'charts/dist/C_Sp_Def.png',
    'charts/dist/C_Speed.png',
    'charts/dist/D_generation_bar.png',
    'charts/dist/D_legendary_pie.png',
    'charts/dist/D_type1_bar.png',
    'charts/corr/1_heatmap.png',
    'charts/corr/2_scatter_top6.png',
    'charts/corr/3_scatter_Sp_Atk_vs_Sp_Def.png',
    'charts/corr/3_scatter_Attack_vs_Defense.png',
    'charts/corr/3_scatter_Attack_vs_Speed.png',
    'charts/corr/3_scatter_HP_vs_Defense.png',
]

print("Chart file audit:")
for p in charts_to_check:
    exists = os.path.exists(p)
    size = os.path.getsize(p) if exists else 0
    status = "OK" if exists and size > 1000 else "MISSING"
    print(f"  {status:7s}  {size:8d}B  {p}")
