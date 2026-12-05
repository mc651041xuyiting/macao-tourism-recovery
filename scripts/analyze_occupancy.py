from pathlib import Path

import pandas as pd
import statsmodels.formula.api as smf

root = Path(__file__).resolve().parents[1]
panel = pd.read_csv(root / 'data/monthly_panel_independent.csv').sort_values(['year', 'month'])
assert len(panel) == 108 and not panel.duplicated(['year', 'month']).any()
assert pd.PeriodIndex.from_fields(year=panel.year, month=panel.month, freq='M').equals(
    pd.period_range('2017-01', '2025-12', freq='M')
)
panel['period'] = pd.cut(panel.year, [2016, 2019, 2022, 2025], labels=['baseline', 'disruption', 'recovery'])
panel['overnight_m'] = panel.overnight / 1e6
panel['same_day_m'] = panel.same_day / 1e6
base = 'occupancy_pct ~ overnight_m + same_day_m + C(period)'
rows = []
for name, formula in [('phase', base), ('phase_and_month', base + ' + C(month)')]:
    model = smf.ols(formula, data=panel, missing='raise')
    for lags in (3, 6, 12):
        fit = model.fit(cov_type='HAC', cov_kwds={'maxlags': lags, 'use_correction': True}, use_t=True)
        for term in ['overnight_m', 'same_day_m']:
            low, high = fit.conf_int().loc[term]
            rows.append(dict(model=name, hac_lags=lags, term=term, coefficient_pp=fit.params[term],
                             ci_low=low, ci_high=high, n=int(fit.nobs), adjusted_r2=fit.rsquared_adj))
result = pd.DataFrame(rows)
result.to_csv(root / 'tables/18_occupancy_regression.csv', index=False)
print(result.round(3).to_string(index=False))
print('Visitor type correlation:', panel[['overnight_m', 'same_day_m']].corr().iloc[0,1])
