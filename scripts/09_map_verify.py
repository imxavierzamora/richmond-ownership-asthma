import asyncio, re, json
import pandas as pd
from playwright.async_api import async_playwright
SRC="/mnt/user-data/uploads/Own vs Rent/output"
acs=pd.read_csv(f"{SRC}/acs_context_zcta_2024.csv"); acs['GEOID']=acs.GEOID.astype(str)
tab=pd.read_csv(f"{SRC}/asthma_zip_table.csv"); tab['zip']=tab.zip.astype(int).astype(str)
exp={}
def put(layer,z,v): exp[(layer,z)]=v
for _,r in acs.iterrows():
    z=r.GEOID
    put('income',z,"$250,001+" if r.med_incomeE==250001 else "$"+f"{round(r.med_incomeE):,}")
    for lay,col in [('poverty','poverty_pct'),('renter','renter_pct'),('pre1960','pre1960_pct'),('uninsured','uninsured_pct')]:
        put(lay,z,f"{r[col]:.1f}%")
for _,r in tab.iterrows():
    z=r.zip
    put('nonocc',z,f"{r.sf_nonocc_looking_pct:.1f}%"); put('ho',z,f"{r.sf_homeowner_exemption_pct:.1f}%"); put('inring',z,f"{r.pct_res_parcels_in_3mi:.1f}%")
import numpy as np
x=pd.read_excel("/mnt/user-data/uploads/Own vs Rent/asthma-ed-visit-rates-by-zip-code-and-age-groups-2013-present.csv",engine="xlrd")
x=x[(x.Age_Group=='Child')&(x.County=='Contra Costa')&(x.Year.between(2013,2022))]
for z,g in x.groupby('Zip_Code'):
    for p in ['2013-2015','2016-2019','2020-2022']:
        y0,y1=map(int,p.split('-')); rows=g[g.Year.between(y0,y1)]
        if len(rows): put('asthma|'+p,str(int(z)),f"{float(np.round(rows.Age_Adjusted_Rate_of_Asthma_ED_V.mean(),1)):.1f}")
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1366,'height':900})
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file:///tmp/claude-0/s/729065179344/scratchpad/build/index.html')
        bad=0; checked=0; nodata_ok=0
        zips=await pg.evaluate("Object.keys(window.__app.D.zips)")
        combos=[('asthma','2013-2015'),('asthma','2016-2019'),('asthma','2020-2022')]+[(l,None) for l in ['income','poverty','renter','pre1960','uninsured','nonocc','ho','inring']]
        for lay,per in combos:
            await pg.click(f'input[name=layer][value="{lay}"]',force=True)
            if per: await pg.click(f'input[name=period][value="{per}"]',force=True)
            labs=await pg.evaluate("Object.fromEntries([...document.querySelectorAll('path.zip')].map(p=>[p.dataset.zip,p.getAttribute('aria-label')]))")
            fills=await pg.evaluate("Object.fromEntries([...document.querySelectorAll('path.zip')].map(p=>[p.dataset.zip,p.getAttribute('fill')]))")
            key=lay if not per else f'{lay}|{per}'
            for z in zips:
                m=re.search(r': (.*)$',labs[z]); got=m.group(1)
                e=exp.get((key,z))
                if e is None:
                    if got=='no data' and fills[z]=='url(#hatch)': nodata_ok+=1
                    else: bad+=1; print('EXPECTED NO DATA',key,z,got)
                else:
                    checked+=1
                    if got!=e: bad+=1; print('MISMATCH',key,z,got,e)
        print('checked',checked,'nodata ok',nodata_ok,'bad',bad,'errors',errs)
        await b.close()
asyncio.run(main())
