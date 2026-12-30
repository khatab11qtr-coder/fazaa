import json,re
M='/home/claude/media/h2.txt'; t=open(M).read()
def r(a,b):
    global t
    assert a in t,a; t=t.replace(a,b,1)
r("مين الهداف اللي سجل لقطر أكثر أهدافه الدولية؟","مين هداف منتخب قطر التاريخي؟")
r("مين اللي راح من برشلونة لريال مدريد سنة 2000 ورموا عليه راس خنزير؟","مين النجم اللي راح من برشلونة لريال مدريد سنة 2000؟")
r("مين الملقب بفريد الأطرش؟ أي لقب؟|ملك العود","مين المطرب الملقب بملك العود؟|فريد الأطرش")
r("ليلة 14 رمضان، أو 15 بالكلام الدارج","ليلة 14 رمضان")
r("في أي سنة هجرية أو ميلادية تولى المؤسس الحكم؟|1878 ميلادي","في أي سنة ميلادية تولى المؤسس الحكم؟|1878")
r("وش اسم مجلس الشعب في الكويت؟|مجلس الأمة","وش عملة البحرين؟|الدينار البحريني")
r("وش أعلى جزء تصله الأنوار القطبية، أي طبقة؟|الغلاف الحراري (الثيرموسفير)","وش الاسم الثاني للأنوار الملونة عند القطب؟|الشفق القطبي")
r("ساعة، مشط، منشار|ساعة لها عقارب والباقي أسنان، يعني أدوات فيها أجزاء بأسماء أعضاء","مشط، منشار، ترس|كلها لها أسنان")
r("أيرلندا، إيطاليا، ساحل العاج|أعلامهم فيها أخضر وأبيض وبرتقالي أو أحمر بالطول","فرنسا، إيطاليا، بلجيكا|أعلامهم 3 خطوط بالطول")
r("شامبانيا، موكا، كولونيا|كلها مسماة على أماكن","موكا، كولونيا، كشمير|كلها أسماء أماكن")
r("ياسمين، روز، ليلى (ليلك)","ياسمين، روز، نرجس")
wrap={'إنجليزي عربي':'وش معنى \u2066%s\u2069؟','مفرد وجمع':'وش %s؟'}
C=[];cur=None
for l in t.split('\n'):
    if l.startswith('#'):
        p=[x.strip() for x in l[1:].split('|')]+['']; cur=[p[0],p[1],p[2],p[3],[[],[],[]]]; C.append(cur)
    elif l.strip():
        q=[x.strip() for x in l[2:].split(' ~ ')]
        if cur[0] in wrap: q=[wrap[cur[0]]%x.split('|')[0]+'|'+x.split('|',1)[1] for x in q]
        cur[4][{'2':0,'4':1,'6':2}[l[0]]]=q
P='/home/claude/repo/fazaa/web/questions.js'; s=open(P).read(); names=set(re.findall(r'^\{n:"([^"]*)"',s,re.M)); old=set(re.findall(r'"([^"|]+)\|',s)); n=0
rows=[]
for a,b,g,k,q in C:
    assert a not in names,a
    for lv in q:
        assert len(lv)>=3,(a,lv)
        for x in lv:
            n+=1; f=x.split('|')
            assert len(f)==(1 if k in('act','draw','fast') else 2) and all(f),(a,x)
    q=[[x for x in lv if not(k=='' and x.split('|')[0] in old)] for lv in q]
    assert all(len(l)>=3 for l in q),(a,[len(l) for l in q])
    rows.append('{n:%s,s:%s,g:%s%s,q:[\n%s]}'%(*[json.dumps(x,ensure_ascii=False) for x in(a,b,g)],f",k:'{k}'" if k else '',',\n'.join(json.dumps(l,ensure_ascii=False,separators=(',',':')) for l in q)))
i=s.rindex('\n];\nconst SRC'); s=s[:i]+',\n'+',\n'.join(rows)+s[i:]; open(P,'w').write(s); print(len(C),'cats',n,'q')
