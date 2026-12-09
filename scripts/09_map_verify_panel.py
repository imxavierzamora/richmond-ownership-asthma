import asyncio, pandas as pd, re
from playwright.async_api import async_playwright
SRC="/mnt/user-data/uploads/Own vs Rent/output"
acs=pd.read_csv(f"{SRC}/acs_context_zcta_2024.csv"); acs['GEOID']=acs.GEOID.astype(str)
tab=pd.read_csv(f"{SRC}/asthma_zip_table.csv"); tab['zip']=tab.zip.astype(int).astype(str)
ring=pd.read_csv(f"{SRC}/acs_context_ring_summary.csv"); print(ring.to_string()[:600])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1366,'height':820})
        await pg.goto('file:///tmp/claude-0/s/729065179344/scratchpad/build/index.html')
        bad=n=0
        for z in await pg.evaluate("Object.keys(window.__app.D.zips)"):
            await pg.evaluate(f"window.__app.select('{z}')")
            vals=await pg.evaluate("[...document.querySelectorAll('#panel .stat b')].map(e=>e.textContent)")
            r=acs[acs.GEOID==z]
            exp_r=f"{r.renter_pct.iloc[0]:.1f}%" if len(r) else None
            exp_i=("$250,001+" if r.med_incomeE.iloc[0]==250001 else "$"+f"{round(r.med_incomeE.iloc[0]):,}") if len(r) else None
            t=tab[tab.zip==z]; exp_n=f"{t.sf_nonocc_looking_pct.iloc[0]:.1f}%" if len(t) else "—"
            for got,e in [(vals[1],exp_r),(vals[2],exp_i),(vals[3],exp_n)]:
                if e is None: e="—"
                n+=1
                if got!=e: bad+=1; print('MISMATCH',z,got,e)
        print('panel checked',n,'bad',bad)
        await pg.evaluate("window.__app.select(null)"); await pg.click('#cmpBtn')
        print(await pg.evaluate("[...document.querySelectorAll('#panel .cmpv b')].map(e=>e.textContent)"))
        await b.close()
asyncio.run(main())
