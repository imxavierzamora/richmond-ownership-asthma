t=open('page_template_tabs.html',encoding='utf-8').read()
def rep(t,old,new):
    assert t.count(old)==1,(t.count(old),old[:80]); return t.replace(old,new)
# numbered tab labels
for k,n,lab in [("rich",1,"Richmond area"),("county",2,"Whole county"),("ring",3,"Inside vs. outside the ring")]:
    i=t.index('id="tab-%s"'%k); j=t.index('>%s</button>'%lab,i)
    t=t[:j]+'><span class="num" aria-hidden="true">%d</span><span class="tl">%s</span></button>'%(n,lab)+t[j+len('>%s</button>'%lab):]
# map heading in the left card
t=rep(t,'<p class="tabnote" id="tabNote"></p>','<p class="tabkick" id="tabKick"></p>\n    <h2 class="tabtitle" id="tabTitle"></h2>\n    <p class="tabnote" id="tabNote"></p>')
# titles per tab
t=rep(t,'rich:{view:"rich",layers:null,','rich:{kick:"Map 1 of 3",title:"Richmond area",color:"#cf112c",view:"rich",layers:null,')
t=rep(t,'county:{view:"county",layers:null,','county:{kick:"Map 2 of 3",title:"Whole county",color:"#2b7a96",view:"county",layers:null,')
t=rep(t,'ring:{view:"rich",layers:["income"','ring:{kick:"Map 3 of 3",title:"Inside vs. outside the ring",color:"#6a4fb0",view:"rich",layers:["income"')
t=rep(t,'function setTab(t){','''function applyTabText(t){
  $("tabKick").textContent=TABS[t].kick; $("tabTitle").textContent=TABS[t].title; $("tabNote").textContent=TABS[t].note;
  document.documentElement.style.setProperty("--tabc",TABS[t].color);
  document.title=TABS[t].title+" · Child asthma ER visits near the Richmond Chevron refinery";
}
function setTab(t){''')
t=rep(t,'  $("tabNote").textContent=TABS[t].note;\n  svg.classList.toggle','  applyTabText(t);\n  { const w=$("mapwrap"); w.classList.remove("swap"); void w.offsetWidth; w.classList.add("swap"); }\n  svg.classList.toggle')
t=rep(t,'else { $("tabNote").textContent=TABS.rich.note; updatePanelVis();','else { applyTabText("rich"); updatePanelVis();')
# expose bar height for layout
t=rep(t,'  const tb=$("topbar").getBoundingClientRect();','  const tb=$("topbar").getBoundingClientRect();\n  document.documentElement.style.setProperty("--bar",Math.round(tb.height)+"px");')
css='''#topbar.topbar{top:0;left:0;right:0;padding:9px 14px 0;background:var(--ink);align-items:flex-end;gap:8px 12px;border-bottom:5px solid var(--tabc,#cf112c);box-shadow:0 3px 12px rgba(0,0,0,.3);pointer-events:auto}
#topbar .tabs{box-shadow:none;border-radius:0;gap:4px;align-items:flex-end}
#topbar .tabs button{border:0;border-radius:11px 11px 0 0;background:rgba(255,255,255,.12);color:#cdd8e0;padding:11px 18px 10px;font:700 14px var(--sans);display:flex;align-items:center;gap:9px;position:relative;margin-bottom:0}
#topbar .tabs button+button{border-left:0}
#topbar .tabs button:first-child,#topbar .tabs button:last-child{border-radius:11px 11px 0 0}
#topbar .tabs button:hover{background:rgba(255,255,255,.22);color:#fff}
#topbar .tabs button[aria-selected=true]{background:var(--card);color:var(--ink);padding-bottom:15px;margin-bottom:-5px;box-shadow:inset 0 5px 0 var(--tabc,#cf112c);z-index:2}
#topbar .tabs button[aria-selected=true]:hover{background:var(--card);color:var(--ink)}
#topbar .tabs .num{display:inline-grid;place-items:center;width:21px;height:21px;border-radius:50%;background:rgba(255,255,255,.22);font:700 12px var(--sans)}
#topbar .tabs [aria-selected=true] .num{background:var(--tabc,#cf112c);color:#fff}
#topbar .tools{padding-bottom:9px}
#topbar .tools button{background:rgba(255,255,255,.1);color:#fff;border:1.5px solid rgba(255,255,255,.55);box-shadow:none}
#topbar .tools button:hover{background:rgba(255,255,255,.22)}
.tabkick{font:700 11px var(--sans);letter-spacing:.12em;text-transform:uppercase;color:var(--tabc,#cf112c);margin:0}
.tabtitle{font:700 19px/1.2 var(--serif);margin:2px 0 4px;color:var(--ink)}
@media (min-width:821px){#left{top:calc(var(--bar,62px) + 12px);max-height:calc(100vh - var(--bar,62px) - 26px)}}
@keyframes mapin{from{opacity:0;transform:translateX(24px)}to{opacity:1;transform:none}}
.stage.swap{animation:mapin .42s ease-out}
@media (prefers-reduced-motion:reduce){.stage.swap{animation:none}}
@media (max-width:820px){
  #topbar.topbar{padding:6px 8px 0;flex-direction:column;align-items:stretch;gap:5px}
  #topbar .tabs{width:100%}
  #topbar .tabs button{flex:1;justify-content:center;text-align:center;font-size:11.5px;padding:8px 3px 7px;gap:4px;line-height:1.15}
  #topbar .tabs button[aria-selected=true]{padding-bottom:12px}
  #topbar .tabs .num{width:17px;height:17px;font-size:10.5px;flex:none}
  #topbar .tools{padding-bottom:7px;gap:6px}
  #topbar .tools button{padding:5px 9px}
}
</style>'''
i=t.rindex('</style>'); t=t[:i]+css+t[i+len('</style>'):]
open('page_template_tabs2.html','w',encoding='utf-8').write(t); print('ok')
