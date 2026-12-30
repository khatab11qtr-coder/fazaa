import json,shutil
R='/home/claude/repo/fazaa/'; M='/home/claude/media/'
s=open(R+'web/questions.js').read(); I=json.load(open(M+'img-q.json')); A=json.load(open(M+'snd-q.json'))
assert 'صورة مكبّرة' not in s
C=[('ظل وش هذا؟','خمن من الظل','صور',I['sil']),('صورة مكبّرة','جزء صغير بس','صور',I['zoom']),('الصورة المغبشة','توضح شوي شوي','صور',I['blur']),('وش اللي نقص؟','ذاكرة قوية','صور',I['mem']),('وين المختلف؟','عين صقر','صور',I['odd']),('كم واحد؟','عدّ بسرعة','صور',I['cnt']),('شكل الدولة','خمنها من حدودها','صور',I['shape']),('وين على الخريطة؟','الدولة المعلّمة','صور',I['where'])]
snd=lambda q:[['snd#'+x+'|e' for x in l] for l in q]
C+=[('أصوات الحيوانات','اسمع وخمن','أصوات',snd(A['a'])),('أصوات حولنا','البيت والشارع والطبيعة','أصوات',snd(A['h'])),('وش الآلة؟','آلات موسيقية','أصوات',[[x.rsplit('|',1)[0]+'|g' for x in l] for l in snd(A['i'])]),('خمن اللحن','مقطوعات عالمية وأناشيد','أصوات',[[x.rsplit('|',1)[0]+'|g' for x in l] for l in snd(A['t'])]),('كم دقة؟','ركّز وعدّ','أصوات',[[x.rsplit('|',1)[0] for x in l] for l in snd(A['c'])])]
rows=['{n:%s,s:%s,g:%s,k:\'med\',q:[\n%s]}'%(*[json.dumps(x,ensure_ascii=False) for x in c[:3]],',\n'.join(json.dumps(l,ensure_ascii=False,separators=(',',':')) for l in c[3])) for c in C]
i=s.rindex('\n];\nconst SRC'); s=s[:i]+',\n'+',\n'.join(rows)+s[i:]
s=s.replace("r:'مجلة Arab Media and Society'}","r:'مجلة Arab Media and Society',f:'صور Fluent Emoji',o:'خرائط Natural Earth',e:'مكتبة أصوات ESC-50',g:'مكتبة آلات FluidR3'}")
s=s.replace("num أقرب رقم.","num أقرب رقم، med صورة أو صوت (الطريقة#الملف#السؤال).",1)
open(R+'web/questions.js','w').write(s)
for f in('pack-img.js','pack-snd.js'): shutil.copy(M+f,R+'web/'+f)
open(R+'CREDITS.md','w').write('# الحقوق\n\n- الصور: Fluent Emoji من Microsoft، رخصة MIT.\n- الخرائط: Natural Earth، ملكية عامة.\n- نغمات الآلات: FluidR3 GM (Frank Wen) من midi-js-soundfonts، رخصة CC BY 3.0. الألحان نفسها قديمة وملكيتها عامة.\n- الأصوات: مقاطع من ESC-50 (Karol J. Piczak)، أخذنا بس المقاطع اللي رخصتها الأصلية CC0 أو CC BY، واختصرناها وعدلنا مستواها. قائمتها:\n\n'+open(M+'snd-credits.md').read()+'\n')
p=R+'web/index.html'; h=open(p).read()
def r(a,b,n=1):
    global h
    assert a in h,('MISSING',a[:90]); h=h.replace(a,b,n)
r("['std','emo','who','aya'].includes(k)","['std','emo','who','aya','med'].includes(k)")
r("const groups=()=>[...new Set(allC().map(c=>C(c).g))];","const FIRST=['فئاتي','صور','أصوات','قطر والخليج','فن تركي'];\nconst groups=()=>{const g=[...new Set(allC().map(c=>C(c).g))];return[...FIRST.filter(x=>g.includes(x)),...g.filter(x=>!FIRST.includes(x))]};")
r("const get=q=>q;","""const get=q=>q;
/* الصور والأصوات */
const isMem=c=>c.k==='med'&&c.q.startsWith('mem');
const pic=(k,s='')=>`<img src="data:image/webp;base64,${IMG[k]}" alt="" style="${s}">`;
const hash=t=>{let x=7;for(const ch of t)x=(x*31+ch.charCodeAt(0))>>>0;return()=>(x=(x*1103515245+12345)&0x7fffffff)/0x7fffffff};
function med(c,open){const [m,ref,t]=c.q.split('#'),title=`<h2 class="mt">${esc(t)}</h2>`,snd=m==='snd';if(snd?typeof SND==='undefined':typeof IMG==='undefined')return title+'<p class="say">لحظة، يحمّل…</p>';
if(snd)return`${title}<button class="spk" data-a="hear" aria-label="شغّل الصوت"><svg viewBox="0 0 64 64" aria-hidden="true"><path fill="currentColor" d="M8 24h12l16-14v44L20 40H8z"/><path fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round" d="M44 22q8 10 0 20M52 14q14 18 0 36"/></svg><span>اسمعها</span></button>`;
if(m==='sil')return`${title}<div class="card ${open?'':'sil'}">${pic(ref)}</div>`;
if(m==='zoom'){const h=hash(ref),x=32+h()*36,y=32+h()*36;return`${title}<div class="card">${pic(ref,open?'':`transform:scale(5);transform-origin:${x}% ${y}%`)}</div>`}
if(m==='blur'){const gone=c.end?c.len-(c.end-Date.now())/1000:0;return`${title}<div class="card">${pic(ref,open?'':`filter:blur(${c.st?8:20}px);${c.st?'':`animation:clr ${c.len}s linear ${-Math.max(0,gone)}s both`}`)}</div>`}
if(m==='mem'){const all=ref.split(','),h=hash(ref),l=c.ph==='look'?all:open?all:all.slice(1);return`<h2 class="mt">${c.ph==='look'?'احفظوا الصور!':esc(t)}</h2><div class="many">${[...l].map(k=>[c.ph==='look'?h():hash(k)(),k]).sort((a,b)=>a[0]-b[0]).map(([,k])=>`<span class="${open&&k===all[0]?'hit':''}">${pic(k)}</span>`).join('')}</div>`}
if(m==='odd'){const [a,b,n,at]=ref.split(',');return`${title}<div class="odd" style="--c:${{24:8,60:12,112:16}[n]}">${[...Array(+n).keys()].map(i=>`<span class="${open&&i==at?'hit':''}">${pic(i==at?b:a)}</span>`).join('')}</div>`}
if(m==='cnt'){const v=ref.split(','),h=hash(ref),l=[];for(let i=0;i<6;i+=2)for(let j=0;j<+v[i+1];j++)l.push([h(),v[i]]);l.sort((a,b)=>a[0]-b[0]);return`${title}<div class="cnt">${l.map(([,k])=>`<span class="${open&&k!==v[0]?'dimd':''}">${pic(k,`transform:translate(${h()*24-12}%,${h()*24-12}%) rotate(${h()*50-25}deg) scale(${.8+h()*.35})`)}</span>`).join('')}</div>`}
const [d,w,[x,y]]=MAPS.c[ref];if(m==='shape')return`${title}<svg class="shape" viewBox="0 0 500 400" role="img" aria-label="شكل دولة"><path d="${d}"/></svg>`;
return`${title}<svg class="world" viewBox="0 20 1000 430" role="img" aria-label="خريطة العالم"><path class="land" d="${MAPS.base}"/><path class="spot" d="${w}"/><circle class="ring" cx="${x}" cy="${y}" r="${w?20:13}"/></svg>`}
let playing=null;const hush=()=>{try{playing?.stop()}catch{}playing=null};
async function hear(){hush();const k=S.cur?.q.split('#')[1];if(typeof SND==='undefined'||!SND[k])return;try{actx??=new(window.AudioContext||window.webkitAudioContext)();actx.resume?.();
const b=Uint8Array.from(atob(SND[k]),c=>c.charCodeAt(0)),buf=await new Promise((ok,no)=>actx.decodeAudioData(b.buffer,ok,no));if(S.cur?.q.split('#')[1]!==k)return;hush();playing=actx.createBufferSource();playing.buffer=buf;playing.connect(actx.destination);playing.start()}catch{}}""")
r("const body=()=>k==='emo'","const body=()=>k==='med'?med(c,f==='ans'):k==='emo'")
r("else if(f==='bell')b=","else if(f==='look')b=`${body()}${clock}<button class=\"go\" data-a=\"cover\">حفظناها، خبّها</button>`;\nelse if(f==='bell')b=")
r("function timeUp(){const c=S.cur;","function timeUp(){const c=S.cur;if(c.ph==='look')return A.cover();")
r("const oth=" if "const oth=" in h else "runClock();scrollTo(0,0)}","runClock();scrollTo(0,0);if(S.v==='q'&&S.cur.k==='med'&&S.cur.q.startsWith('snd')){if(['ask','bell'].includes(S.cur.ph)&&!S.cur.heard){S.cur.heard=1;hear()}}else hush()}")
r("if(sp==='bell'&&S.sur!==2)sp=null;","if(sp==='bell'&&(S.sur!==2||C(S.cats[ci]).q[0][0]?.startsWith('mem')))sp=null;")
r("sp==='bell'?'bell':'ask'};return ok}","sp==='bell'?'bell':'ask'};if(isMem(S.cur)){S.cur.len2=S.cur.len;S.cur.len=4+it.q.split(',').length*.8;S.cur.ph='look'}return ok}")
r("go(){S.cur.ph=S.cur.go;","hear(){hear()},cover(){Object.assign(S.cur,{ph:'ask',len:S.cur.len2,end:null});draw()},\ngo(){S.cur.ph=S.cur.go;")
r("function give(i){const c=S.cur,","function give(i){hush();const c=S.cur,")
r("allC().filter(i=>C(i).g===g).map(i=>`<option","allC().filter(i=>C(i).g===g&&C(i).k!=='med').map(i=>`<option")
r("const catBy=n=>{const f=allC().find(c=>","const catBy=n=>{const f=allC().find(c=>C(c).k!=='med'&&"); r("const e=allC().find(x=>norm","const e=allC().find(x=>C(x).k!=='med'&&norm")
import re; n0=len(re.findall(r'^\{n:"',s,re.M))-13
r("cats:[0,4,14,16,18,19]",f"cats:[0,4,{n0},{n0+6},{n0+8},16]")
r(".saf{color","""/* الصور والأصوات */
.mt{font-size:clamp(24px,3.6vw,40px)!important}
.card{width:min(400px,72vw,46vh);aspect-ratio:1;background:var(--wool);border-radius:28px;overflow:hidden;display:grid;place-items:center}.card img{width:80%;height:80%;object-fit:contain}.card.sil img{filter:brightness(0)}
@keyframes clr{from{filter:blur(48px)}to{filter:blur(0)}}
.many{display:flex;flex-wrap:wrap;justify-content:center;gap:14px;max-width:820px}.many span{background:var(--wool);border-radius:22px;padding:12px}.many img{width:clamp(54px,9vw,96px);display:block}
.odd{display:grid;grid-template-columns:repeat(var(--c),1fr);gap:3px;background:var(--wool);border-radius:20px;padding:12px;width:min(880px,100%);direction:ltr}.odd span{border-radius:10px;padding:8%}.odd img{width:100%;display:block}
.cnt{display:flex;flex-wrap:wrap;justify-content:center;gap:2px;background:var(--wool);border-radius:24px;padding:20px;width:min(860px,100%)}.cnt span{width:clamp(38px,6.6vw,66px)}.cnt img{width:100%;display:block}.dimd{opacity:.15}
.hit{background:var(--saf)!important;box-shadow:0 0 0 5px var(--saf)}
.shape{width:min(620px,92%);max-height:46vh}.shape path{fill:var(--saf);stroke:var(--wool);stroke-width:2;stroke-linejoin:round}
.world{width:min(1100px,100%);max-height:52vh;background:#2d5f7a;border-radius:18px}.land{fill:#e9dcc6}.spot{fill:#e0143c}.ring{fill:none;stroke:#e0143c;stroke-width:4;animation:rg 1.2s infinite alternate}@keyframes rg{to{stroke-width:9;opacity:.5}}
.spk{display:grid;justify-items:center;gap:4px;width:230px;height:230px;border-radius:50%;background:var(--saf);font-size:26px;align-content:center}.spk svg{width:100px}
.saf{color""")
r('<script src="questions.js"></script>','<script src="questions.js"></script>\n<script src="pack-img.js" defer onload="packed()"></script>\n<script src="pack-snd.js" defer onload="packed()"></script>')
r("function boot(d){","window.packed=()=>{if(S.v==='q'&&S.cur?.k==='med'){S.cur.heard=0;draw()}};\nfunction boot(d){")
r("<script src=\"questions.js\"></script>","<script>window.packed=()=>{}</script>\n<script src=\"questions.js\"></script>")
open(p,'w').write(h); print('first media cat',n0)
