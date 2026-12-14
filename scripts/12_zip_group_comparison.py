"""Ring-tab survey comparison by ZIP area (ZCTA) instead of by Census tract.
Inputs : output/acs_context_zcta_2024.csv (ACS 2020-2024 5-year, ZCTA level, from 08_acs_context.R),
         output/map_build_countywide/data.json (parcel share of each ZIP area inside the ring),
         output/map_build_countywide/index_refineries_v5.html
Output : output/map_build_countywide/index_refineries_v6.html ; output/acs_zip_group_comparison.csv
Groups : inside  = ZIP areas where at least half of the residential parcels are inside the 3-mile ring;
         outside = all other ZIP areas in the CDPH asthma file; all = every ZIP area in the file.
Counts (poverty, renters, built before 1960, uninsured) are summed over each group. Margins of error (90%)
are pooled the Census way: MOE of a sum = sqrt(sum of squared MOEs); MOE of a proportion p = X/Y is
sqrt(MOE_X^2 - p^2 MOE_Y^2)/Y, or sqrt(MOE_X^2 + p^2 MOE_Y^2)/Y when the first form is negative.
Income = weighted median of ZIP-area medians (weights: occupied housing units); approximate, no margin.
Display and group definition only: parcel-based ownership figures are unchanged.
Run: python3 -I scripts/12_zip_group_comparison.py   (from the project folder)"""
import os,csv,json,math,re
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D="output/map_build_countywide/"
def f(x):
    try: return float(x)
    except: return None
Z={r["GEOID"]:r for r in csv.DictReader(open("output/acs_context_zcta_2024.csv"))}
zips=json.load(open(D+"data.json"))["zips"]
inside=sorted(z for z,v in zips.items() if z in Z and (v["parcel"].get("pct_in_ring") or 0)>=50)
allz=sorted(z for z in zips if z in Z)
outside=[z for z in allz if z not in inside]
na=0
def S(g,k):
    global na
    v=0
    for z in g:
        x=f(Z[z][k]); 
        if x is None: na+=1; x=0
        v+=x
    return v
def Q(g,ks):
    global na
    t=0
    for z in g:
        for k in ks:
            x=f(Z[z][k])
            if x is None: na+=1; x=0
            t+=x*x
    return math.sqrt(t)
def prop(g,num,numM,den,denM):
    X=sum(S(g,k) for k in num); Y=S(g,den[0]); mX=Q(g,numM); mY=Q(g,[denM])
    p=X/Y; r=mX*mX-p*p*mY*mY
    m=(math.sqrt(r) if r>=0 else math.sqrt(mX*mX+p*p*mY*mY))/Y
    return 100*p,100*m
def wmed(g):
    w=sorted((f(Z[z]["med_incomeE"]),f(Z[z]["ten_totalE"]) or 0) for z in g if f(Z[z]["med_incomeE"]) is not None)
    t=sum(b for a,b in w);c=0
    for a,b in w:
        c+=b
        if c>=t/2: return a
M={"poverty":(["pov_belowE"],["pov_belowM"],("pov_totalE",),"pov_totalM"),
   "renter":(["ten_renterE"],["ten_renterM"],("ten_totalE",),"ten_totalM"),
   "pre1960":(["yb_1950sE","yb_1940sE","yb_1939E"],["yb_1950sM","yb_1940sM","yb_1939M"],("yb_totalE",),"yb_totalM"),
   "uninsured":(["unins_nE"],["unins_nM"],("unins_totalE",),"unins_totalM")}
cmp={"income":[round(wmed(g)) for g in (inside,outside,allz)]}
rows=[["measure","group","zip_areas","estimate","moe_90"]]
for k,(n,nm,d,dm) in M.items():
    r=[prop(g,n,nm,d,dm) for g in (inside,outside,allz)]
    cmp[k]=[round(a,1) for a,b in r]; cmp[k+"_moe"]=[round(b,1) for a,b in r]
    for gname,g,(a,b) in zip(("inside","outside","all"),(inside,outside,allz),r): rows.append([k,gname,len(g),round(a,2),round(b,2)])
for gname,g,v in zip(("inside","outside","all"),(inside,outside,allz),cmp["income"]): rows.append(["income_weighted_median","%s"%gname,len(g),v,""])
csv.writer(open("output/acs_zip_group_comparison.csv","w",newline="")).writerows(rows)
print("inside",inside,"| outside n",len(outside),"| all",len(allz),"| missing MOE cells treated as 0:",na)
print(cmp)
s=open(D+"index_refineries_v5.html",encoding="utf8").read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,("anchor",a[:70],s.count(a)); s=s.replace(a,b)
# data: replace the survey rows of ring_cmp, keep the parcel rows
m=re.search(r'"ring_cmp":(\{.*?\}),"geo_zcta"',s); old=json.loads(m.group(1))
new={**{k:v for k,v in old.items() if k.startswith("sf_")},**cmp}
new={k:new[k] for k in ["income","poverty","poverty_moe","pre1960","pre1960_moe","uninsured","uninsured_moe","renter","renter_moe","sf_nonocc","sf_nonocc_n","sf_ho"]}
s=s.replace(m.group(0),'"ring_cmp":'+json.dumps(new,separators=(",",":"))+',"geo_zcta"')
G='%d ZIP areas (%s)'%(len(inside),", ".join(inside))
# text: ring-tab table
rep('<th scope="col">Tracts mostly in ring</th><th scope="col">Tracts mostly outside</th><th scope="col">All county tracts</th>',
    '<th scope="col">Inside ring (%d ZIP areas)</th><th scope="col">Outside ring (%d ZIP areas)</th><th scope="col">All %d ZIP areas</th>'%(len(inside),len(outside),len(allz)))
for k in ("poverty","pre1960","uninsured"):
    pass
rep('cmpRow("People below poverty level",c.poverty,v=>v.toFixed(1)+"%")','cmpRow("People below poverty level",c.poverty,v=>v.toFixed(1)+"%",c.poverty_moe)')
rep('cmpRow("Homes built before 1960",c.pre1960,v=>v.toFixed(1)+"%")','cmpRow("Homes built before 1960",c.pre1960,v=>v.toFixed(1)+"%",c.pre1960_moe)')
rep('cmpRow("People without health insurance",c.uninsured,v=>v.toFixed(1)+"%")','cmpRow("People without health insurance",c.uninsured,v=>v.toFixed(1)+"%",c.uninsured_moe)')
rep('Tracts mostly in ring: 25 Census tracts with at least half their housing units inside the 3-mile ring. Mostly outside: 214 tracts with under 10% inside. Survey estimates, 2020–2024.${id==="income"?" Income figures are weighted medians of tract medians, so they are approximate.":""}${id==="renter"?" ± is the 90% margin of error.":""}',
    'Inside ring: %s, where most residential parcels are inside the 3-mile ring. Outside ring: the other %d ZIP areas in the asthma file. Survey estimates, 2020–2024.${id==="income"?" Income figures are weighted medians of ZIP-area medians, so they are approximate and have no margin of error.":" ± is the 90%% margin of error."}'%(G,len(outside)))
# text: ZIP box
rep('Survey figures: "inside" is the 25 Census tracts with at least half their housing units inside the ring; "outside" is the 214 tracts with under 10% inside.',
    'Survey figures: "inside" is the %s where most residential parcels are inside the ring; "outside" is the other %d ZIP areas.'%(G,len(outside)))
rep('[I(c.income[0]),I(c.income[1])])','[I(c.income[0]),I(c.income[1])])')
for k,fn in (("poverty","pov"),("renter","ren"),("pre1960","pre"),("uninsured","uni")):
    rep('[P(c.%s[0]),P(c.%s[1])])'%(k,k),'[PM(c.%s[0],c.%s_moe[0]),PM(c.%s[1],c.%s_moe[1])])'%(k,k,k,k))
rep('const P=v=>v.toFixed(1)+"%", I=v=>"$"+n0(v);','const P=v=>v.toFixed(1)+"%", I=v=>"$"+n0(v), PM=(v,m)=>P(v)+` <span class="moe">±${m.toFixed(1)}</span>`;')
rep('<th scope="col">Inside ring</th><th scope="col">Outside ring</th></tr></thead><tbody>`+\n    zr("Median household income"','<th scope="col">Inside ring</th><th scope="col">Outside ring</th></tr></thead><tbody>`+\n    zr("Median household income"')
# notes
rep('For the survey measures, the ring group is the 25 Census tracts with at least half of their housing units inside the ring. "Outside" is the 214 tracts with less than 10% inside. Housing units come from 2020 Census blocks.',
    'For the survey measures, "inside" is the %s where at least half of the residential parcels are inside the ring, and "outside" is the other %d ZIP areas in the asthma file. These groups follow ZIP area boundaries, so they do not match the circle exactly: for example, about a third of the parcels in 94806 are outside the ring, and 12%% of the parcels in 94530 are inside it. Counts are summed over each group and margins of error are pooled by the Census Bureau\\u2019s method for sums and proportions (90%% level). Median income is a weighted median of ZIP-area medians, so it is approximate and has no margin of error. A tract-based version (25 tracts inside, 214 outside) was used in earlier drafts and was replaced.'%(G,len(outside)))
rep('The map draws ZIP Code Tabulation Areas (ZCTAs), which approximate but are not identical to postal ZIP codes.','The map draws ZIP Code Tabulation Areas (ZCTAs), the Census Bureau\\u2019s approximation of postal ZIP codes; they can differ from the postal ZIP codes used in the asthma and parcel records. The survey figures (income, poverty, renters, housing age, insurance) are ZCTA-level estimates from the American Community Survey, 2020\\u20132024, which this map calls ZIP areas.')
rep('and 2020 Census block housing-unit counts.','.')
open(D+"index_refineries_v6.html","w",encoding="utf8").write(s); print("ok",len(s))
