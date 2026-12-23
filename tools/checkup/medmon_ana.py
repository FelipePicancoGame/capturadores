import json,sys,statistics as st
R=json.load(open(sys.argv[1]+'/med.json'));G=.60*150+33*1.15
def m(e,i):
    v=[x[i] for x in e['ms'] if x];return st.median(v) if v else None
for sp,r in R.items():
    base=r['idle@s'];H=lambda e:(m(e,3)-m(e,1)) if m(e,3) is not None else None
    hw=H(r['walk@s']);out=[]
    if hw is None:print(sp,'NADA');continue
    for k,e in r.items():
        if m(e,3) is None:out.append(k+':VAZIO');continue
        f=m(e,3)-G+(11.4 if 'costas' in k else 0);h=H(e);fl=[]
        if abs(f)>5:fl.append('pe%+d'%f)
        ys=[x[3] for x in e['ms'] if x];cs=[x[4] for x in e['ms'] if x]
        if k[:4]=='walk':
            if max(ys)-min(ys)>9:fl.append('salta%d'%(max(ys)-min(ys)))
            if max(cs)-min(cs)>9:fl.append('lado%d'%(max(cs)-min(cs)))
            if not '/w' and 0:pass
        q=h/H(base) if H(base) else 1
        if k[:6]!='attack' and k[:6]!='damage' and (q>1.22 or q<.8):fl.append('tam%.2f'%q)
        c=m(e,4)-75
        if abs(c)>9:fl.append('centro%+d'%c)
        if fl:out.append(k+':'+','.join(fl))
    # repetidos: direcao caindo em outra arte
    w={d:r['walk@'+d]['used'].split('#')[0] for d in ['s','se','e','ne','n','nw','w','sw']}
    same=[d for d in w if d!='s' and w[d]==w['s']]
    noan=[d for d in w if len(set(map(str,r['walk@'+d]['ms'])))<3]
    print(sp,'|',' '.join(out),'| walk=frente:',','.join(same),'| sem mov:',','.join(noan))
