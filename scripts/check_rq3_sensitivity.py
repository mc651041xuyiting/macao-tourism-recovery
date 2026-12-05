from pathlib import Path
import pandas as pd
import statsmodels.formula.api as smf

root = Path(__file__).resolve().parents[1]
panel = pd.read_csv(root / 'data/monthly_panel_independent.csv').sort_values(['year', 'month']).reset_index(drop=True)
panel['period'] = pd.cut(panel.year, [2016, 2019, 2022, 2025], labels=['baseline', 'disruption', 'recovery'])
for name in ('overnight', 'same_day'):
    panel[name + '_100k'] = panel[name] / 100_000
base = 'occupancy_pct ~ overnight_100k + same_day_100k + C(month)'
specs = [
    ('main', panel, base + ' + C(period)'),
    ('year_fixed_effects', panel, base + ' + C(year)'),
    ('recovery_only', panel[panel.period == 'recovery'], base),
]
rows = []
for name, sample, formula in specs:
    fit = smf.ols(formula, data=sample, missing='raise').fit(
        cov_type='HAC', cov_kwds={'maxlags': 6, 'use_correction': True}, use_t=True)
    for term in ('overnight_100k', 'same_day_100k'):
        low, high = fit.conf_int().loc[term]
        rows.append([name, term, int(fit.nobs), fit.params[term], low, high])
result = pd.DataFrame(rows, columns=['model','term','n','coefficient_pp','ci_low','ci_high'])
result.to_csv(root / 'tables/19_rq3_sensitivity.csv', index=False)
print(result.round(2).to_string(index=False))

