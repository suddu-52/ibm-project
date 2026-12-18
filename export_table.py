import pandas as pd, json

df = pd.read_csv('Pokemon.csv')
df['Type 2'] = df['Type 2'].fillna('None')
df.columns = [c.strip().replace(' ', '_').replace('.', '') for c in df.columns]

rows = df[['#','Name','Type_1','Type_2','Total','HP','Attack','Defense','Sp_Atk','Sp_Def','Speed','Generation','Legendary']].to_dict(orient='records')

with open('pokemon_rows.json', 'w') as f:
    json.dump(rows, f)

print(f"✅ Exported {len(rows)} rows → pokemon_rows.json")
