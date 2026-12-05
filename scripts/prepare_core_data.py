from pathlib import Path
import sys,re,json
sys.path.insert(0,str(Path(__file__).parent/'libs'))
import pandas as pd
root=Path(__file__).resolve().parent.parent/'data';rows=[];summaries=[];notes=[]
def num(v):
 if pd.isna(v):return None
 try:return float(v)
 except:
  m=re.fullmatch(r'\s*([\d, .-]+)\s*[rR]?\s*',str(v))
  return float(m[1].replace(',','').replace(' ','')) if m else None
def year(v):
 m=re.fullmatch(r'(20\d{2})(?:\.0)?\s*[rR]?',str(v).strip())
 return int(m[1]) if m else None
for f in sorted((root.parent/'raw/core').glob('*.xls*')):
 edition=int(f.name[:4]);book=pd.ExcelFile(f, engine={".xls": "xlrd", ".xlsx": "openpyxl"}[f.suffix.lower()])
 for sn in book.sheet_names:
  if not sn.isdigit():continue
  v=book.parse(sn,header=None)
  title=' '.join(str(x) for x in v.iloc[:3,:3].values.flatten() if pd.notna(x)).replace('\n',' ')
  upper=title.upper();metric=None
  if 'MONTHLY VISITOR ARRIVALS BY ISSUING' in upper:metric='arrivals'
  elif 'MONTHLY SAME-DAY VISITORS' in upper:metric='same_day'
  elif 'MONTHLY OVERNIGHT VISITORS' in upper:metric='overnight'
  elif 'MONTHLY GUESTS OF' in upper and 'CLASSIFICATION' in upper:metric='guests'
  elif 'AVERAGE MONTHLY OCCUPANCY RATE' in upper:metric='occupancy_pct'
  if metric is None:continue
  months={};header=None
  for i,row in v.head(12).iterrows():
   mm={int(m[1]):j for j,x in row.items() if isinstance(x,str) and (m:=re.match(r'^\s*(\d{1,2})月',x))}
   if len(mm)==12:months=mm;header=i;break
  if not months:notes.append([f.name,sn,'no month header']);continue
  yrcol=None;total_start=None
  for i in range(header+1,min(len(v),header+10)):
   for j in range(min(months.values())):
    if year(v.iat[i,j])==edition:yrcol=j;total_start=i;break
   if yrcol is not None:break
  if yrcol is None:notes.append([f.name,sn,'no edition row']);continue
  for i in [total_start,total_start+1]:
   y=year(v.iat[i,yrcol])
   if y is None or y<2017 or y>2025:continue
   annual_candidates=[(j,num(v.iat[i,j])) for j in range(yrcol+1,min(months.values())) if num(v.iat[i,j]) is not None]
   annual=annual_candidates[0][1] if annual_candidates else None
   vals=[]
   for m,j in sorted(months.items()):
    value=num(v.iat[i,j]);vals.append(value)
    rows.append(dict(year=y,month=m,metric=metric,value=value,edition=edition,file=f.name,sheet=sn,row=i+1,column=j+1,annual_published=annual))
   summaries.append(dict(year=y,metric=metric,edition=edition,file=f.name,sheet=sn,annual_published=annual,monthly_sum=sum(vals) if all(x is not None for x in vals) else None))
  for i,row in v.iterrows():
   for x in row:
    if isinstance(x,str) and any(t in x.lower() for t in ['medical','resident','8/2021','revision','revised','definition','available guest rooms']):notes.append([f.name,sn,x])
a=pd.DataFrame(rows);a.to_csv(root/'all_source_versions.csv',index=False,encoding='utf-8-sig')
selected=a.sort_values('edition').drop_duplicates(['year','month','metric'],keep='last')
selected.to_csv(root/'selected_provenance.csv',index=False,encoding='utf-8-sig')
panel=selected.pivot(index=['year','month'],columns='metric',values='value').reset_index()
panel['arrivals_identity_gap']=panel.same_day+panel.overnight-panel.arrivals
panel.to_csv(root/'monthly_panel_independent.csv',index=False,encoding='utf-8-sig')
annual=pd.DataFrame(summaries);annual.loc[annual.metric.eq('occupancy_pct'),'monthly_sum']=float('nan');annual['sum_minus_published']=annual.monthly_sum-annual.annual_published
annual.to_csv(root/'annual_source_checks.csv',index=False,encoding='utf-8-sig')
(root/'table_notes.json').write_text(json.dumps(notes,ensure_ascii=False,indent=2),encoding='utf-8')
print('panel',panel.shape,'nulls',panel.isna().sum().to_dict(),'identity max',panel.arrivals_identity_gap.abs().max())
print(annual[annual.year.eq(2019)].to_string(index=False))
print(panel.groupby('year')[['arrivals','same_day','overnight','guests']].sum().to_string())
print('issues', [n for n in notes if len(n)==3 and n[2] in ['no month header','no edition row']])

