import pandas as pd
import numpy as np
import json

df = pd.read_csv('Pokemon.csv', encoding='utf-8')
df['Type 2'] = df['Type 2'].fillna('None')

STAT_COLS = ['Total','HP','Attack','Defense','Sp. Atk','Sp. Def','Speed']

stats = {}
for col in STAT_COLS:
    s = df[col]
    skew = float(s.skew())
    kurt = float(s.kurtosis())
    if   skew >  0.5: shape = 'Right-skewed'
    elif skew < -0.5: shape = 'Left-skewed'
    else:              shape = 'Approx. Normal'
    # outliers via IQR
    q1, q3 = s.quantile(.25), s.quantile(.75)
    iqr = q3 - q1
    outliers = int(((s < q1 - 1.5*iqr) | (s > q3 + 1.5*iqr)).sum())
    stats[col] = {
        'mean':     round(float(s.mean()), 1),
        'median':   round(float(s.median()), 1),
        'std':      round(float(s.std()), 1),
        'min':      int(s.min()),
        'max':      int(s.max()),
        'q1':       int(q1),
        'q3':       int(q3),
        'iqr':      round(float(iqr), 1),
        'skew':     round(skew, 2),
        'kurt':     round(kurt, 2),
        'shape':    shape,
        'outliers': outliers,
    }

with open('dist_stats.json', 'w') as f:
    json.dump(stats, f, indent=2)

print(json.dumps(stats, indent=2))
