# ECO346 Lab Exam ? FA24-BED-105 (W1 + D3)

**Course:** Data Visualization Techniques for Economists (ECO346) ? Fall 2026, Section B  
**Student:** FA24-BED-105 (Abuzar)  
**Computed indices:** r = 105 | focus country k = ((105?1) mod 217)+1 = **105** | focus district k = ((105?1) mod 126)+1 = **105**  
**Assigned changes:** W1 (r is odd) and D3 (r mod 3 = 0)  
**Focus country (A3):** St. Kitts and Nevis (KNA)  
**Focus district (A4):** Jaffarabad (408), Balochistan

---

## Repository structure
```
ECO346-LAB-FA24-BED-105/
??? code/
?   ??? w1_lab.py          # Q13 (W1): 2018 vs 2023 remittances map
?   ??? w1_numbers.txt     # Q13 verified numbers
?   ??? d3_lab.py          # Q14 (D3): weighted vs unweighted district map
?   ??? d3_numbers.txt     # Q14 verified numbers
??? figures/
?   ??? w1_2018_vs_2023_equal_earth.svg
?   ??? d3_weighted_vs_unweighted.svg
??? README.md
```

---

## Q12 ? Prediction (submitted in prediction form before running Part II)

- **W1 prediction:** I expected 2018 and 2023 to be directly comparable under the same fixed color limits; countries whose remittances changed would shift shade, while a shared scale would prevent misleading differences from rescaling.
- **D3 prediction:** I expected some district shares/classes to change after removing `hhweight` because households would count equally; Jaffarabad (0 of 79 foreign-remittance households) would remain 0% and in the lowest Fisher?Jenks class, though class breaks might shift.

---

## Q13 ? W1 (Earlier year: 2018 vs 2023)

**Change applied:** Mapped 2018 personal remittances (% of GDP) in Equal Earth beside the 2023 map, using the **same palette and identical fixed color-scale limits** on both panels so the two years are directly comparable.

**Figure:** [`figures/w1_2018_vs_2023_equal_earth.svg`](figures/w1_2018_vs_2023_equal_earth.svg)

**Key numbers (reported in main form):**
- Map units with a 2018 value (best key = `ISO_A3_EH`, Kosovo recoded `-99 ? XKX`): **148 / 177**
- Map units with a 2023 value (same key): **144 / 177** (reference)
- Focus country (St. Kitts and Nevis, KNA) 2018 value: **2.409504% of GDP**
- Focus country (KNA) 2023 value: **3.523087% of GDP**
- Shared fixed color-scale limits: **0.0 to 37.844578** (% of GDP)

**Comparison with prediction (?100 words):**  
My prediction was partly right: the shared fixed limits (0?37.84%) made 2018 and 2023 directly comparable, so shade changes reflect real value changes rather than rescaling. St. Kitts and Nevis rose from 2.409504% (2018) to 3.523087% (2023), but it has no Natural Earth 110m map unit, so it is not drawn. I missed that coverage differs (148 map units in 2018 vs 144 in 2023) because of missing year values. **Chapter 7 idea:** *comparable color scales / temporal comparability*?identical scale limits are required for honest map-to-map comparison over time.

---

## Q14 ? D3 (No weights)

**Change applied:** Recomputed district foreign-remittance shares **without `hhweight`** (unweighted mean of `hh_inc_remit_for > 0`; missing values left out), classified into **5 Fisher?Jenks classes**, and plotted beside the weighted A4 map. As required, GB, AJK, and the five unsurveyed Balochistan districts are shown in gray labeled ?not surveyed?, and districts with <50 households are marked.

**Figure:** [`figures/d3_weighted_vs_unweighted.svg`](figures/d3_weighted_vs_unweighted.svg)

**Key numbers (reported in main form):**
- Focus district Jaffarabad (408): **weighted share = 0.000000%**, class **1/5**
- Focus district Jaffarabad (408): **unweighted share = 0.000000%**, class **1/5**
- Unweighted Fisher?Jenks breaks (upper, %): **[3.26087, 8.510638, 17.307692, 28.823529, 42.528736]**
- Weighted Fisher?Jenks breaks (upper, %): **[2.746363, 8.390238, 15.844301, 25.891841, 37.683269]**
- Districts with share == 0 (unweighted): **43** | Districts with n < 50 households: **7**

**Comparison with prediction (?100 words):**  
My prediction held for Jaffarabad: with 0 of 79 households receiving foreign remittances, both weighted and unweighted shares are 0.000000% and class 1. As expected, removing `hhweight` still changed the structure: unweighted Fisher?Jenks breaks shifted upward (3.26, 8.51, 17.31, 28.82, 42.53) versus weighted (2.75, 8.39, 15.84, 25.89, 37.68) because each household counts equally, altering district estimates and class boundaries. **Chapter 7 idea:** *weighting/representativeness*?survey weights correct unequal selection probabilities; unweighted maps can distort population shares and the resulting classes.

---

## Reproducibility
Both scripts read inputs directly from the course repository (`https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/`) and write figures/numbers locally.

```bash
pip install pandas numpy geopandas matplotlib mapclassify pyogrio
python code/w1_lab.py
python code/d3_lab.py
```

## Data sources
- World Bank WDI: Personal remittances, received (% of GDP) (`BX.TRF.PWKR.DT.GD.ZS`), via course repo.
- Natural Earth 110m (`world_ne110.gpkg`), via course repo.
- PSLM 2019?20 district microdata subset (`pslm_hh_subset.csv`) and district boundaries (`pak_districts_pslm2019.gpkg`), via course repo.
