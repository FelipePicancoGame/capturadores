# pintura com volume: cada peca vira uma imagem com luz de cima, meio-tom, sombra e brilho, como no retrato oficial
import numpy as np,io,base64,subprocess,hashlib,re
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as gf
import d2
H=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def rampa(st):
    x=np.array([a for a,_ in st]);c=np.array([H(b) for _,b in st]);return lambda v:np.stack([np.interp(v,x,c[:,i]) for i in range(3)],-1)
RV=dict(
 R=[(-1,'#6d0207'),(-.35,'#8c0309'),(-.1,'#a80409'),(.08,'#c6070c'),(.3,'#e60d0e'),(.55,'#fb1410'),(.78,'#ff2414'),(.9,'#ff5a26'),(.965,'#ff9a52'),(1,'#ffcf94')],
 F=[(-1,'#4d0105'),(-.1,'#740308'),(.1,'#8e040a'),(.45,'#b2080d'),(.8,'#c40f10'),(1,'#e0401f')],
 W=[(-1,'#6d0209'),(-.1,'#8f0410'),(.1,'#ab0613'),(.4,'#cf0c19'),(.6,'#de111d'),(.85,'#f0301f'),(1,'#ff8a4e')],
 C=[(-1,'#a8764a'),(-.2,'#c79a68'),(.1,'#dcb482'),(.35,'#f0d3a4'),(.6,'#fae5bf'),(1,'#fff6e0')],
 K=[(-1,'#8f8fa8'),(-.1,'#b9b9cc'),(.2,'#dcdce8'),(.45,'#ffffff'),(1,'#ffffff')])
RV={k:rampa(v) for k,v in RV.items()};NM={id(d2.R):'R',id(d2.F):'F',id(d2.W):'W',id(d2.C):'C',id(d2.K):'K'}
CA={};LX,LY,LZ=-.30,-.74,.60
def mask(d,x0,y0,w,h):
    s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {h}" width="{w}" height="{h}"><path d="{d}" fill="#fff"/></svg>'
    p=subprocess.run(['rsvg-convert','-f','png'],input=s.encode(),stdout=subprocess.PIPE,check=True).stdout;return np.array(Image.open(io.BytesIO(p)).convert('RGBA'))[...,3]/255.
def cor(d,nome,raio,plano=0):
    k=(d,nome,raio,plano)
    if k in CA:return CA[k]
    n=np.array([float(v) for v in re.findall(r'-?\d+\.?\d*',d)]);X=n[0::2];Y=n[1::2];x0,y0=int(X.min())-12,int(Y.min())-12;w,h=int(X.max())-x0+12,int(Y.max())-y0+12
    m=mask(d,x0,y0,w,h);D=edt(m>.5);r=min(raio,max(6,D.max()));t=np.clip(D/r,0,1);Z=np.sqrt(np.clip(1-(1-t)**2,0,1))*r;Z=gf(Z,2.2)
    gy,gx=np.gradient(Z);nz=1/np.sqrt(1+gx*gx+gy*gy);l=(-gx*nz*LX-gy*nz*LY+nz*LZ)
    yy=np.linspace(0,1,h)[:,None];l=l+(.10-.24*yy)*(1-plano)          # mais claro em cima, mais escuro embaixo
    l=gf(l,1.6);s=np.where(l<.12,l-.10,l)                              # degrau de sombra de desenho
    s=gf(s,1.0);c=RV[nome](s);borda=np.clip(D/7,0,1)[...,None];c=c*(.80+.20*borda)
    im=Image.fromarray(np.dstack([np.clip(c,0,255),np.full(m.shape,255.)]).astype('uint8'),'RGBA');b=io.BytesIO();im.save(b,'PNG',compress_level=1)
    CA[k]=(x0,y0,w,h,base64.b64encode(b.getvalue()).decode());return CA[k]
def part(P,c,lw=9,sh=(0,0),luz=(),sombra=(),risco=(),rl=3.4,extra='',soft=True,raio=46,plano=0):
    d2._n[0]+=1;i='c%d'%d2._n[0];d=P if isinstance(P,str) else d2.sp(P);x,y,w,h,b=cor(d,NM[id(c)],raio,plano)
    o=[f'<clipPath id="{i}"><path d="{d}"/></clipPath><g clip-path="url(#{i})"><image x="{x}" y="{y}" width="{w}" height="{h}" href="data:image/png;base64,{b}"/>']
    for q in sombra:o.append(f'<path d="{d2.sp(q)}" fill="{c["d"]}" opacity=".45" filter="url(#b2)"/>')
    for q in luz:
        cx,cy=sum(p[0] for p in q)/len(q),sum(p[1] for p in q)/len(q)
        o.append(f'<path d="{d2.sp(q)}" fill="#ff7a3a" opacity=".55" filter="url(#b2)"/><path d="{d2.sp(q)}" fill="#ffd8a4" opacity=".95" transform="translate({cx:.1f} {cy:.1f}) scale(.5 .62) translate({-cx:.1f} {-cy:.1f})" filter="url(#b1)"/>')
    for q in risco:o.append(f'<path d="{d2.sp(q,False)}" fill="none" stroke="{c["d"]}" stroke-width="{rl}" stroke-linecap="round" opacity=".75"/>')
    o.append(extra+'</g>');o.append(f'<path d="{d}" fill="none" stroke="{d2.INK}" stroke-width="{lw*.86:.1f}" stroke-linejoin="round"/>');return ''.join(o)
d2.part=part
