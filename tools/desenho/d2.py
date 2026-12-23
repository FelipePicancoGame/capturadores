import math,subprocess,os
INK='#1b080b'
R=dict(b='#ee1216',s='#b3050f',d='#84030c',l='#ff4a26',h='#ffb070')
F=dict(b='#b9080f',s='#8a030c',d='#650209',l='#cf1a18',h='#d8452c')   # partes de tras
W=dict(b='#d30d1a',s='#a00613',d='#7a030d',l='#e8202a',h='#ff6a48')
C=dict(b='#f8dfb4',s='#e3b983',d='#c08f5c',l='#fff0d2',h='#fffaf0')
K=dict(b='#ffffff',s='#c3c3d4',d='#9a9ab0',l='#ffffff',h='#ffffff')
def sp(P,closed=True,t=.5):
    "curva suave; ponto com 3o valor = canto"
    n=len(P);o=[]
    g=lambda i:P[i%n] if closed else P[max(0,min(n-1,i))]
    o.append('M%.1f %.1f'%P[0][:2])
    for i in range(n if closed else n-1):
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2);k=t/3*2
        c1=b[:2] if len(b)>2 else (b[0]+(c[0]-a[0])*k/2,b[1]+(c[1]-a[1])*k/2)
        c2=c[:2] if len(c)>2 else (c[0]-(d[0]-b[0])*k/2,c[1]-(d[1]-b[1])*k/2)
        o.append('C%.1f %.1f %.1f %.1f %.1f %.1f'%(*c1,*c2,*c[:2]))
    return ' '.join(o)+('Z' if closed else '')
el=lambda x,y,rx,ry,a=0:[(x+math.cos(t)*rx*math.cos(a)-math.sin(t)*ry*math.sin(a),y+math.cos(t)*rx*math.sin(a)+math.sin(t)*ry*math.cos(a)) for t in [i/12*2*math.pi for i in range(12)]]
def tubo(P,r):
    A=[];B=[];n=len(P)
    for i in range(n):
        a,b=P[max(0,i-1)],P[min(n-1,i+1)];dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy) or 1
        A.append((P[i][0]-dy/L*r[i],P[i][1]+dx/L*r[i]));B.append((P[i][0]+dy/L*r[i],P[i][1]-dx/L*r[i]))
    return A+B[::-1]
_n=[0]
def part(P,c,lw=9,sh=(-14,-20),luz=(),sombra=(),risco=(),rl=3.4,extra='',soft=True):
    _n[0]+=1;i='c%d'%_n[0];d=P if isinstance(P,str) else sp(P)
    o=[f'<clipPath id="{i}"><path d="{d}"/></clipPath><path d="{d}" fill="{c["s"]}"/><g clip-path="url(#{i})">']
    o.append(f'<path d="{d}" fill="{c["b"]}" transform="translate({sh[0]} {sh[1]})"/>')
    if soft:o.append(f'<path d="{d}" fill="none" stroke="{c["d"]}" stroke-width="26" opacity=".35" transform="translate({-sh[0]*.6:.0f} {-sh[1]*.6:.0f})" filter="url(#bl)"/>')
    for q in sombra:o.append(f'<path d="{sp(q)}" fill="{c["s"]}"/>')
    for q in luz:o.append(f'<path d="{sp(q)}" fill="{c["l"]}" opacity=".75" filter="url(#b2)"/><path d="{sp(q)}" fill="{c["h"]}" transform="translate({sum(p[0] for p in q)/len(q):.1f} {sum(p[1] for p in q)/len(q):.1f}) scale(.55) translate({-sum(p[0] for p in q)/len(q):.1f} {-sum(p[1] for p in q)/len(q):.1f})" filter="url(#b1)"/>')
    for q in risco:o.append(f'<path d="{sp(q,False)}" fill="none" stroke="{c["d"]}" stroke-width="{rl}" stroke-linecap="round" opacity=".8"/>')
    o.append(extra+'</g>');o.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{lw}" stroke-linejoin="round"/>');return ''.join(o)
fl=lambda P,c:f'<path d="{sp(P)}" fill="{c}"/>'
ln=lambda P,w=6,c=INK:f'<path d="{sp(P,False)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def g(inner,rot=0,px=0,py=0,dx=0,dy=0,sx=1,sy=1):return f'<g transform="translate({dx:.2f} {dy:.2f}) rotate({rot:.2f} {px} {py}) translate({px} {py}) scale({sx:.3f} {sy:.3f}) translate({-px} {-py})">{inner}</g>'
def garra(x,y,a=0,s=1):
    return g(part([(x-15*s,y-16*s),(x+2*s,y-22*s),(x+17*s,y-12*s),(x+17*s,y+8*s),(x+2*s,y+21*s),(x-14*s,y+10*s)],K,7,(-3,-7),soft=False),a,x,y)
def svg(inner,vb,flip=False):
    x,y,w,h=vb;t=f'<g transform="translate({2*x+w} 0) scale(-1 1)">{inner}</g>' if flip else inner
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}"><defs><filter id="bl" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="9"/></filter><filter id="b2" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="7"/></filter><filter id="b1" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.5"/></filter></defs>{t}</svg>'
def save(s,f,px):
    open(f+'.svg','w').write(s);subprocess.run(['rsvg-convert','-w',str(px),'-h',str(px),f+'.svg','-o',f+'.png'],check=True)
