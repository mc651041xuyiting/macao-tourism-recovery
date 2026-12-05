# Macao tourism and hotel accommodation recovery

Did tourism recover to its 2019 level by 2025, and did same-day and overnight trips recover equally? This repository presents the descriptive analysis from CISC7204 Class D, Team 05. The personal portfolio focuses on visitor mix and visual communication.

## Findings

Macao recorded 40,069,360 visitor trips in 2025, up from 39,406,181 in 2019 (+1.68%). Same-day trips rose by 2,751,461 while overnight trips fell by 2,088,282. The same-day share grew from 52.72% to 58.71%. Official annual guest-room occupancy fell from 90.8% to 89.4%, a difference of 1.4 percentage points.

![Annual changes in visitor and guest counts alongside official annual occupancy](figures/09_endpoint_annual_2025_vs_2019.png)

![Yearly recovery and changes in the composition of visitor trips](figures/05_yearly_recovery_and_composition.png)

## Data and permission

The Statistics and Census Service (DSEC) of the Macao SAR publishes the visitor arrivals and hotel statistics. DSEC permits reproduction of statistical data with source attribution. The included inputs are aggregate statistics. The team reconciled monthly observations against the source editions. The provenance file records the workbook, sheet, row and column for selected values.

- [DSEC source workbook links, editions and retrieval status](data/source_manifest.json)
- [DSEC publication and data reuse notice](https://www.dsec.gov.mo/File/GuideToMacaoStatisticalPublication.aspx?lang=en-US)
- [Monthly variable definitions](data/Codebook.md) and [source cells](data/selected_provenance.csv)

## Method and limits

The Python script checks the 108 monthly observations from January 2017 through December 2025, including the identity between total, same-day and overnight trips. It compares the same calendar months in 2017–2019 and 2023–2025, then compares the annual endpoints of 2019 and 2025. Annual trip totals sum monthly counts. Same-day share divides same-day trips by all trips in the same year. The occupancy comparison uses the published annual rates.

Trips may include repeat visits. Hotel guest registrations also include residents. These measures describe different populations, and the aggregate series cannot show which travellers used hotels or whether a change in visitor mix caused a change in occupancy.

## Reproduce the figures and tables

Download and extract this repository or clone it. All prepared input CSVs are included under `data/`. In the repository directory, run the following with Python 3.14.

```sh
python -m pip install -r requirements.txt
python run_analysis.py
```

This rebuilds 14 PNG figures, 17 CSV tables and a JSON summary. Compare the headline figures against [the annual endpoint table](tables/12_endpoint_2025_vs_2019_annual.csv) and the shares against [annual visitor composition](tables/02_annual_counts_and_composition.csv).

## Credits

Team 05 produced the semester study. XUYITING contributed to the analysis notebook, developed the visitor-mix visual narrative, led the November slide design and helped present the results, then integrated the team's text, data and figures for the final presentation.

[Personal portfolio](https://mc651041xuyiting.github.io/data-science-portfolio/) · [Full team repository, including the notebook and original workbooks](https://github.com/ByronLen/cisc7204-macao-tourism-recovery)
