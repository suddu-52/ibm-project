# Pokémon Stats: Are Legendaries Really That Strong?

## Project Question

> *Do Legendary Pokémon have a statistically significant advantage over non-Legendary ones, and which types and generations are the strongest?*

This interactive Streamlit app explores the full base-stat dataset of 800 Pokémon forms across 6 generations, using descriptive statistics, hypothesis testing, and rich Plotly visualisations to answer that question rigorously.

---

## Dataset

- **Source:** [Pokémon with stats — Kaggle](https://www.kaggle.com/datasets/abcsds/pokemon)
- **File:** `Pokemon_clean.csv` (800 rows × 13 columns)
- **Columns:** `#`, `Name`, `Type_1`, `Type_2`, `Total`, `HP`, `Attack`, `Defense`, `Sp_Atk`, `Sp_Def`, `Speed`, `Generation`, `Legendary`

---

## How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Launch the app (from the project directory)
streamlit run app.py
```

The app will open automatically at `http://localhost:8501`.

---

## 5 Key Findings

1. **Legendaries dominate** — They average **637 Total** vs **417** for normal Pokémon, a +220 point gap. The difference is highly significant (p < 0.001) with a large effect size (Cohen's d = 1.83).

2. **Dragon type is the elite** — Dragon Pokémon have the highest average Total (~601) but represent only ~50 Pokémon — rarity and power go hand in hand by design.

3. **Speed is the most independent stat** — It has the lowest average Pearson correlation with the other six stats (mean r ≈ 0.38), making it the hardest to predict from a Pokémon's other attributes.

4. **Bulk has two dimensions** — HP and Defense are only weakly correlated (r = 0.247), meaning physical and special bulk are independent design axes.

5. **Generation balance is flat** — Average Total across Gen 1–6 varies by fewer than 30 points, confirming that Game Freak maintained consistent power levels throughout the franchise.

---

## File Structure

```
c:\projects\ibm\
├── app.py                  # Main Streamlit application (8 pages)
├── Pokemon_clean.csv       # Cleaned dataset (800 Pokémon)
├── requirements.txt        # Python package dependencies
└── README.md               # This file
```

---

## App Pages

| # | Page | Description |
|---|------|-------------|
| 1 | 🗂 Data Table | Searchable, filterable table with KPIs and CSV download |
| 2 | 📋 Profile | Column types, null analysis, per-column expanders |
| 3 | 📈 Distribution | Histograms, box plots, skewness stats |
| 4 | 📐 Statistics | Group stats, CIs, t-test, ANOVA, chi-square |
| 5 | 🔗 Correlation | Heatmaps, pair plot, scatter picker |
| 6 | 📊 Visualisation | Type / generation / legendary charts |
| 7 | 💡 Insights | Numbered findings, final answer, limitations |
| 8 | 🔍 Explorer | Search by name, stat cards, type comparison |

---

## Sidebar Filters

All pages respond to the same sidebar filters:

- **Generation** (1–6, multi-select)
- **Type 1** (all 18 types, multi-select)
- **Exclude Mega Forms** (checkbox)
- **Legendaries only** (checkbox)
