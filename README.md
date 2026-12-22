# ECO346 Lab (FA24-BED-105)

Student: FA24-BED-105 (r=105, k_country=105, k_district=105)
Focus country (A3): St. Kitts and Nevis (KNA)
Focus district (A4): Jaffarabad (408), Balochistan

## Q12 (submitted in prediction form before running Part II)
- W1: I expected 2018 and 2023 to be directly comparable under the same fixed color limits; countries whose remittances changed would shift shade, while a shared scale would prevent misleading differences from rescaling.
- D3: I expected some district shares/classes to change after removing hhweight because households would count equally; Jaffarabad (0 of 79 foreign-remittance households) would remain 0% and in the lowest Fisher-Jenks class, though class breaks might shift.

## Q13 - W1 (earlier year)
- Map: `figures/w1_2018_vs_2023_equal_earth.svg` (2018 beside 2023, Equal Earth, same palette and identical fixed color-scale limits 0.0-37.8446).
- Map units with 2018 value (ISO_A3_EH, Kosovo recoded): **148/177**. (2023: 144/177 for reference.)
- Focus country KNA 2018 value: **2.409504% of GDP** (2023: 3.523087%).
- Comparison: My prediction was partly right: the shared fixed limits made 2018 and 2023 directly comparable, so shade changes reflect real value changes rather than rescaling (KNA rises from 2.41% to 3.52% but has no map unit on the NE 110m map). I missed that coverage also differs slightly (148 map units in 2018 vs 144 in 2023) because of missing-year values. Chapter 7 idea: **comparable color scales / temporal comparability** - using identical class/scale limits is necessary for honest map-to-map comparison over time.

## Q14 - D3 (no weights)
- Map: `figures/d3_weighted_vs_unweighted.svg` (unweighted beside weighted, 5 Fisher-Jenks classes). GB, AJK and 5 unsurveyed Balochistan districts shown in gray labeled "not surveyed"; districts with <50 households marked.
- Focus district Jaffarabad (408): weighted share **0.000000%**, class **1/5**; unweighted share **0.000000%**, class **1/5**.
- Unweighted Fisher-Jenks breaks (upper %): [3.26087, 8.510638, 17.307692, 28.823529, 42.528736]. (Weighted: [2.746363, 8.390238, 15.844301, 25.891841, 37.683269].)
- Comparison: My prediction held for Jaffarabad: with 0 of 79 households receiving foreign remittances, both weighted and unweighted shares are 0% and it stays in the lowest Fisher-Jenks class (1). As expected, removing hhweight still changed the classification structure: unweighted breaks shift upward (e.g., 3.26 vs 2.75) because each household counts equally, altering district estimates and class boundaries. Chapter 7 idea: **weighting/representativeness** - survey weights adjust for unequal selection probabilities, so unweighted maps can misrepresent population shares and the resulting classes.

## Files
- `code/w1_lab.py`, `code/w1_numbers.txt` (Q13/W1)
- `code/d3_lab.py`, `code/d3_numbers.txt` (Q14/D3)
- `figures/w1_2018_vs_2023_equal_earth.svg`
- `figures/d3_weighted_vs_unweighted.svg`
