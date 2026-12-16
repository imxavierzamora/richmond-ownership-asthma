"""Desktop (over 820 px): opening pop-up with hero photo and Home button; title card hidden on desktop.
Display only; no data or analysis changed. Run from the repository root."""
import pathlib

CSS = """
/* desktop opening pop-up */
.aboutbtn,#dIntro{display:none}
@media (min-width:821px){
  .titlecard{display:none !important}
  .aboutbtn{display:inline-block}
  #dIntro[open]{display:block}
  #dIntro{width:min(560px,92vw);max-height:calc(100vh - 32px);overflow:auto;padding:0;border:0;border-radius:14px;background:var(--card);color:var(--ink);box-shadow:0 12px 40px rgba(0,0,0,.35)}
  #dIntro::backdrop{background:rgba(20,28,38,.55)}
  #dIntro .ph{position:relative}
  #dIntro img{display:block;width:100%;height:auto;aspect-ratio:16/9}
  #dIntro .ix{position:absolute;top:10px;right:10px;width:38px;height:38px;border:0;border-radius:50%;background:#fff;color:var(--ink);font:400 24px/1 var(--sans);cursor:pointer}
  #dIntro .cred{margin:6px 28px 0;font-size:10.5px;color:var(--ink3);text-align:right}
  #dIntro .cred a{color:inherit}
  #dIntro .iin{padding:8px 28px 0}
  #dIntro h2{font:700 27px/1.15 var(--serif);margin:6px 0 10px}
  #dIntro .deck{display:block;font-size:15px;line-height:1.5;margin:0 0 10px}
  #dIntro .story{border-top:1px solid rgba(30,40,50,.15);margin-top:16px;padding-top:4px}
  #dIntro .story p{font-size:15px;line-height:1.55;margin:12px 0}
  #dIntro .story a{color:inherit;text-underline-offset:2px}
  #dIntro .story h3{font:700 18px/1.25 var(--serif);margin:22px 0 -4px}
  #dIntro .acts{position:sticky;bottom:0;display:flex;gap:10px;background:var(--card);margin:0 -28px;padding:12px 28px 18px;box-shadow:0 -8px 12px -10px rgba(0,0,0,.3)}
  #dIntro .hint{position:absolute;left:0;right:0;bottom:100%;padding:26px 0 6px;border:0;background:linear-gradient(transparent,var(--card) 65%);color:var(--ink3);font:600 12px var(--sans);text-align:center;cursor:pointer;transition:opacity .2s,visibility .2s}
  #dIntro .hint[hidden]{display:block;opacity:0;visibility:hidden}
  #dIntro .act{flex:1;min-height:46px;border:1.5px solid var(--ink);border-radius:8px;background:var(--card);color:var(--ink);font:700 15px var(--sans);cursor:pointer}
  #dIntro #introGo{background:var(--ink);color:#fff}
}
"""

JS = r"""
/* ---------- desktop: opening pop-up, shown once per visit; Home reopens it ---------- */
{ const desk=()=>innerWidth>820, tc=document.querySelector(".titlecard"), tools=document.querySelector("#topbar .tools");
  const src=(location.pathname.includes("/maps/")?"../":"")+"img/richmond-hero.jpg";
  const d=document.createElement("dialog"); d.id="dIntro"; d.setAttribute("aria-label","About this map");
  d.innerHTML='<div class="ph"><img src="'+src+'" alt="Homes in Point Richmond in the foreground, with Chevron’s Richmond refinery and storage tanks behind them."><button type="button" class="ix" aria-label="Close">×</button></div>'
   +'<p class="cred">Photo by <a href="https://commons.wikimedia.org/wiki/File:Pt._Richmond_and_Chevron_Refinery,_Richmond_CA_in_2016.jpg" target="_blank" rel="noopener">Audiohifi</a>, <a href="https://creativecommons.org/licenses/by-sa/3.0" target="_blank" rel="noopener">CC BY-SA 3.0</a>, via Wikimedia Commons, 2016 (cropped)</p>'
   +'<div class="iin"><p class="kicker">'+tc.querySelector(".kicker").innerHTML+'</p><h2>'+tc.querySelector("h1").innerHTML+'</h2>'
   +'<p class="deck">'+tc.querySelector(".deck").innerHTML+'</p>'
   +'<p class="byline">'+tc.querySelector(".byline").innerHTML+'</p>'
   +'<div class="story">'
   +'<p>Chevron’s refinery has been a part of the coastal landscape in Richmond since 1902, three years before the city was incorporated. Today it covers about 2,900 acres along San Francisco Bay, and local residents have lived for generations with flaring, air pollution and major fires, including in <a href="https://diva.sfsu.edu/collections/sfbatv/bundles/218585" target="_blank" rel="noopener">1969</a>, <a href="https://www.latimes.com/archives/la-xpm-1989-09-27-fi-266-story.html" target="_blank" rel="noopener">1989</a>, <a href="https://www.sfgate.com/bayarea/article/Huge-Explosion-Rocks-Richmond-Oil-Refinery-2939736.php" target="_blank" rel="noopener">1999</a> and <a href="https://www.sfgate.com/bayarea/article/refinery-fire-in-jan-blamed-on-corroded-pipe-2564412.php" target="_blank" rel="noopener">2007</a>. One of the most serious <a href="https://www.kqed.org/news/11665999/chevron-richmond-move-to-settle-lawsuit-over-2012-refinery-fire-that-sickened-thousands" target="_blank" rel="noopener">occurred</a> on Aug. 6, 2012, when a corroded pipe ruptured and ignited, sending smoke and fumes over the city. About 15,000 people sought medical treatment in the following weeks.</p>'
   +'<p>In August 2026, the Bay Area Air District issued a <a href="https://www.richmondca.gov/DocumentCenter/View/80785/FID10_Preliminary-HRA-Fact-Sheet?bidId=" target="_blank" rel="noopener">preliminary assessment</a> finding that cancer and short-term health risks from the refinery’s emissions exceeded allowable levels, findings Chevron has disputed. The assessment was not designed to link emissions to individual health conditions such as asthma, according to the <a href="https://richmondconfidential.org/2026/11/07/air-district-report-says-living-near-chevron-is-harmful-to-health-residents-have-until-nov-23-to-comment/" target="_blank" rel="noopener">district’s health officer</a>.</p>'
   +'<h3>This Map</h3>'
   +'<p>This map looks at who owns the homes near the refinery and who lives in them. Readers can compare ownership patterns, renter share, income, housing age and childhood asthma emergency room visit rates by ZIP code, and see how areas within 3 miles of the refinery compare with those farther away.</p>'
   +'<h3>Why Ownership Patterns?</h3>'
   +'<p>A higher share of homes that may not be owner-occupied could mean more residents are renting from landlords who don’t breathe the same air or face the same risks. It can also affect who builds equity, who decides on repairs such as air filtration or new windows, and who has the power to stay or leave. The data alone cannot show that the refinery caused these ownership patterns, or that ownership drives asthma rates.</p>'
   +'</div>'
   +'<div class="acts"><button type="button" class="hint" id="introMore">Scroll to read more \u2304</button><button type="button" class="act" id="introGo" autofocus>Explore the map</button><button type="button" class="act" id="introNotes">Notes and sources</button></div></div>';
  document.body.appendChild(d);
  d.querySelector(".ix").onclick=$("introGo").onclick=()=>d.close();
  const hint=()=>{ $("introMore").hidden=d.scrollTop+d.clientHeight>=d.scrollHeight-24; };
  d.addEventListener("scroll",hint); new ResizeObserver(hint).observe(d);
  $("introMore").onclick=()=>d.scrollBy({top:d.clientHeight*.6,behavior:"smooth"});
  $("introNotes").onclick=()=>$("dNotes").showModal();
  d.addEventListener("click",e=>{ if(e.target!==d) return; const r=d.getBoundingClientRect();
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom) d.close(); });
  const b=document.createElement("button"); b.type="button"; b.className=(tools.querySelector("button")||{}).className||""; b.classList.add("aboutbtn"); b.textContent="Home";
  b.onclick=()=>{ d.showModal(); d.scrollTop=0; }; tools.prepend(b);
  addEventListener("resize",()=>{ if(!desk()&&d.open) d.close(); });
  let seen=false; try{ seen=!!sessionStorage.getItem("introSeen"); }catch(e){}
  if(desk()&&!seen){ d.showModal(); d.scrollTop=0; try{ sessionStorage.setItem("introSeen","1"); }catch(e){} }
}
"""

def sub(s, a, b):
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a, b)

for name in ("index.html", "maps/richmond_map_detailed_3_tabs.html"):
    p = pathlib.Path(name)
    s = p.read_text(encoding="utf-8")
    assert "dIntro" not in s, "already applied"
    s = sub(s, "</style>\n</head>", CSS + "</style>\n</head>")
    a = '{ const h0=location.hash.replace("#",""); setTab('
    s = sub(s, a, JS.lstrip("\n") + a)
    p.write_text(s, encoding="utf-8")
    print("patched", name)
