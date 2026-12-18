import pandas as pd

df = pd.read_csv('Pokemon.csv', sep=',', encoding='utf-8', header=0, index_col=False)
df['Type 2'] = df['Type 2'].fillna('None')

SEP = '\n' + '='*70 + '\n'

print(SEP + 'HEAD — first 10 rows')
print(df.head(10).to_string())

print(SEP + 'TAIL — last 10 rows')
print(df.tail(10).to_string())

print(SEP + 'SAMPLE — 10 random rows')
print(df.sample(10, random_state=42).to_string())

print(SEP + 'SHAPE')
print(f'  {df.shape[0]} rows  x  {df.shape[1]} columns')
print(f'  One file — no joins needed')

print(SEP + 'PRIMARY KEY CHECK')
print(f'  Unique "#"         : {df["#"].nunique()}  (of {len(df)} rows)')
print(f'  Unique Name        : {df["Name"].nunique()}')
print(f'  Unique # + Name    : {df[["#","Name"]].drop_duplicates().shape[0]}')
print(f'  --> Name alone is the unique key (Mega forms share the same #)')

print(SEP + 'DUPLICATE # — Pokémon with alternate / Mega forms')
dupes = df[df.duplicated('#', keep=False)].sort_values('#')
print(dupes[['#','Name','Type 1','Type 2','Total']].head(20).to_string())

print(SEP + 'TYPE 1 — value counts')
print(df['Type 1'].value_counts().to_string())

print(SEP + 'GENERATION — value counts (sorted)')
print(df['Generation'].value_counts().sort_index().to_string())

print(SEP + 'LEGENDARY — value counts')
print(df['Legendary'].value_counts().to_string())

print(SEP + 'NUMERIC STAT RANGES')
for col in ['Total','HP','Attack','Defense','Sp. Atk','Sp. Def','Speed']:
    s = df[col]
    print(f'  {col:12s}  min={s.min():3d}  max={s.max():3d}  mean={s.mean():5.1f}  median={s.median():.0f}')

print(SEP + 'TIME / PLACE COVERAGE')
print(f'  Generations: {df["Generation"].min()} to {df["Generation"].max()}  (Gen 1=1996 Red/Blue  ...  Gen 6=2013 X/Y)')
print(f'  No geographic column — franchise is global, no country/city field')

print(SEP + 'NULL SUMMARY')
print(df.isnull().sum().to_string())
