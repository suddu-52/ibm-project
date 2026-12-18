import pandas as pd
import numpy as np

df_raw = pd.read_csv('Pokemon.csv', sep=',', encoding='utf-8', header=0, index_col=False)

SEP = '\n' + '='*70

# ── 1. Shape
print(SEP + '\n1. SHAPE')
print(f'  Rows: {df_raw.shape[0]}   Cols: {df_raw.shape[1]}')

# ── 2. Dtypes
print(SEP + '\n2. DTYPES')
print(df_raw.dtypes.to_string())

# ── 3. Missing values
print(SEP + '\n3. MISSING VALUES')
print(df_raw.isnull().sum().to_string())

# ── 4. Duplicates – full row
print(SEP + '\n4. DUPLICATE ROWS (exact)')
print(f'  Fully duplicated rows: {df_raw.duplicated().sum()}')

# ── 5. Duplicates – Name column (primary key)
print(SEP + '\n5. DUPLICATE NAMES (primary key)')
dup_names = df_raw[df_raw.duplicated("Name", keep=False)]
print(f'  Rows with duplicate Name: {len(dup_names)}')
if len(dup_names): print(dup_names[["#","Name"]].to_string())

# ── 6. Whitespace / hidden chars in string cols
print(SEP + '\n6. LEADING/TRAILING WHITESPACE IN STRING COLS')
for col in df_raw.select_dtypes(include='object').columns:
    n = (df_raw[col].dropna() != df_raw[col].dropna().str.strip()).sum()
    print(f'  {col:12s}: {n} values with extra whitespace')

# ── 7. Unexpected characters in Name
print(SEP + '\n7. NAME — UNEXPECTED CHARACTERS')
bad_names = df_raw[df_raw['Name'].str.contains(r'[^\w\s\.\-\'\:]', na=False)]
print(f'  Names with unexpected chars: {len(bad_names)}')
if len(bad_names): print(bad_names[['#','Name']].head(10).to_string())

# ── 8. Valid Type values
print(SEP + '\n8. VALID TYPE VALUES')
valid_types = {'Fire','Water','Grass','Electric','Psychic','Ice','Dragon','Dark',
               'Fighting','Poison','Ground','Flying','Bug','Rock','Ghost','Steel',
               'Normal','Fairy'}
bad_t1 = df_raw[~df_raw['Type 1'].isin(valid_types)]
bad_t2 = df_raw[(df_raw['Type 2'].notna()) & (~df_raw['Type 2'].isin(valid_types))]
print(f'  Invalid Type 1 values: {len(bad_t1)}')
print(f'  Invalid Type 2 values (excl nulls): {len(bad_t2)}')

# ── 9. Numeric stat ranges — negatives / zeros / extreme outliers
print(SEP + '\n9. NUMERIC STAT SANITY (negatives / zeros)')
stat_cols = ['Total','HP','Attack','Defense','Sp. Atk','Sp. Def','Speed']
for col in stat_cols:
    neg = (df_raw[col] < 0).sum()
    zero = (df_raw[col] == 0).sum()
    print(f'  {col:12s}  min={df_raw[col].min():4d}  max={df_raw[col].max():4d}  negatives={neg}  zeros={zero}')

# ── 10. Total = sum of 6 stats?
print(SEP + '\n10. TOTAL COLUMN INTEGRITY (Total == HP+Atk+Def+SpA+SpD+Spd)')
computed = df_raw['HP'] + df_raw['Attack'] + df_raw['Defense'] + \
           df_raw['Sp. Atk'] + df_raw['Sp. Def'] + df_raw['Speed']
mismatch = (df_raw['Total'] != computed).sum()
print(f'  Rows where Total != sum of 6 stats: {mismatch}')

# ── 11. Generation range
print(SEP + '\n11. GENERATION VALUES')
print(f'  Unique generations: {sorted(df_raw["Generation"].unique())}')
invalid_gen = df_raw[~df_raw['Generation'].isin([1,2,3,4,5,6])]
print(f'  Rows outside 1-6: {len(invalid_gen)}')

# ── 12. Legendary dtype
print(SEP + '\n12. LEGENDARY COLUMN')
print(f'  Dtype  : {df_raw["Legendary"].dtype}')
print(f'  Values : {df_raw["Legendary"].value_counts().to_dict()}')

# ── 13. # column — should be positive int
print(SEP + '\n13. POKÉDEX # COLUMN')
print(f'  Min: {df_raw["#"].min()}  Max: {df_raw["#"].max()}  Negatives: {(df_raw["#"]<0).sum()}  Zeros: {(df_raw["#"]==0).sum()}')

# ── 14. Case consistency in types
print(SEP + '\n14. CASE CONSISTENCY IN TYPE COLUMNS')
print('  Type 1 unique:', sorted(df_raw['Type 1'].unique()))
print('  Type 2 unique (non-null):', sorted(df_raw['Type 2'].dropna().unique()))

print('\n' + SEP + '\n✅ AUDIT COMPLETE\n')
