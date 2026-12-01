"""Download authentic public climate data and prepare ClimateLens web datasets.

City weather is Open-Meteo ERA5-Land daily reanalysis at the listed coordinates.
NASA global anomalies are monthly/annual LOTI departures from 1951–1980.
"""
from pathlib import Path
import json, time
import pandas as pd
import numpy as np
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data' / 'raw'
OUT = ROOT / 'public' / 'data'
RAW.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
START, END = '1995-01-01', '2024-12-31'
CITIES = [
 {'city':'Bengaluru','lat':12.9716,'lon':77.5946},
 {'city':'Mumbai','lat':19.0760,'lon':72.8777},
 {'city':'Delhi','lat':28.6139,'lon':77.2090},
 {'city':'Chennai','lat':13.0827,'lon':80.2707},
 {'city':'Hyderabad','lat':17.3850,'lon':78.4867},
 {'city':'Kolkata','lat':22.5726,'lon':88.3639},
]
API='https://archive-api.open-meteo.com/v1/archive'
NASA='https://data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.csv'

# Keep the original NASA download alongside source metadata.
nasa_path=RAW/'nasa_gistemp_global_monthly.csv'
if not nasa_path.exists():
    response=requests.get(NASA, timeout=90); response.raise_for_status(); nasa_path.write_bytes(response.content)
# This NASA table is comma-separated, with a title row before its header.
global_raw=pd.read_csv(nasa_path, skiprows=1, na_values=['***'])
global_raw=global_raw.rename(columns={'Year':'year','J-D':'annual_anomaly_c'})
monthly_cols=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
global_monthly=global_raw.melt(id_vars=['year'], value_vars=monthly_cols, var_name='month_name', value_name='anomaly_c')
month_num={m:i+1 for i,m in enumerate(monthly_cols)}
global_monthly['month']=global_monthly.month_name.map(month_num)
global_monthly=global_monthly.dropna(subset=['anomaly_c'])
global_annual=global_raw[['year','annual_anomaly_c']].dropna()
global_annual=global_annual[global_annual.annual_anomaly_c.astype(str).str.strip().ne('***')]
global_annual['annual_anomaly_c']=pd.to_numeric(global_annual.annual_anomaly_c, errors='coerce')
global_annual=global_annual.dropna().astype({'year':int})

frames=[]
for city in CITIES:
    raw_path=RAW/(city['city'].lower()+'_open_meteo_era5_land_daily.csv')
    if not raw_path.exists():
        params={'latitude':city['lat'],'longitude':city['lon'],'start_date':START,'end_date':END,
                'daily':'temperature_2m_mean,temperature_2m_max,temperature_2m_min,precipitation_sum',
                'timezone':'Asia/Kolkata','temperature_unit':'celsius','precipitation_unit':'mm'}
        for attempt in range(5):
            response=requests.get(API, params=params, timeout=180)
            if response.status_code==429:
                wait=max(65, int(response.headers.get('Retry-After','65')))
                print(f"Open-Meteo request budget reached; retrying in {wait}s…", flush=True)
                time.sleep(wait)
                continue
            response.raise_for_status(); break
        else: raise RuntimeError(f"Open-Meteo remained rate-limited for {city['city']}")
        payload=response.json()
        frame=pd.DataFrame({'date':payload['daily']['time'],
           'temp_mean_c':payload['daily']['temperature_2m_mean'],
           'temp_max_c':payload['daily']['temperature_2m_max'],
           'temp_min_c':payload['daily']['temperature_2m_min'],
           'precipitation_mm':payload['daily']['precipitation_sum']})
        frame.to_csv(raw_path,index=False)
        time.sleep(0.2)
    else:
        frame=pd.read_csv(raw_path)
    frame['date']=pd.to_datetime(frame['date'])
    frame['city']=city['city']; frame['latitude']=city['lat']; frame['longitude']=city['lon']
    frames.append(frame)

daily=pd.concat(frames,ignore_index=True).sort_values(['city','date'])
# Data cleaning: standardize types, remove duplicate city-date keys, retain missing values.
daily=daily.drop_duplicates(['city','date'],keep='first')
cols=['temp_mean_c','temp_max_c','temp_min_c','precipitation_mm']
for col in cols: daily[col]=pd.to_numeric(daily[col],errors='coerce')
daily['year']=daily.date.dt.year; daily['month']=daily.date.dt.month
daily['season']=np.select([daily.month.isin([1,2]),daily.month.isin([3,4,5]),daily.month.isin([6,7,8,9])],
    ['Winter','Pre-monsoon','Southwest monsoon'],default='Post-monsoon')
daily['hot_day']=daily.temp_max_c>35
daily['heavy_precip_day']=daily.precipitation_mm>=20
daily['dry_day']=daily.precipitation_mm<1
annual=(daily.groupby(['city','year'],as_index=False).agg(
    temp_mean_c=('temp_mean_c','mean'),temp_max_c=('temp_max_c','max'),temp_min_c=('temp_min_c','min'),
    precipitation_mm=('precipitation_mm','sum'),hot_days=('hot_day','sum'),heavy_precip_days=('heavy_precip_day','sum'),
    dry_days=('dry_day','sum'),records=('date','count'),temp_std_c=('temp_mean_c','std'),max_daily_precip_mm=('precipitation_mm','max')))
# Longest within-year run of dry days (daily precipitation < 1 mm).
longest=[]
for (name, yr), group in daily.groupby(['city','year']):
    run=best=0
    for dry in group.sort_values('date').dry_day:
        run=run+1 if dry else 0
        best=max(best,run)
    longest.append({'city':name,'year':int(yr),'consecutive_dry_days':best})
annual=annual.merge(pd.DataFrame(longest),on=['city','year'],how='left')
monthly=(daily.groupby(['city','year','month'],as_index=False).agg(
    temp_mean_c=('temp_mean_c','mean'),temp_max_c=('temp_max_c','max'),temp_min_c=('temp_min_c','min'),
    precipitation_mm=('precipitation_mm','sum'),hot_days=('hot_day','sum'),heavy_precip_days=('heavy_precip_day','sum')))
seasonal=(daily.groupby(['city','year','season'],as_index=False).agg(
    temp_mean_c=('temp_mean_c','mean'),precipitation_mm=('precipitation_mm','sum'),hot_days=('hot_day','sum')))

# Per-city metrics and trends are calculated on available annual summaries.
stats=[]
for city in CITIES:
    d=annual[annual.city.eq(city['city'])].sort_values('year')
    valid=d.dropna(subset=['temp_mean_c','precipitation_mm'])
    if len(valid):
        baseline=valid[valid.year.between(1995,2004)]
        recent=valid[valid.year.between(2015,2024)]
        x=valid.year.to_numpy(dtype=float); y=valid.temp_mean_c.to_numpy(dtype=float)
        slope=float(np.polyfit(x,y,1)[0]*10) if len(valid)>1 else None
        stats.append({'city':city['city'],'lat':city['lat'],'lon':city['lon'],'years':len(valid),
          'temp_mean_c':float(valid.temp_mean_c.mean()),'temp_median_c':float(valid.temp_mean_c.median()),
          'temp_std_c':float(valid.temp_mean_c.std()),'temp_min_c':float(valid.temp_min_c.min()),'temp_max_c':float(valid.temp_max_c.max()),
          'rain_mean_annual_mm':float(valid.precipitation_mm.mean()),'rain_min_annual_mm':float(valid.precipitation_mm.min()),
          'rain_max_annual_mm':float(valid.precipitation_mm.max()),'rain_std_annual_mm':float(valid.precipitation_mm.std()),
          'max_daily_precip_mm':float(valid.max_daily_precip_mm.max()),
          'max_consecutive_dry_days':int(valid.consecutive_dry_days.max()),
          'hot_days_total':int(valid.hot_days.sum()),'hot_days_mean_annual':float(valid.hot_days.mean()),
          'warming_trend_c_decade':slope,
          'temperature_change_1995_2004_to_2015_2024_c':float(recent.temp_mean_c.mean()-baseline.temp_mean_c.mean()) if len(recent) and len(baseline) else None,
          'rainfall_change_1995_2004_to_2015_2024_pct':float((recent.precipitation_mm.mean()/baseline.precipitation_mm.mean()-1)*100) if len(recent) and len(baseline) and baseline.precipitation_mm.mean()!=0 else None})

# Build data-informed findings without claiming individual event attribution.
findings=[]
if stats:
    warm=max(stats,key=lambda x:x['warming_trend_c_decade'])
    findings.append({'title':'Strongest city trend','value':warm['city'],'detail':f"Annual mean temperature trend: {warm['warming_trend_c_decade']:.2f} °C per decade over available years."})
    hot=max(stats,key=lambda x:x['hot_days_mean_annual'])
    findings.append({'title':'Most hot days','value':hot['city'],'detail':f"Average {hot['hot_days_mean_annual']:.1f} days per year above the selected 35 °C daily-maximum threshold."})
    wet=max(stats,key=lambda x:x['rain_std_annual_mm'])
    findings.append({'title':'Largest rainfall variability','value':wet['city'],'detail':f"Annual precipitation standard deviation: {wet['rain_std_annual_mm']:.0f} mm."})
    change=max(stats,key=lambda x:x['temperature_change_1995_2004_to_2015_2024_c'] if x['temperature_change_1995_2004_to_2015_2024_c'] is not None else -1e9)
    findings.append({'title':'Largest period-to-period warming','value':change['city'],'detail':f"Difference between 1995–2004 and 2015–2024 annual means: {change['temperature_change_1995_2004_to_2015_2024_c']:.2f} °C."})
    rainchange=max(stats,key=lambda x:x['rainfall_change_1995_2004_to_2015_2024_pct'] if x['rainfall_change_1995_2004_to_2015_2024_pct'] is not None else -1e9)
    findings.append({'title':'Largest rainfall change','value':rainchange['city'],'detail':f"Annual precipitation mean changed {rainchange['rainfall_change_1995_2004_to_2015_2024_pct']:+.1f}% between 1995–2004 and 2015–2024."})
    highest=max(stats,key=lambda x:x['max_consecutive_dry_days'])
    findings.append({'title':'Longest dry spell','value':highest['city'],'detail':f"Longest within-year run below 1 mm/day was {highest['max_consecutive_dry_days']} consecutive days."})
latest=global_annual.sort_values('year').iloc[-1]

# JSON helper: convert pandas/numpy scalar types and preserve nulls for missing observations.
def save(name, data):
    (OUT/name).write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':')),encoding='utf-8')

daily_export=daily.copy(); daily_export['date']=daily_export.date.dt.strftime('%Y-%m-%d')
save('daily_weather.json',daily_export.replace({np.nan:None}).to_dict(orient='records'))
save('annual_weather.json',annual.replace({np.nan:None}).to_dict(orient='records'))
save('monthly_weather.json',monthly.replace({np.nan:None}).to_dict(orient='records'))
save('seasonal_weather.json',seasonal.replace({np.nan:None}).to_dict(orient='records'))
save('global_temperature.json',{'monthly':global_monthly.replace({np.nan:None}).to_dict(orient='records'),
    'annual':global_annual.to_dict(orient='records')})
meta={'cities':CITIES,'start_date':START,'end_date':END,'daily_record_count':int(len(daily)),
      'unique_dates_per_city':{c['city']:int(daily[daily.city.eq(c['city'])].date.nunique()) for c in CITIES},
      'latest_global_complete_year':int(latest.year),'latest_global_anomaly_c':float(latest.annual_anomaly_c),
      'reference_period':'1951–1980 (NASA GISTEMP LOTI)','weather_product':'ERA5-Land daily reanalysis (grid point nearest city coordinates)',
      'hot_day_threshold_c':35,'heavy_precipitation_threshold_mm':20,'dry_day_threshold_mm':1,
      'city_stats':stats,'findings':findings}
save('metadata.json',meta)
print(f"Processed {len(daily):,} daily rows; {len(annual):,} city-years; {len(monthly):,} city-months.")
print(f"NASA latest complete year in source: {int(latest.year)} = {float(latest.annual_anomaly_c):.2f} °C anomaly.")
print(json.dumps(stats,indent=2))
