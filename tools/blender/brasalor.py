torso=blob('torso',[ell((0,.05,2.55),(1.45,1.2,1.45)),ell((0,.05,4.1),(1.08,.85,1.1)),cone((0,.08,4.6),(0,.02,6.0),.8,.62)],(-1.9,-1.6,.7),(1.9,1.7,6.9),RED,k=.5)
decal('belly','torso',[(362,350),(454,350),(466,440),(486,510),(514,595),(518,680),(486,750),(410,792),(332,750),(300,680),(304,595),(332,510),(350,440)],CREAM,off=.03,smoothit=2)
for y,w,b_ in((412,46,10),(478,56,12),(542,74,14),(606,98,14),(672,104,16)):
    decal('l%d'%y,'torso',stroke([(408+w*t,y+b_*(1-t*t)-2) for t in [i/8-1 for i in range(17)]],3.2),LINE,off=.05,s=.05)
HP=(0,.05,5.7)
head=blob('head',[ell((0,0,6.82),(1.4,1.2,1.24)),ell((0,-.72,6.36),(.74,.58,.42)),ell((-1.5,-.15,6.5),(.3,.3,.29)),ell((1.5,-.15,6.5),(.3,.3,.29)),ell((-1.22,-.2,6.08),(.32,.32,.3)),ell((1.22,-.2,6.08),(.32,.32,.3))],(-2.1,-1.8,5.2),(2.1,1.6,8.5),RED,k=.16,step=.06,pivot=HP)
EYE=[(300,188),(330,206),(358,228),(366,256),(362,283),(340,281),(318,262),(306,235)]
for s,f in((-1,lambda p:p),(1,mir)):
    decal('eye','head',f(EYE),BLACK,off=.03,s=.05)
    decal('ew','head',f(elp(333,224,11,18,-12)),WF,off=.055,s=.05);decal('ew2','head',f(elp(355,263,6.5,14,-6)),WF,off=.055,s=.05)
    decal('ec','head',f([(309,232),(322,246),(334,268),(318,256)]),CREAM,off=.05,s=.05)
    decal('br','head',f(stroke([(318,170),(340,170),(362,184),(376,204)],11)),GLOW,off=.03,s=.05)
    decal('no','head',f(elp(388,293,9,5,35)),BLACK,off=.03,s=.04)
decal('mou','head',[(x,y-10) for x,y in [(317,306),(332,304),(352,318),(380,334),(408,340),(436,334),(464,318),(484,304),(499,306),(495,328),(470,346),(440,358),(408,363),(376,358),(346,346),(321,328)]],CREAM,off=.07,s=.05,smoothit=1)
decal('mol','head',stroke([(x,y-10) for x,y in [(326,306),(352,320),(380,335),(408,341),(436,335),(464,320),(490,306)]],5),BLACK,off=.10,s=.05)
decal('mol2','head',stroke([(x,y-10) for x,y in [(322,330),(346,347),(376,359),(408,364),(440,359),(470,347),(494,330)]],6),BLACK,off=.10,s=.05)
EAR=[(232,2),(290,34),(338,80),(372,128),(330,190),(268,214),(230,170),(206,110),(203,40),(212,8)];INN=[(230,26),(262,56),(290,104),(298,150),(284,172),(250,150),(228,108),(219,60)]
EARS=[];WINGS=[];ARMS=[];LEGS=[]
for s,f in((-1,lambda p:p),(1,mir)):
    pv=(s*.85,.1,7.6);e=puff('ear%d'%s,f(EAR),.3,lambda x,y,z:Vector((x,y+.12+max(0,(z-7.6))*.12,z)),RED,head,Vector(pv),s=.055);e.location=Vector(pv)-Vector(HP);EARS.append((e,s))
    decal('inn%d'%s,'ear%d'%s,f(INN),DK,off=.03,s=.06,smoothit=1)
    W=[(2,464),(50,388),(128,342),(232,338),(256,368),(262,404),(322,424),(330,470),(286,470),(244,530),(182,500),(116,532),(92,472),(44,452)]
    pw=(s*.95,.75,4.6);pl=lambda x,y,z:Vector((x,y+.75+max(0,abs(x)-1)*.42,z))
    w=puff('wing%d'%s,f(W),.13,pl,WING,body,Vector(pw),smoothit=1);WINGS.append((w,s))
    bone=[(300,440),(262,415),(248,372),(215,350),(130,352),(56,398),(10,455)]
    bp=spline([pl(P(*q)[0],0,P(*q)[1]) for q in f(bone)],5);b_=tube('bone',bp,[.2*(1-.75*i/len(bp)) for i in range(len(bp))],RED,w,Vector((0,0,0)));b_.location=-Vector(pw)
    hp=spline([pl(P(*q)[0],0,P(*q)[1]) for q in f([(122,356),(118,318),(146,286),(180,284),(202,302),(188,304)])],5);h_=tube('horn',hp,[.26*(1-i/len(hp))**.7+.02 for i in range(len(hp))],CREAM,w,Vector((0,0,0)));h_.location=-Vector(pw)
    for ln in([(228,372),(168,430),(122,520)],[(240,378),(226,440),(240,522)]):decal('v','wing%d'%s,f(stroke(ln,4)),DK,off=.03,s=.06)
    pa=(s*1.05,.0,4.35);a=blob('arm%d'%s,[ell((s*1.12,.0,4.2),(.5,.5,.6)),cone((s*1.2,-.1,4.1),(s*1.2,-.45,3.55),.48,.5),cone((s*1.2,-.45,3.55),(s*.82,-1.05,3.45),.46,.4)],(min(s*.2,s*2),-1.8,2.7),(max(s*.2,s*2),.8,5.1),RED,k=.2,step=.06,pivot=pa)
    ARMS.append((a,s))
    for cx,cy,cz in((s*1.0,-1.32,3.14),(s*.72,-1.42,3.18),(s*.52,-1.28,3.3)):
        c=blob('cl',[ell((cx,cy,cz),(.14,.17,.24))],(cx-.3,cy-.3,cz-.4),(cx+.3,cy+.3,cz+.4),WHITE,step=.05,outline=.04);c.parent=a;c.location=-Vector(pa)
    pg=(s*1.1,.1,2.5);g_=blob('leg%d'%s,[ell((s*1.22,.1,2.15),(.86,1.02,1.22)),cone((s*1.36,.1,1.4),(s*1.38,.0,.55),.55,.44),ell((s*1.42,-.4,.36),(.62,.86,.36))],(min(s*.1,s*2.4),-1.7,-.1),(max(s*.1,s*2.4),1.5,3.7),RED,k=.25,step=.065,pivot=pg);LEGS.append((g_,s))
    for dx in(-.42,0,.42):
        cx,cy,cz=s*1.42+dx,-1.2+abs(dx)*.3,.24
        c=blob('toe',[ell((cx,cy,cz),(.18,.26,.23))],(cx-.35,cy-.4,cz-.35),(cx+.35,cy+.4,cz+.35),WHITE,step=.05,outline=.04);c.parent=g_;c.location=-Vector(pg)
TP=(0,.9,1.9);A2=Vector((-.72,.69,0))
tp=spline([Vector((0,.7,1.9)),Vector((-.35,1.25,1.25)),A2*2.1+Vector((0,.35,1.0)),A2*3.1+Vector((0,.3,1.6)),A2*3.5+Vector((0,.3,2.6)),A2*3.1+Vector((0,.3,3.4)),A2*2.4+Vector((0,.3,3.5)),A2*2.05+Vector((0,.3,3.0)),A2*2.4+Vector((0,.3,2.75))],7)
N=len(tp);tail=tube('tail',tp,[(.85*(1-i/N)**.62+.07) for i in range(N)],RED,body,Vector(TP),n=22)
def pose(ph,walk=True):
    s1=math.sin(ph);A=1 if walk else 0
    body.location=(0,0,.10*A*abs(math.cos(ph))+.0);body.rotation_euler=(0,.045*A*s1,.07*A*s1)
    head.rotation_euler=(.03*A*math.cos(2*ph),-.05*A*s1,-.05*A*s1)
    for g_,s in LEGS:
        q=ph+(0 if s<0 else math.pi);sw=math.sin(q);lift=max(0,-math.cos(q));g_.rotation_euler=(.42*A*sw,0,0);g_.location=Vector((s*1.1,.1,2.5+.42*A*lift*lift))
    for a,s in ARMS:a.rotation_euler=(-.30*A*math.sin(ph+(0 if s<0 else math.pi)),0,0)
    for w,s in WINGS:w.rotation_euler=(0,s*(.10-.20*(.5+.5*math.sin(2*ph))),s*.12*math.sin(2*ph))
    for e,s in EARS:e.rotation_euler=(.10*A*math.cos(2*ph+.6),s*.05*math.sin(2*ph),0)
    tail.rotation_euler=(.05*math.cos(2*ph),0,.16*math.sin(ph))
