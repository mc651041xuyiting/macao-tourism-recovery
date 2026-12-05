"""Reproduce the descriptive analysis from the independently extracted DSEC panel."""
from pathlib import Path
import sys,os,json,calendar,hashlib
ROOT=Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()
# Optional local dependencies; use the active environment's packages first.
if (ROOT/'libs').exists():sys.path.append(str(ROOT/'libs'))
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'mpl-cache'))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

DATA=ROOT/'data';TABLE=ROOT/'tables';FIG=ROOT/'figures'
for folder in [DATA,TABLE,FIG]:folder.mkdir(parents=True,exist_ok=True)
SOURCE=DATA/'monthly_panel_independent.csv'
p=pd.read_csv(SOURCE).sort_values(['year','month']).reset_index(drop=True)
COUNTS=['arrivals','same_day','overnight','guests'];METRICS=COUNTS+['occupancy_pct']
LABEL={'arrivals':'Total visitor arrivals','same_day':'Same-day visitors','overnight':'Overnight visitors','guests':'Hotel guest registrations','occupancy_pct':'Guest-room occupancy'}
COL={'baseline':'#526b8e','recovery':'#cb6439','disruption':'#999999'}
MON=list(calendar.month_abbr)[1:]
p['date']=pd.to_datetime(dict(year=p.year,month=p.month,day=1))
p['days']=p.date.dt.days_in_month
p['period']=np.select([p.year.between(2017,2019),p.year.between(2020,2022)],['baseline','disruption'],default='recovery')
assert len(p)==108 and not p[['year','month']].duplicated().any()
assert p[METRICS].notna().all().all()
assert (p.same_day+p.overnight-p.arrivals).abs().max()==0
assert p.occupancy_pct.between(0,100).all()
assert (p.groupby('year').size()==12).all()
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':140,'savefig.dpi':180})
def savefig(fig,name,note=''):
 fig.text(.015,.012,'Source: DSEC annual statistical tables, editions 2017–2025. '+note,fontsize=7,color='#555555',ha='left')
 fig.savefig(FIG/name,bbox_inches='tight',facecolor='white');plt.close(fig)
def out(df,name,index=False):df.to_csv(TABLE/name,index=index,encoding='utf-8-sig')
baseline=p[p.period=='baseline'];recovery=p[p.period=='recovery']
bs=baseline.groupby('month')[METRICS].agg(['mean','min','max','count'])
rs=recovery.groupby('month')[METRICS].agg(['mean','min','max','count'])
rows=[]
for metric in METRICS:
 for m in range(1,13):
  b=bs.loc[m,(metric,'mean')];r=rs.loc[m,(metric,'mean')]
  rows.append(dict(metric=metric,month=m,baseline_mean=b,recovery_mean=r,difference=r-b,percent_change=(100*(r/b-1) if metric in COUNTS else np.nan),baseline_n=3,recovery_n=3,baseline_min=bs.loc[m,(metric,'min')],baseline_max=bs.loc[m,(metric,'max')],recovery_min=rs.loc[m,(metric,'min')],recovery_max=rs.loc[m,(metric,'max')]))
monthly=pd.DataFrame(rows);out(monthly,'01_same_month_comparison.csv')
annual=p.groupby('year')[COUNTS].sum()
annual['same_day_share_pct']=100*annual.same_day/annual.arrivals
annual['monthly_occupancy_mean_pct']=p.groupby('year').occupancy_pct.mean()
out(annual,'02_annual_counts_and_composition.csv',True)
period_rows=[]
for metric in COUNTS:
 b=annual.loc[2017:2019,metric].mean();r=annual.loc[2023:2025,metric].mean()
 period_rows.append(dict(metric=metric,baseline_mean_annual=b,recovery_mean_annual=r,change_pct=100*(r/b-1),recovery_2023_pct=100*(annual.loc[2023,metric]/b-1),recovery_2024_pct=100*(annual.loc[2024,metric]/b-1),recovery_2025_pct=100*(annual.loc[2025,metric]/b-1)))
period=pd.DataFrame(period_rows);out(period,'03_period_scale_summary.csv')
composition=p.groupby('period')[['arrivals','same_day','overnight']].sum()
composition['same_day_share_pct']=100*composition.same_day/composition.arrivals
out(composition,'04_period_composition.csv',True)
for metric in COUNTS:
 p[metric+'_share_pct']=100*p[metric]/p.groupby('year')[metric].transform('sum')
 assert np.allclose(p.groupby('year')[metric+'_share_pct'].sum(),100)
profiles=p[p.period!='disruption'].groupby(['period','month'])[[k+'_share_pct' for k in COUNTS]].mean()
out(profiles,'05_equal_year_monthly_share_profiles.csv',True)
profile_summary=[]
for metric in COUNTS:
 b=profiles.loc['baseline',metric+'_share_pct'];r=profiles.loc['recovery',metric+'_share_pct'];diff=r-b
 profile_summary.append(dict(metric=metric,baseline_peak=int(b.idxmax()),recovery_peak=int(r.idxmax()),baseline_trough=int(b.idxmin()),recovery_trough=int(r.idxmin()),baseline_range_pp=b.max()-b.min(),recovery_range_pp=r.max()-r.min(),largest_gain_month=int(diff.idxmax()),largest_gain_pp=diff.max(),largest_loss_month=int(diff.idxmin()),largest_loss_pp=diff.min(),profile_pearson=b.corr(r)))
out(pd.DataFrame(profile_summary),'06_monthly_profile_summary.csv')
# Year-specific recovery against the three-year calendar-month baseline.
base=baseline.groupby('month')[METRICS].mean()
for metric in COUNTS:p[metric+'_index']=100*p[metric]/p.month.map(base[metric])
p['occupancy_gap_pp']=p.occupancy_pct-p.month.map(base.occupancy_pct)
out(p,'07_monthly_analysis_panel.csv')
# Benchmark and month-length sensitivity, with no hypothesis-test claims.
sens=[]
for metric in METRICS:
 b19=p[p.year==2019].set_index('month')[metric]
 for m in range(1,13):
  r=rs.loc[m,(metric,'mean')];b=bs.loc[m,(metric,'mean')]
  effect=r-b if metric=='occupancy_pct' else 100*(r/b-1)
  alt=r-b19.loc[m] if metric=='occupancy_pct' else 100*(r/b19.loc[m]-1)
  daily=np.nan
  if metric in COUNTS:
   bd=(baseline.loc[baseline.month==m,metric]/baseline.loc[baseline.month==m,'days']).mean();rd=(recovery.loc[recovery.month==m,metric]/recovery.loc[recovery.month==m,'days']).mean();daily=100*(rd/bd-1)
  sens.append(dict(metric=metric,month=m,primary_effect=effect,baseline_2019_effect=alt,direction_changes=bool(np.sign(effect)!=np.sign(alt)),daily_count_effect_pct=daily))
out(pd.DataFrame(sens),'08_baseline_and_day_count_sensitivity.csv')
jf=[]
for metric in COUNTS:
 a=p[p.month<=2].groupby('year')[metric].sum();b=a.loc[2017:2019].mean();r=a.loc[2023:2025].mean()
 jf.append(dict(metric=metric,baseline_janfeb=b,recovery_janfeb=r,change_pct=100*(r/b-1)))
out(pd.DataFrame(jf),'09_january_february_check.csv')
# Raw counts and deviations around each recovery calendar month's three-year mean.
r=p[p.period=='recovery'].copy();cor=[]
for y,x in [('guests','arrivals'),('guests','overnight'),('occupancy_pct','arrivals'),('occupancy_pct','overnight')]:
 xd=r[x]-r.groupby('month')[x].transform('mean');yd=r[y]-r.groupby('month')[y].transform('mean')
 cor.append(dict(y=y,x=x,n=len(r),raw_pearson=r[x].corr(r[y]),raw_spearman=r[x].rank().corr(r[y].rank()),calendar_demeaned_pearson=xd.corr(yd),calendar_demeaned_spearman=xd.rank().corr(yd.rank())))
out(pd.DataFrame(cor),'10_exploratory_associations.csv')

# F1: full chronology.
fig,axs=plt.subplots(3,1,figsize=(11,9),sharex=True)
for metric,color in [('arrivals','#294f79'),('same_day','#d16a3f'),('overnight','#21806f')]:axs[0].plot(p.date,p[metric]/1e6,label=LABEL[metric],color=color,lw=1.5)
axs[0].set_ylabel('Million arrivals');axs[0].legend(ncol=3,fontsize=8,loc='upper left')
axs[1].plot(p.date,p.guests/1e6,color='#79558f');axs[1].set_ylabel('Million hotel guests')
axs[2].plot(p.date,p.occupancy_pct,color='#444444');axs[2].set_ylabel('Occupancy (%)');axs[2].set_ylim(0,100)
for ax in axs:
 ax.axvspan(pd.Timestamp('2020-01-01'),pd.Timestamp('2023-01-01'),color='#888888',alpha=.12);ax.axvspan(pd.Timestamp('2023-01-01'),pd.Timestamp('2026-01-01'),color=COL['recovery'],alpha=.06);ax.grid(alpha=.15)
axs[0].set_title('Macao tourism and accommodation, 2017–2025',loc='left',fontweight='bold');fig.tight_layout(rect=[0,.04,1,1]);savefig(fig,'01_full_monthly_trends.png','Shading: disruption 2020–2022; recovery 2023–2025.')

# F2: mean levels and observed annual range, not uncertainty intervals.
fig,axs=plt.subplots(3,2,figsize=(12,11));x=np.arange(1,13)
for ax,metric in zip(axs.flat,METRICS):
 scale=1e6 if metric in COUNTS else 1
 for frame,label,color in [(bs,'2017–2019',COL['baseline']),(rs,'2023–2025',COL['recovery'])]:
  ax.fill_between(x,frame[(metric,'min')].values/scale,frame[(metric,'max')].values/scale,color=color,alpha=.12)
  ax.plot(x,frame[(metric,'mean')].values/scale,'o-',color=color,lw=1.8,ms=3,label=label)
 ax.set_title(LABEL[metric]);ax.set_xticks(x,MON,rotation=45,fontsize=8);ax.set_ylabel('Million per month' if metric in COUNTS else 'Percent');ax.grid(alpha=.15)
axs.flat[0].legend(fontsize=8);axs.flat[-1].axis('off');axs.flat[-1].text(.03,.8,'Lines: same-month means of 3 years\nBands: observed min–max of those 3 years\nBands are not confidence intervals.\n\nCounts and occupancy use separate panels.\nRecovery-year variation is intentionally visible.',va='top',linespacing=1.8)
fig.suptitle('Period averages and variation between years',fontsize=14,fontweight='bold');fig.tight_layout(rect=[0,.04,1,.96]);savefig(fig,'02_same_month_means_and_ranges.png','Each month: n=3 per period; observed ranges, not confidence intervals.')

# F3: changes relative to period-month baseline.
fig,axs=plt.subplots(2,1,figsize=(11,7),sharex=True)
for metric,color in [('arrivals','#294f79'),('same_day','#d16a3f'),('overnight','#21806f'),('guests','#79558f')]:
 a=monthly[monthly.metric==metric];axs[0].plot(x,a.percent_change,'o-',label=LABEL[metric],color=color,ms=3)
axs[0].axhline(0,color='black',lw=.7);axs[0].set_ylabel('Count change (%)');axs[0].legend(fontsize=8,ncol=2)
a=monthly[monthly.metric=='occupancy_pct'];axs[1].bar(x,a.difference,color=np.where(a.difference>=0,'#21806f','#cb6439'));axs[1].axhline(0,color='black',lw=.7);axs[1].set_ylabel('Occupancy difference (pp)');axs[1].set_xticks(x,MON)
axs[0].set_title('2023–2025 same-month mean versus 2017–2019',loc='left',fontweight='bold');fig.tight_layout(rect=[0,.05,1,1]);savefig(fig,'03_same_month_changes.png','Count changes are ratios of means; occupancy changes are percentage points.')

# F4: monthly shares separate scale from within-year distribution.
fig,axs=plt.subplots(2,2,figsize=(11,7.5))
for ax,metric in zip(axs.flat,COUNTS):
 for phase,label,color in [('baseline','2017–2019',COL['baseline']),('recovery','2023–2025',COL['recovery'])]:
  ax.plot(x,profiles.loc[phase,metric+'_share_pct'],'o-',label=label,color=color,ms=3)
 ax.axhline(100/12,color='#999999',ls=':',lw=.8);ax.set_title(LABEL[metric]);ax.set_xticks(x,MON,rotation=45,fontsize=8);ax.set_ylabel('Share of annual count (%)');ax.grid(alpha=.15)
axs.flat[0].legend(fontsize=8);fig.suptitle('Monthly distribution with equal weight for each year',fontweight='bold');fig.tight_layout(rect=[0,.05,1,.95]);savefig(fig,'04_monthly_share_profiles.png','Each year is normalised to 100%; profiles are averages of 3 yearly distributions.')

# F5: yearly recovery versus mean annual baseline (different from mean monthly index).
fig,axs=plt.subplots(1,2,figsize=(11,5))
for metric,color in [('arrivals','#294f79'),('same_day','#d16a3f'),('overnight','#21806f'),('guests','#79558f')]:
 vals=100*annual.loc[2023:2025,metric]/annual.loc[2017:2019,metric].mean();axs[0].plot([2023,2024,2025],vals,'o-',label=LABEL[metric],color=color)
axs[0].axhline(100,color='#777777',lw=.8);axs[0].set_xticks([2023,2024,2025]);axs[0].set_ylabel('Annual count index');axs[0].set_title('Annual recovery versus 2017–2019 mean');axs[0].legend(fontsize=8)
years=annual.index;shares=annual.same_day_share_pct
axs[1].bar(years,shares,color='#d16a3f',label='Same-day');axs[1].bar(years,100-shares,bottom=shares,color='#21806f',label='Overnight');axs[1].set_ylim(0,100);axs[1].set_xticks(years,[str(y) for y in years],rotation=45);axs[1].set_ylabel('Share of annual arrivals (%)');axs[1].set_title('Visitor composition, including disruption');axs[1].legend(fontsize=8,ncol=2)
fig.tight_layout(rect=[0,.08,1,1]);savefig(fig,'05_yearly_recovery_and_composition.png','Annual indices use annual totals; composition uses ratios of annual sums.')

# F6: occupancy by year; no annual weighted rate inferred.
fig,axs=plt.subplots(2,1,figsize=(11,7))
mat=p.pivot(index='year',columns='month',values='occupancy_pct')
im=axs[0].imshow(mat.values,aspect='auto',cmap='YlGnBu',vmin=0,vmax=100);axs[0].set_yticks(range(9),mat.index);axs[0].set_xticks(range(12),MON);axs[0].set_title('Monthly occupancy (%) across all nine years',loc='left',fontweight='bold');fig.colorbar(im,ax=axs[0],label='Percent',pad=.02)
for year,color in [(2023,'#a7bacb'),(2024,'#6e8da6'),(2025,'#294f79')]:
 part=p[p.year==year];axs[1].plot(x,part.occupancy_gap_pp,'o-',label=str(year),color=color,ms=3)
axs[1].axhline(0,color='#777777',lw=.8);axs[1].set_xticks(x,MON);axs[1].set_ylabel('Occupancy gap (pp)');axs[1].set_title('Each recovery year versus 2017–2019 same-month mean');axs[1].legend(ncol=3,fontsize=8)
fig.tight_layout(rect=[0,.05,1,1]);savefig(fig,'06_occupancy_heatmap_and_yearly_gaps.png','Gaps use monthly baselines, not official annual occupancy rates.')

# F7: descriptive supplementary correlations on counts and demeaned counts.
fig,axs=plt.subplots(2,2,figsize=(10,8))
for j,metric in enumerate(['arrivals','overnight']):
 xx=r[metric]/1e6;yy=r.guests/1e6
 axs[0,j].scatter(xx,yy,c=r.year,cmap='viridis',s=28);axs[0,j].set_title('Raw monthly counts');axs[0,j].set_xlabel(LABEL[metric]+' (million)');axs[0,j].set_ylabel('Hotel guests (million)')
 xx=(r[metric]-r.groupby('month')[metric].transform('mean'))/1e6;yy=(r.guests-r.groupby('month').guests.transform('mean'))/1e6
 axs[1,j].scatter(xx,yy,c=r.year,cmap='viridis',s=28);axs[1,j].axhline(0,color='#bbb',lw=.7);axs[1,j].axvline(0,color='#bbb',lw=.7);axs[1,j].set_title('Within-calendar-month deviations');axs[1,j].set_xlabel(LABEL[metric]+' deviation (million)');axs[1,j].set_ylabel('Guest deviation (million)')
fig.suptitle('Exploratory associations during 2023–2025, n=36',fontweight='bold');fig.tight_layout(rect=[0,.05,1,.95]);savefig(fig,'07_supplementary_associations.png','Colours: 2023 purple, 2024 teal, 2025 yellow. Trends and serial dependence remain possible.')

# F8: keep the three disruption years visible individually.
fig,axs=plt.subplots(1,3,figsize=(12,4.5))
for year,color in [(2020,'#526b8e'),(2021,'#cb6439'),(2022,'#21806f')]:
 part=p[p.year==year]
 for ax,metric in zip(axs,['arrivals','guests','occupancy_pct']):
  ax.plot(x,part[metric]/(1e6 if metric!='occupancy_pct' else 1),'o-',color=color,label=str(year),ms=3)
for ax,metric in zip(axs,['arrivals','guests','occupancy_pct']):ax.set_title(LABEL[metric]);ax.set_xticks(x,MON,rotation=45,fontsize=7);ax.set_ylabel('Million per month' if metric!='occupancy_pct' else 'Percent')
axs[0].legend(fontsize=8);fig.suptitle('Disruption years retained separately',fontweight='bold');fig.tight_layout(rect=[0,.07,1,.94]);savefig(fig,'08_disruption_years.png','Changes in public accommodation availability affect interpretation of occupancy.')

summary={'data_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'months':len(p),'period_scale':period.to_dict('records'),'composition':composition.reset_index().to_dict('records'),'monthly_profile':profile_summary,'associations':cor,'occupancy_same_month_gaps_pp':monthly[monthly.metric=='occupancy_pct'][['month','difference']].to_dict('records'),'baseline_sign_changes':pd.DataFrame(sens).groupby('metric').direction_changes.sum().to_dict(),'january_february':jf,'annual':annual.reset_index().to_dict('records')}
(ROOT/'results_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')


# INTEGRATED RQ1 endpoint and annual recovery under both benchmarks
official_occ=pd.read_csv(DATA/'official_annual_occupancy_reference.csv').set_index('year')
out(official_occ,'11_official_annual_occupancy_reference.csv',True)
endpoint=[]
for metric in COUNTS:
 b=float(annual.loc[2019,metric]);v=float(annual.loc[2025,metric])
 endpoint.append(dict(metric=metric,baseline_year=2019,comparison_year=2025,baseline_value=b,comparison_value=v,absolute_change=v-b,change_pct=100*(v/b-1),unit='registrations' if metric=='guests' else 'visitor trips'))
b=float(official_occ.loc[2019,'official_annual_occupancy_pct']);v=float(official_occ.loc[2025,'official_annual_occupancy_pct'])
endpoint.append(dict(metric='occupancy_pct',baseline_year=2019,comparison_year=2025,baseline_value=b,comparison_value=v,absolute_change=v-b,change_pct=np.nan,unit='percentage points for change'))
endpoint=pd.DataFrame(endpoint);out(endpoint,'12_endpoint_2025_vs_2019_annual.csv')
endmonths=[];b19=p[p.year==2019].set_index('month');y25=p[p.year==2025].set_index('month')
for metric in METRICS:
 for m in range(1,13):
  b=b19.loc[m,metric];v=y25.loc[m,metric]
  endmonths.append(dict(metric=metric,month=m,value_2019=b,value_2025=v,difference=v-b,change_pct=100*(v/b-1) if metric in COUNTS else np.nan))
out(pd.DataFrame(endmonths),'13_endpoint_2025_vs_2019_monthly.csv')
yrrows=[]
for metric in COUNTS:
 for y in [2023,2024,2025]:yrrows.append(dict(year=y,metric=metric,index_2019=100*annual.loc[y,metric]/annual.loc[2019,metric],index_2017_2019_mean=100*annual.loc[y,metric]/annual.loc[2017:2019,metric].mean()))
out(pd.DataFrame(yrrows),'14_annual_recovery_both_benchmarks.csv')
fig,axs=plt.subplots(1,2,figsize=(11,4.7));labels=[LABEL[c] for c in COUNTS];vals=endpoint.iloc[:4].change_pct
axs[0].barh(labels,vals,color=['#294f79','#d16a3f','#21806f','#79558f']);axs[0].axvline(0,color='#555');axs[0].set_xlabel('Annual count change (%)');axs[0].set_title('2025 versus 2019')
for i,v in enumerate(vals):axs[0].text(v+(0.4 if v>=0 else -0.4),i,f'{v:+.2f}%',va='center',ha='left' if v>=0 else 'right',fontsize=9)
axs[0].set_xlim(-18,20);axs[1].bar(['2019','2025'],endpoint.iloc[-1][['baseline_value','comparison_value']].astype(float),color=['#526b8e','#cb6439']);axs[1].set_ylim(0,100);axs[1].set_ylabel('Official annual occupancy (%)');axs[1].set_title(f'Official annual occupancy gap {endpoint.iloc[-1].absolute_change:+.1f} pp')
fig.tight_layout(rect=[0,.07,1,1]);savefig(fig,'09_endpoint_annual_2025_vs_2019.png','Annual totals and official annual occupancy; this is the focused endpoint comparison.')
fig,axs=plt.subplots(3,2,figsize=(12,10));months=np.arange(1,13)
for ax,metric in zip(axs.flat,METRICS):
 for yr,col in [(2019,'#526b8e'),(2025,'#cb6439')]:
  a=p[p.year==yr];ax.plot(months,a[metric]/(1e6 if metric in COUNTS else 1),'o-',label=str(yr),color=col,ms=3)
 ax.set_title(LABEL[metric]);ax.set_xticks(months,MON,rotation=45,fontsize=8);ax.set_ylabel('Million per month' if metric in COUNTS else 'Percent')
axs.flat[0].legend();axs.flat[-1].axis('off');axs.flat[-1].text(.1,.7,'One observation per calendar month per year.\nUse period-mean figures alongside this endpoint.',linespacing=1.8)
fig.tight_layout(rect=[0,.04,1,1]);savefig(fig,'10_endpoint_monthly_2025_vs_2019.png','Matched calendar months; no uncertainty band is inferred from two years.')
fig,axs=plt.subplots(1,2,figsize=(11,5))
for ax,key,title in zip(axs,['index_2017_2019_mean','index_2019'],['2017–2019 annual mean = 100','2019 annual total = 100']):
 for metric,col in [('arrivals','#294f79'),('same_day','#d16a3f'),('overnight','#21806f'),('guests','#79558f')]:
  a=pd.DataFrame(yrrows);a=a[a.metric==metric];ax.plot(a.year,a[key],'o-',label=LABEL[metric],color=col)
 ax.axhline(100,color='#888');ax.set_xticks([2023,2024,2025]);ax.set_ylabel('Annual count index');ax.set_title(title)
axs[0].legend(fontsize=7);fig.tight_layout(rect=[0,.07,1,1]);savefig(fig,'11_yearly_recovery_two_benchmarks.png','Annual indices use ratios of annual totals, not means of monthly indices.')

# INTEGRATED RQ3 retain original arrivals occupancy associations across three periods
phasecorr=[];fig,axs=plt.subplots(1,3,figsize=(12,4.8),sharex=True,sharey=True)
for ax,(phase,label,col) in zip(axs,[('baseline','2017–2019','#526b8e'),('disruption','2020–2022','#888888'),('recovery','2023–2025','#cb6439')]):
 a=p[p.period==phase];pear=a.arrivals.corr(a.occupancy_pct);spear=a.arrivals.rank().corr(a.occupancy_pct.rank())
 phasecorr.append(dict(period=phase,n=len(a),pearson=pear,spearman=spear,x='monthly visitor arrivals',y='monthly occupancy percent'))
 ax.scatter(a.arrivals/1e6,a.occupancy_pct,color=col,s=24,alpha=.8);ax.set_title(f'{label}\nn={len(a)}, Pearson={pear:.2f}, Spearman={spear:.2f}',fontsize=10);ax.set_xlabel('Monthly arrivals (million)');ax.set_ylim(0,100)
axs[0].set_ylabel('Monthly occupancy (%)');fig.tight_layout(rect=[0,.08,1,1]);savefig(fig,'12_arrivals_occupancy_three_periods.png','Core RQ3: period-specific raw monthly associations; trends and serial dependence remain.')
out(pd.DataFrame(phasecorr),'15_arrivals_occupancy_three_periods.csv')

# INTEGRATED annual accommodation context and corrected quarterly MICE supplement
hotel=pd.read_csv(DATA/'hotel_annual_with_2017.csv');quarterly=pd.read_csv(DATA/'macao_quarterly_verified.csv')
assert len(hotel)==9 and len(quarterly)==36
fig,axs=plt.subplots(2,1,figsize=(10,6),sharex=True)
axs[0].plot(hotel.year,hotel.guest_rooms,'o-',color='#294f79');axs[0].set_ylabel('Rooms');axs[0].set_title('Annual guest-room figures from the indicator tables')
axs[1].plot(hotel.year,hotel.hotel_stay_nights,'o-',color='#79558f');axs[1].set_ylabel('Average hotel stay (nights)');axs[1].set_xticks(hotel.year)
fig.tight_layout(rect=[0,.08,1,1]);savefig(fig,'13_annual_accommodation_context.png','Annual source values, not monthly available room-night denominators. 2017 uses the 2018 reprint.')
supp=[]
for xx,yy in [('events','overnight'),('events','guests'),('events','arrivals'),('participants','overnight')]:
 a=quarterly[quarterly.year>=2023];supp.append(dict(x=xx,y=yy,n=len(a),spearman=a[xx].rank().corr(a[yy].rank())))
out(pd.DataFrame(supp),'16_corrected_mice_supplementary_associations.csv')
fig,axs=plt.subplots(2,1,figsize=(11,6),sharex=True);dt=pd.to_datetime(dict(year=quarterly.year,month=quarterly.quarter*3,day=1))
axs[0].plot(dt,quarterly.events,'o-',color='#294f79',ms=3);axs[0].set_ylabel('Events per quarter');axs[0].set_title('Supplementary MICE series corrected from overall statistical tables')
axs[1].plot(dt,quarterly.participants/1e6,'o-',color='#21806f',ms=3);axs[1].set_ylabel('Participants and attendees\n(million registrations)')
fig.tight_layout(rect=[0,.09,1,1]);savefig(fig,'14_corrected_mice_quarterly.png','MICE is not a concert series. Counts include participants/attendees, not just visiting tourists.')
out(hotel,'17_annual_accommodation_context.csv')
summary.update(endpoint=endpoint.to_dict('records'),three_period_associations=phasecorr,mice_supplement=supp)
(ROOT/'results_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print('Complete: 108 months, 14 figures, 17 result tables. Main period benchmark retained; 2025/2019 endpoint added.')
print(endpoint[['metric','baseline_value','comparison_value','change_pct','absolute_change']].to_string(index=False))
print(pd.DataFrame(phasecorr).to_string(index=False))
