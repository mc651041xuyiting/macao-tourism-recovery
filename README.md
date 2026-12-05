# Macao tourism and hotel accommodation recovery

How far did Macao's visitor arrivals and hotel occupancy recover, how did monthly visitor patterns change, and how closely did arrivals and occupancy move together? This repository presents the analysis from CISC7204 Class D, Team 05, covering January 2017 through December 2025. The personal portfolio focuses on visitor mix and visual communication.

[Open the analysis notebook with saved outputs](Macao_Tourism_Recovery_Aligned.ipynb).

## Project materials

- [Final research report](documents/cisc7204-Class_D-Team_05-FinalReport.pdf)
- [Final presentation](cisc7204-Class_D-Team_05-FinalPPT.pptx)
- [Offline results snapshot](START_HERE_Results_and_Figures.html)
- [Interactive dashboard instructions](dashboard/README.md)
- [Original visitor and hotel workbooks](raw/core/) and [MICE workbooks](raw/mice/)
- [Data verification report](validation/Verification_Report.md)
- [File-by-file archive upload check](archive_upload_audit.txt)

The supplementary source-market file carries an internal-check label because its individual components have yet to receive a complete independent source-cell audit. It contains aggregate monthly counts by source region and is excluded from the formal figures. The included `file_manifest.json` records the original archive's file hashes. This repository has subsequently revised documentation, dependency lists and regenerated outputs.

## Findings

### RQ1 — Recovery levels and visitor composition

**Annual arrivals exceeded 2019 by 2025, with growth concentrated in same-day trips.** Total visitor trips rose from 39,406,181 to 40,069,360, a net increase of 663,179 (+1.68%). Same-day trips increased by 2,751,461, which offset a decline of 2,088,282 overnight trips. The same-day share rose from 52.72% to 58.71%, a change of 5.99 percentage points. This shift in visitor mix explains how total arrivals could recover while overnight visits remained below their earlier level.

| Measure | 2019 | 2025 | Change |
| --- | ---: | ---: | ---: |
| Total visitor trips | 39,406,181 | 40,069,360 | +1.68% |
| Same-day visitor trips | 20,773,482 | 23,524,943 | +13.25% |
| Overnight visitor trips | 18,632,699 | 16,544,417 | −11.21% |
| Hotel guest registrations | 14,102,425 | 14,559,875 | +3.24% |
| Same-day share of all visitor trips | 52.72% | 58.71% | +5.99 percentage points |
| Official annual room occupancy | 90.8% | 89.4% | −1.4 percentage points |

The period comparison gives additional context. Average annual arrivals in 2023–2025 remained 4.28% below the 2017–2019 average. Overnight trips were 13.91% lower, while same-day trips were 5.53% higher. Recovery accelerated within 2023–2025, so the 2025 endpoint and the three-year averages answer different questions. The 2025 arrival total exceeded the 2017–2019 annual average by 11.49%. These percentages use the stated baseline for each comparison. [Annual endpoints](tables/12_endpoint_2025_vs_2019_annual.csv), [visitor composition](tables/02_annual_counts_and_composition.csv), and [period averages](tables/03_period_scale_summary.csv).

![Annual changes in visitor and guest counts alongside official annual occupancy](figures/09_endpoint_annual_2025_vs_2019.png)

![Yearly recovery and changes in the composition of visitor trips](figures/05_yearly_recovery_and_composition.png)

**The annual gain was concentrated in particular months.** October–December 2025 contributed 1,195,015 additional trips relative to the same months of 2019, exceeding the net full-year increase. Declines in other months offset part of this gain. Removing August from both years leaves an increase of only 67,261 trips. This comparison shows how strongly the full-year result depends on the monthly distribution. [Monthly endpoint differences](tables/13_endpoint_2025_vs_2019_monthly.csv).

### RQ2 — Changes in monthly visitor patterns

**August gained the largest share of annual arrivals.** We first calculated each month's share of its own year's arrivals, then averaged those shares across the three years in each period. This gives each year equal weight. August's share rose from 9.16% in 2017–2019 to 10.80% in 2023–2025, an increase of 1.64 percentage points. August remained the peak month for total arrivals, while the lowest-share month changed from September to January.

The difference between the highest and lowest monthly shares widened from 1.90 to 3.39 percentage points for total arrivals. Same-day visits showed the largest August share gain among visitor types, at 2.12 percentage points. The recovery-period visitor profile was therefore more concentrated around its summer peak. These are changes in the distribution within a year. The annual totals above establish the scale of recovery. [Equal-year monthly shares](tables/05_equal_year_monthly_share_profiles.csv) and [monthly profile summaries](tables/06_monthly_profile_summary.csv).

![Monthly shares of annual visits, comparing equal-year profiles across baseline and recovery periods](figures/04_monthly_share_profiles.png)

### RQ3 — Visitor arrivals and hotel occupancy

**Busier visitor months generally coincided with fuller hotels, with the strongest association during recovery.** Using 36 monthly observations in each period, the Pearson correlation between arrivals and occupancy was 0.715 in 2017–2019, 0.770 in 2020–2022, and 0.913 in 2023–2025. Official annual occupancy nevertheless remained below its 2019 level in 2025. Hotel registrations, visitor trips and the occupancy rate describe different aspects of hotel demand and use. [Period-specific associations](tables/15_arrivals_occupancy_three_periods.csv).

![Monthly visitor arrivals and occupancy in the baseline, disruption and recovery periods](figures/12_arrivals_occupancy_three_periods.png)

**The adjusted overnight-trip estimate is uncertain within recovery.** In the recovery-only model controlling for calendar month and same-day trips, an additional 100,000 overnight trips was associated with an estimated 0.91 percentage-point increase in occupancy. Its 95% confidence interval ranged from −0.33 to +2.15 percentage points, crossing zero. The full-period model with period and month controls gave an estimate of +5.02 percentage points, with a 95% interval of +2.76 to +7.29. These estimates use HAC standard errors with six lags. Their sensitivity to the sample and controls limits how confidently we can describe the relationship within recovery. [Regression specifications](tables/18_occupancy_regression.csv) and [sensitivity estimates](tables/19_rq3_sensitivity.csv).

Together, the results show a recovery led by same-day visits, a larger summer share of annual trips, and a hotel occupancy rate that had yet to reach its 2019 level. The association analysis describes co-movement. The missing comparable monthly counts of available and occupied room nights prevent us from separating how supply and room use contributed to the occupancy gap.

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
python scripts/analyze_occupancy.py
python scripts/check_rq3_sensitivity.py
```

The main script rebuilds 14 PNG figures, Tables 01–17 and a JSON summary. The two regression scripts rebuild Tables 18 and 19. Compare the headline figures against [the annual endpoint table](tables/12_endpoint_2025_vs_2019_annual.csv) and the shares against [annual visitor composition](tables/02_annual_counts_and_composition.csv). Table 18 coefficients use one million visitor trips as the unit, while Table 19 uses 100,000 visitor trips. Occupancy coefficients are expressed in percentage points.

### Run the notebook

After installing the dependencies, start JupyterLab from the repository directory.

```sh
jupyter lab Macao_Tourism_Recovery_Aligned.ipynb
```

Select **Restart Kernel and Run All Cells** to execute the analysis in order. The notebook also contains the visitor-composition waterfall, exploratory STL decomposition and presentation figure exports. It uses the included prepared CSVs and the two regression scripts. The uploaded notebook retains the original archive's saved outputs.

### Rebuild the prepared monthly data

The original DSEC visitor and hotel workbooks are included under `raw/core/`. With the dependencies installed, run the following from the repository directory.

```sh
python scripts/prepare_core_data.py
python run_analysis.py
```

The extraction script rebuilds the core monthly panel. Prepared annual accommodation and corrected MICE inputs retain their separate provenance and validation records. To verify the visitor-composition table after running the notebook, use `python rq1-composition/reproduce_rq1_composition.py`.

## Credits

Team 05 produced the semester study. XUYITING contributed to the analysis notebook, developed the visitor-mix visual narrative, led the November slide design and helped present the results, then integrated the team's text, data and figures for the final presentation.

[Personal portfolio](https://mc651041xuyiting.github.io/data-science-portfolio/) · [Full team repository, including the notebook and original workbooks](https://github.com/ByronLen/cisc7204-macao-tourism-recovery)
