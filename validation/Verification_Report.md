# Data and Analysis Verification Report

Review date: November 4, 2026. Original teammate files were not modified.

## Core panel

The 108-month teammate panel matches the independently extracted official panel for all 540 values across arrivals, same-day visitors, overnight visitors, hotel guests and occupancy. Month keys are unique; visitor types reconcile. Quarterly visitor and hotel count aggregates and unweighted quarterly mean occupancy reproduce the monthly inputs.

## MICE corrections

Independent selection from the overall MICE tables found differences in 10 quarterly event counts and 25 quarterly participant/attendee counts. Differences include extraction errors and later revisions. Some original participant values were approximately 1.5, taken from duration columns. The corrected 2017 Q1 event count is 366, compared with 1,003 in the saved teammate CSV. The 2025 Q4 workbook reprints 2024 Q4 participants and attendees as 323,618, compared with the saved 421,952.

The corrected series selects the latest edition among the supplied files and retains file and cell references. It uses the overall table rather than subject, duration or cumulative tables. Quarterly event totals for 2023, 2024 and 2025 are 1,160, 1,524 and 1,861. The recent event counts are unchanged. Their recovery-period Spearman coefficients remain 0.119 with overnight arrivals, 0.133 with guests and 0.671 with total arrivals. The participant–overnight coefficient changes from 0.531 to 0.538. Long-window exploratory results must use the corrected series.

## Accommodation and source markets

The 2018 workbook reprints 2017 rooms as 36,682 and average hotel stay as 1.5 nights. This supplements the missing 2017 record. Annual room figures are not monthly available room-night denominators. The 2019 and 2025 context endpoints were checked; a new complete revision audit of every annual accommodation cell was not performed.

The 324 source-market rows have unique series/month keys, reconciled totals and nonnegative remainders. Total controls agree with the validated core panel. The individual source-market components have not all been independently checked against original official cells. They remain outside the formal unified figures.

## Original notebook diagnostics

The 2019-index diagnostics reproduce the teammate's mean absolute guest-index gaps of 15.83 points from total arrivals and 16.68 from overnight arrivals, with each closer in 18 months. Calendar-month-demeaned Spearman coefficients are 0.567 and 0.798. Raw-index one-variable OLS R-squared values are 0.467 and 0.633. Demeaned correlations and raw-index regressions are different calculations.

The original notebook used a 2019 primary benchmark and a hard-coded personal path. The unified notebook retains the final proposal's main three-year period comparison, adds the 2025/2019 endpoint and uses portable paths. The original full notebook and document-generation scripts were not executed during the initial review.

## Geographic extensions

The original regional map uses 13 selected destinations with 2019/2024 pairs and mixed definitions. Hong Kong and map values have not received a complete external official-source audit. Japan visitor arrivals differ from the overnight-tourist measure used for many other destinations. Geographic omissions and definition differences preclude an exhaustive regional ranking. These extensions are not part of the unified core figures.

## Integration verification

The unified notebook's code cells have been executed sequentially in a fresh namespace. All core values were reproduced from the 18 included raw Excel files. The package contains 14 generated figures and 17 result tables, along with the final proposal and corrected supplementary inputs.
