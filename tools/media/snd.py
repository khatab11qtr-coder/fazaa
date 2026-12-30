import csv,io,os,re,json,base64,subprocess,urllib.request,concurrent.futures as cf,random
import numpy as np
SR=32000; random.seed(3); os.makedirs('c',exist_ok=True)
def get(url,f):
    if not os.path.exists(f):
        subprocess.run(['curl','-sf','--retry','3','-o',f,url],check=True)
    return f
def load(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.float32).copy()
def norm(x,p=.85):
    m=np.abs(x).max(); return x*(p/m) if m>0 else x
def trim(x):
    e=np.where(np.abs(x)>np.abs(x).max()*.02)[0]
    if len(e)==0: return x
    x=x[max(0,e[0]-800):min(len(x),e[-1]+3000)]
    n=min(1500,len(x)//4); x[-n:]*=np.linspace(1,0,n); return x
P={}
def put(k,x,br='40k'):
    r=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-b:a',br,'-map_metadata','-1','-f','mp3','-'],input=norm(x).astype(np.float32).tobytes(),capture_output=True,check=True).stdout
    P[k]=base64.b64encode(r).decode()
B='https://raw.githubusercontent.com/karolpiczak/ESC-50/master/'
lic=open(get(B+'LICENSE','c/LICENSE'),errors='replace').read()
ok={}
for m in re.finditer(r'\[(\S+?)\.ogg\]: (.*?) \[(CC0|CC-BY)\]',lic): ok[m[1]]=(m[2],m[3])
rows=[r for r in csv.DictReader(open(get(B+'meta/esc50.csv','c/esc.csv')))]
by={}
for r in rows:
    k=f"{r['fold']}-{r['src_file']}-{r['take']}"
    if k in ok: by.setdefault(r['category'],[]).append((r['filename'],k))
A={'dog':'كلب','cat':'قطو','cow':'بقرة','sheep':'خروف','rooster':'ديك','hen':'دجاجة','crow':'غراب','frog':'ضفدع','crickets':'صراصير الليل','insects':'حشرة تطير','chirping_birds':'عصافير'}
H={'rain':'مطر','sea_waves':'موج البحر','crackling_fire':'نار تولع','water_drops':'قطرات ماي','wind':'هوا قوي','thunderstorm':'رعد','crying_baby':'طفل يصيح','sneezing':'عطسة','clapping':'تصفيق','coughing':'كحة','footsteps':'خطوات','laughing':'ضحك','brushing_teeth':'تفريش الأسنان','snoring':'شخير','drinking_sipping':'واحد يشرب','door_wood_knock':'دق على الباب','mouse_click':'ماوس الكمبيوتر','keyboard_typing':'كيبورد','door_wood_creaks':'باب يصرصر','can_opening':'فتح علبة مشروب','washing_machine':'غسالة','vacuum_cleaner':'مكنسة كهربائية','clock_alarm':'منبه','clock_tick':'تكتكة ساعة','glass_breaking':'زجاج ينكسر','helicopter':'هليكوبتر','chainsaw':'منشار كهربائي','siren':'سيارة إسعاف أو شرطة','car_horn':'هرن سيارة','engine':'محرك','train':'قطار','church_bells':'أجراس','airplane':'طيارة','fireworks':'ألعاب نارية','hand_saw':'منشار يدوي','toilet_flush':'سيفون الحمام','pouring_water':'صب ماي'}
cred=[]; clip={}
def cand(c,n):
    L=by.get(c,[])[:12]; out=[]
    for fn,k in L:
        x=load(get(B+'audio/'+fn,'c/'+fn)); act=(np.abs(x)>np.abs(x).max()*.05).mean(); out.append((-(min(act,.6)+ (0.2 if np.abs(x).max()>.2 else 0)),fn,k,x))
    out.sort(key=lambda t:t[0]); return out[:n]
cats=list(A)+list(H)
with cf.ThreadPoolExecutor(8) as ex: res=dict(zip(cats,ex.map(lambda c:cand(c,3),cats)))
for c,L in res.items():
    clip[c]=[]
    for i,(s,fn,k,x) in enumerate(L):
        clip[c].append((k,trim(x)))
use=set()
def q(k,t,a): return f"{k}#{t}|{a}"
qa=[[],[],[]]; qh=[[],[],[]]
for D,Q in((A,qa),(H,qh)):
    names=[c for c in D if clip[c]]
    for c in names:
        for i,(k,x) in enumerate(clip[c][:2]):
            lv=0 if i==0 else 1; key=f"{c}{i}"; put(key,x); use.add(k); Q[lv].append(q(key,'وش هالصوت؟',D[c]))
    pairs=[]; 
    while len(pairs)<14:
        a,b=random.sample(names,2)
        if (a,b) in pairs or (b,a) in pairs: continue
        pairs.append((a,b))
    for j,(a,b) in enumerate(pairs):
        xa,xb=norm(clip[a][0][1]),norm(clip[b][0][1]); n=max(len(xa),len(xb)); m=np.zeros(n)
        for x in(xa,xb): r=np.tile(x,n//len(x)+1)[:n]; m+=r/ (np.sqrt((r**2).mean())+1e-6)
        key=f"mix{'a' if D is A else 'h'}{j}"; put(key,m); Q[2].append(q(key,'صوتين مع بعض، وش هم؟',f"{D[a]} و{D[b]}"))
    for j,c in enumerate(random.sample(names,min(8,len(names)))):
        key=f"rev{'a' if D is A else 'h'}{j}"; put(key,clip[c][-1][1][::-1].copy()); use.add(clip[c][-1][0]); Q[2].append(q(key,'صوت بالمقلوب، وش أصله؟',D[c]))
# instruments and tunes
SF='https://raw.githubusercontent.com/gleitz/midi-js-soundfonts/gh-pages/FluidR3_GM/'
FL={'c#':'Db','d#':'Eb','f#':'Gb','g#':'Ab','a#':'Bb','db':'Db','eb':'Eb','gb':'Gb','ab':'Ab','bb':'Bb'}
cache={}
def note(ins,n):
    p,o=n[:-1],n[-1]; nm=FL.get(p,p.upper())+o; key=(ins,nm)
    if key not in cache: cache[key]=load(get(f'{SF}{ins}-mp3/{nm}.mp3',f'c/{ins}-{nm}.mp3'))
    return cache[key]
def tune(ins,s,bpm,ring=.35):
    b=60/bpm; t=0; ev=[]
    for tok in s.split():
        n,d=tok.split(':') if ':' in tok else (tok,'1'); d=float(d)
        if n!='r': ev.append((t,n,d*b))
        t+=d*b
    out=np.zeros(int((t+1)*SR))
    for st,n,d in ev:
        x=note(ins,n)[:int((d+ring)*SR)].copy(); f=int(min(ring,.25)*SR); 
        if len(x)>f: x[-f:]*=np.linspace(1,0,f)
        i=int(st*SR); out[i:i+len(x)]+=x[:len(out)-i]
    return trim(out)
hi="c5:.5 d5:.5 e5:.5 g5:1 e5:.5 a5:1 g5:.5 e5:.5 d5:.5 c5:2"; mid=hi.replace('5:','4:'); lo=hi.replace('5:','2:'); lm=hi.replace('5:','3:')
fix=lambda s:re.sub(r'([a-g])(\d):',lambda m:m[0],s)
I=[("acoustic_grand_piano","بيانو",mid,0),("acoustic_guitar_nylon","جيتار",lm,0),("violin","كمان",hi,0),("trumpet","ترومبيت (بوق)",mid,0),("flute","فلوت (ناي غربي)",hi,0),("tubular_bells","أجراس",mid,0),("distortion_guitar","جيتار كهربائي",lm,0),("church_organ","أورغن",mid,0),("whistle","صفير",hi,0),("alto_sax","ساكسفون",mid,1),("accordion","أكورديون",mid,1),("harmonica","هارمونيكا",mid,1),("cello","تشيلو",lm,1),("orchestral_harp","هارب (قيثارة)",mid,1),("bagpipe","مزمار القربة",mid,1),("xylophone","زيلوفون",hi,1),("banjo","بانجو",mid,1),("sitar","سيتار هندي",lm,1),("music_box","صندوق موسيقى",hi,1),("steel_drums","ستيل درم الكاريبي",mid,1),("electric_bass_finger","بيس جيتار",lo,1),("taiko_drum","طبل تايكو الياباني","c3:.5 c3:.5 g2 c3:.25 c3:.25 c3:.5 g2 c3 c3:.5 c3:.5 g2:2",1),("tuba","توبا",lo,2),("trombone","ترومبون",lm,2),("french_horn","هورن فرنسي",lm,2),("oboe","أوبوا",mid,2),("clarinet","كلارينيت",mid,2),("bassoon","باسون",lm,2),("koto","كوتو ياباني",mid,2),("shamisen","شاميسن ياباني",mid,2),("kalimba","كاليمبا أفريقية",mid,2),("pan_flute","بان فلوت",hi,2),("marimba","ماريمبا",mid,2),("harpsichord","هاربسكورد",mid,2),("contrabass","كونترباص",lo,2),("piccolo","بيكولو",hi,2),("dulcimer","سنطور",mid,2)]
T=[("fur","من أجل إليز، بيتهوفن","e5:.5 d#5:.5 e5:.5 d#5:.5 e5:.5 b4:.5 d5:.5 c5:.5 a4 r:.5 c4:.5 e4:.5 a4:.5 b4 r:.5 e4:.5 g#4:.5 b4:.5 c5:2",140,0),
("ode","نشيد الفرح، بيتهوفن","e4 e4 f4 g4 g4 f4 e4 d4 c4 c4 d4 e4 e4:1.5 d4:.5 d4:2",130,1),
("twi","توينكل توينكل ليتل ستار","c4 c4 g4 g4 a4 a4 g4:2 f4 f4 e4 e4 d4 d4 c4:2",130,0),
("fre","فرير جاك","c4 d4 e4 c4 c4 d4 e4 c4 e4 f4 g4:2 e4 f4 g4:2",140,1),
("bir","هابي بيرثداي","c4:.75 c4:.25 d4 c4 f4 e4:2 c4:.75 c4:.25 d4 c4 g4 f4:2",120,0),
("jin","جنغل بيلز","e4 e4 e4:2 e4 e4 e4:2 e4 g4 c4:1.5 d4:.5 e4:3",190,0),
("b5","السيمفونية الخامسة، بيتهوفن","g4:.5 g4:.5 g4:.5 eb4:3 r:.5 f4:.5 f4:.5 f4:.5 d4:3",170,0),
("ekn","موسيقى ليلية صغيرة، موزارت","g4 r:.5 d4:.5 g4 r:.5 d4:.5 g4:.5 d4:.5 g4:.5 b4:.5 d5:2 c5 r:.5 a4:.5 c5 r:.5 a4:.5 c5:.5 a4:.5 f#4:.5 a4:.5 d4:2",140,1),
("tur","المارش التركي، موزارت","b4:.25 a4:.25 g#4:.25 a4:.25 c5 d5:.25 c5:.25 b4:.25 c5:.25 e5 f5:.25 e5:.25 d#5:.25 e5:.25 b5:.25 a5:.25 g#5:.25 a5:.25 b5:.25 a5:.25 g#5:.25 a5:.25 c6:2",105,1),
("swa","بحيرة البجع، تشايكوفسكي","e5:2 a4:.5 b4:.5 c5:.5 d5:.5 e5:1.5 c5:.5 e5:1.5 c5:.5 e5:1.5 a4:.5 c5:.5 a4:.5 f4:.5 c5:.5 a4:2",100,1),
("spr","الربيع من الفصول الأربعة، فيفالدي","e4:.5 g#4:.5 g#4:.5 g#4:.5 f#4:.25 e4:.25 b4:1.5 b4:.25 a4:.25 g#4:.5 g#4:.5 g#4:.5 f#4:.25 e4:.25 b4:1.5 b4:.25 a4:.25 g#4:.5 a4:.25 b4:.25 a4:.5 g#4:.5 f#4",100,1),
("wil","افتتاحية وليام تل، روسيني","g4:.25 g4:.25 g4:.5 g4:.25 g4:.25 g4:.5 g4:.25 g4:.25 c5:.5 d5:.5 e5:.5 g4:.25 g4:.25 g4:.5 g4:.25 g4:.25 c5:.5 e5:.25 e5:.25 d5:.5 b4:.5 g4:.5",150,2),
("bri","موسيقى دخول العروس، فاغنر","c4 f4:.75 f4:.25 f4:2 c4 g4:.75 e4:.25 f4:2",80,0),
("can","كانون، باخلبل","f#5 e5 d5 c#5 b4 a4 b4 c#5 d5 c#5 b4 a4 g4 f#4 g4 e4",80,2),
("gre","غرين سليفز","a4 c5:2 d5 e5:1.5 f5:.5 e5 d5:2 b4 g4:1.5 a4:.5 b4 c5:2 a4 a4:1.5 g#4:.5 a4 b4:2 g#4 e4:2",170,2),
("mou","في قاعة ملك الجبل، غريغ","b3:.5 c#4:.5 d4:.5 e4:.5 f#4:.5 d4:.5 f#4 f4:.5 c#4:.5 f4 e4:.5 c4:.5 e4 b3:.5 c#4:.5 d4:.5 e4:.5 f#4:.5 d4:.5 f#4:.5 b4:.5 a4:.5 f#4:.5 d4:.5 f#4:.5 a4:2",150,1),
("blu","الدانوب الأزرق، شتراوس","d4 d4 f#4 a4 a4:2 a5 a5 r f#5 f#5 r d4 d4 f#4 a4 a4:2 a5 a5 r g5 g5:2",190,1),
("tet","لحن لعبة تترس (أغنية روسية قديمة)","e5 b4:.5 c5:.5 d5 c5:.5 b4:.5 a4 a4:.5 c5:.5 e5 d5:.5 c5:.5 b4:1.5 c5:.5 d5 e5 c5 a4 a4:2",150,0),
("cuc","لا كوكاراتشا","c4:.5 c4:.5 c4:.5 f4:1.5 a4 c4:.5 c4:.5 c4:.5 f4:1.5 a4 r:.5 f4 f4:.5 e4:.5 e4:.5 d4:.5 d4:.5 c4:1.5",170,1),
("lon","لندن بريدج","g4:.75 a4:.25 g4:.5 f4:.5 e4:.5 f4:.5 g4 d4:.5 e4:.5 f4 e4:.5 f4:.5 g4",100,0),
("mac","أولد ماكدونالد","g4 g4 g4 d4 e4 e4 d4:2 b4 b4 a4 a4 g4:2",170,0),
("val","رحلة الفالكيري، فاغنر","f#3:.75 b3:.25 f#3:.5 b3:1.5 d4:1.5 b3:.75 d4:.25 b3:.5 d4:1.5 f#4:1.5 d4:.75 f#4:.25 d4:.5 f#4:1.5 a4:1.5 a3:.75 d4:.25 a3:.5 d4:1.5 f#4:2",125,2),
("moo","سوناتا ضوء القمر، بيتهوفن",' '.join(['g#3:.33 c#4:.33 e4:.33']*4+['a3:.33 c#4:.33 e4:.33']*2+['a3:.33 d4:.33 f#4:.33']*2+['g#3:.33 c4:.33 f#4:.33','g#3:.33 c#4:.33 e4:.33','g#3:.33 c#4:.33 d#4:.33','f#3:.33 c4:.33 d#4:.33','e3:2']),62,2),
("fun","المارش الجنائزي، شوبان","c4 c4:.75 c4:.25 c4 eb4:.75 d4:.25 d4:.75 c4:.25 c4:.75 b3:.25 c4:2",70,2),
("mar","النشيد الفرنسي (لا مارسييز)","d4:.25 d4:.75 d4:.25 g4 g4 a4 a4 d5:1.5 b4:.5 g4",110,2),
("sta","النشيد الأمريكي","g4:.75 e4:.25 c4 e4 g4 c5:2 e5:.75 d5:.25 c5 e4 f#4 g4:2",100,1),
("god","النشيد البريطاني","g4 g4 a4 f#4:1.5 g4:.5 a4 b4 b4 c5 b4:1.5 a4:.5 g4",95,2),
("cancan","رقصة الكان كان، أوفنباخ","c4:2 d4:.5 f4:.5 e4:.5 d4:.5 g4 g4 g4:.5 a4:.5 e4:.5 f4:.5 d4 d4 d4:.5 f4:.5 e4:.5 d4:.5 c4:.5 c5:.5 b4:.5 a4:.5 g4:.5 f4:.5 e4:.5 d4:.5 c4",190,1),
("bra","تهويدة برامز","e4:.5 e4:.5 g4:1.5 e4:.5 e4:.5 g4:2 e4:.5 g4:.5 c5 b4:1.5 a4:.5 a4 g4:2",90,2)]
need=[(i,n.split(':')[0]) for i,_,s,_ in I for n in s.split()]+[(None,n.split(':')[0]) for _,_,s,_,_ in T for n in s.split() if n[0]!='r']
tins={0:'acoustic_grand_piano',1:'music_box',2:'violin'}
allneed={(i,n) for i,n in need if i}|{('acoustic_grand_piano',n) for i,n in need if i is None}
with cf.ThreadPoolExecutor(12) as ex:
    def f(t):
        try: note(*t); return None
        except Exception as e: return t
    print('missing notes',[x for x in ex.map(f,allneed) if x])
qi=[[],[],[]]; qt=[[],[],[]]; qc=[[],[],[]]
for ins,a,s,l in I: put('i'+ins[:9],tune(ins,s,135)); qi[l].append(q('i'+ins[:9],'وش الآلة؟',a))
for k,a,s,bpm,l in T: put('t'+k,tune('acoustic_grand_piano',s,bpm)); qt[l].append(q('t'+k,'وش اسم هاللحن؟',a))
wb=load(get(SF+'woodblock-mp3/C5.mp3','c/wb.mp3'))[:int(.25*SR)]; bell=load(get(SF+'tinkle_bell-mp3/C5.mp3','c/tb.mp3'))[:int(.3*SR)]
for l,(lo_,hi_,g) in enumerate([(5,10,(.35,.6)),(10,17,(.2,.45)),(17,27,(.12,.32))]):
    for j,n in enumerate(random.sample(range(lo_,hi_),min(6 if l==0 else 7,hi_-lo_)) if hi_-lo_>=6 else range(lo_,hi_)):
        t=.1; out=np.zeros(int(14*SR)); s=wb if j%2 else bell
        for _ in range(n): i=int(t*SR); out[i:i+len(s)]+=s*random.uniform(.7,1); t+=random.uniform(*g)
        out=out[:int((t+.4)*SR)]; put(f'n{l}{j}',out,'32k'); qc[l].append(q(f'n{l}{j}','كم دقة سمعت؟',n))
json.dump({'a':qa,'h':qh,'i':qi,'t':qt,'c':qc},open('snd-q.json','w'),ensure_ascii=False)
open('pack-snd.js','w').write('/* أصوات بصيغة mp3 مضغوطة base64. الحقوق في CREDITS.md */\nconst SND='+json.dumps(P,separators=(',',':')).replace('","','",\n"')+';\n')
open('snd-credits.md','w').write('\n'.join(f'- {ok[k][0]} [{ok[k][1]}]' for k in sorted(use)))
print(len(P),os.path.getsize('pack-snd.js')//1024,'KB',[[len(l) for l in x] for x in(qa,qh,qi,qt,qc)],'used',len(use),[c for c in cats if len(clip[c])<2])
