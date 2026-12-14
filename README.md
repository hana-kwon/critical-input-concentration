# How concentrated are critical inputs in one supplier country?

Replication code for a descriptive figure built entirely from public trade data (CEPII BACI).
For eight inputs that governments have placed under export controls, it asks a simple question:
if the largest exporter stopped selling, how much of world trade would disappear, and how many
importing countries would lose at least half of their supply?

![Figure 1](outputs/figure1_concentration.png)

## Results

Base year is the year before the first export control on each input. Shares exclude the removed
country's own imports.

| Input (HS6) | Base year | Largest exporter | World imports lost | Importers losing half or more |
|---|---|---|---|---|
| Permanent magnets (850511) | 2024 | China | 64% | 104 of 210 |
| Graphite (2504, 380110) | 2022 | China | 57% | 37 of 172 |
| Memory chips (854232) | 2023 | Korea | 34% | 5 of 204 |
| Gallium, germanium, etc. (811292) | 2022 | China | 31% | 12 of 85 |
| Doped wafers (381800) | 2021 | Japan | 30% | 2 of 177 |
| Rare earths (2805.30, 2846) | 2024 | Myanmar | 26% | 1 of 138 |
| Semiconductor equipment (8486 etc.) | 2021 | Japan | 25% | 1 of 201 |
| Processors and controllers (854231) | 2021 | Taiwan | 17% | 2 of 211 |

Full values: [`outputs/concentration_summary.csv`](outputs/concentration_summary.csv).

## Reproduce

```bash
pip install -r requirements.txt

# 1. Download BACI HS17 V202601 from CEPII into data/raw/ (see data/raw/README.md)
python src/01_extract_baci.py      # ~10 min: pulls the 17 HS6 codes out of the 2017-2024 files
python src/02_concentration.py     # removal simulation + figure; checks all 8 rows against the table above

# Or redraw the figure only, from the included summary (no download needed)
python src/02_concentration.py --from-summary
```

## Design

- **Product groups** (`config/hs_groups.csv`) were fixed before any trade value was looked at. Each
  code is checked against the product list shipped with this BACI release
  (`outputs/product_list_check.csv`), and the extraction stops if a code is missing.
- **Code sources.** Rare earths follow Alfaro, Fadinger, Schymik and Virananda (NBER w33877).
  Semiconductor equipment, doped wafers, processors and memory follow Bonnet, Ciani and Zaurino
  (JRC, 2025), Appendix A, keeping only equipment codes whose description names semiconductors.
  Graphite and gallium/germanium use the HS6 headings closest to the products in China's 2023
  export controls; these codes were checked against BACI's descriptions, not against the control notices.
- **Removal rule.** In the base year, the exporter with the largest total exports of the group is
  removed. "World imports lost" is that exporter's share of all imports by other countries.
  An importer counts as exposed if that exporter supplied at least 50% of its imports of the group.

## Caveats

- HS6 headings are coarse. 811292 mixes gallium and germanium with hafnium, indium, niobium,
  rhenium and vanadium, so it overstates the trade actually covered by the 2023 control.
- Trade values are in current USD (BACI reconciles exporter and importer reports). Re-exports
  through hubs are counted where they are recorded, not where the input was made.
- BACI reports Taiwan as "Other Asia, n.e.s." (code 490).
- The figure is descriptive: it measures exposure to one supplier, not the effect of any control.

## Data licence

CEPII BACI is distributed under the Etalab Open Licence 2.0 and is not redistributed here.
Gaulier, G. and Zignago, S. (2010). BACI: International Trade Database at the Product-Level.
CEPII Working Paper 2010-23.

## Author

Hana Kwon, Harvard Business School — [hana-kwon.github.io](https://hana-kwon.github.io)

Code: MIT licence.
