"""Only public market data is fetched; no personal data leaves the app."""
import os, json, datetime, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
from zoneinfo import ZoneInfo
OUT=Path(__file__).resolve().parents[1]/'rates.json'
rates=json.loads(OUT.read_text()).get('rates',{}) if OUT.exists() else {}
def get(url, headers=None):
    req=urllib.request.Request(url,headers={'User-Agent':'DengeFinans/1.0',**(headers or {})})
    with urllib.request.urlopen(req,timeout=25) as r:return r.read()
def put(unit, value, date, source):
    value=float(value)
    if value>0 and (unit not in rates or date>=rates[unit]['date']):
        rates[unit]={'value':round(value,4),'date':date,'source':source}
try:
    root=ET.fromstring(get('https://www.tcmb.gov.tr/kurlar/today.xml'))
    date=datetime.datetime.strptime(root.attrib['Tarih'],'%d.%m.%Y').date().isoformat()
    for c in root.findall('Currency'):
        u=c.get('CurrencyCode')
        if u in ('USD','EUR','GBP','CHF'):
            put(u,float(c.findtext('ForexSelling'))/float(c.findtext('Unit')),date,'TCMB döviz satış')
    print('TCMB FX updated')
except Exception as e:print('TCMB FX unavailable:',type(e).__name__)
key=os.environ.get('EVDS_API_KEY','').strip()
if key:
    try:
        today=datetime.datetime.now(ZoneInfo('Europe/Istanbul')).date()
        start=today-datetime.timedelta(days=180)
        url='https://evds3.tcmb.gov.tr/igmevdsmis-dis/series=TP.MK.KUL.YTL-TP.MK.CUM.YTL&startDate='+start.strftime('%d-%m-%Y')+'&endDate='+today.strftime('%d-%m-%Y')+'&type=json'
        data=json.loads(get(url,{'key':key}))
        for row in data['items']:
            raw=row.get('Tarih','')
            try:date=datetime.datetime.strptime(raw,'%d-%m-%Y').date().isoformat()
            except ValueError:
                try:date=datetime.datetime.strptime(raw,'%Y-%m').date().isoformat()
                except ValueError:continue
            for u,series in [('GOLD','TP_MK_KUL_YTL'),('ATA','TP_MK_CUM_YTL')]:
                try:put(u,row[series],date,'TCMB EVDS / kuyumcular odası')
                except (ValueError,TypeError,KeyError):pass
        # Approximate intrinsic gold value, no jewellery labour or premium.
        if 'GOLD' in rates:
            g=rates['GOLD']
            for u,mass in [('BILEZIK',22/24),('CEDIT',1.754*22/24),('HALF',3.508*22/24),('FULL',7.016*22/24)]:
                put(u,g['value']*mass,g['date'],'EVDS gram altından yaklaşık saf altın değeri')
        print('EVDS gold processed')
    except Exception as e:print('EVDS gold unavailable:',type(e).__name__)
else:print('EVDS_API_KEY not configured; gold manual or previously cached.')
OUT.write_text(json.dumps({'rates':rates},ensure_ascii=False,indent=2)+'\n')
