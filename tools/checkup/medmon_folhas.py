import json,sys
from PIL import Image,ImageDraw
d=sys.argv[1];R=json.load(open(d+'/med.json'));L=list(R);c=150;rows=list(next(iter(R.values())))
cols=[('walk@s',2),('walk@se',2),('walk@e',2),('walk@ne',2),('walk@n',2),('walk@nw',2),('walk@w',2),('walk@sw',2),('idle@s',0),('idle@e',0),('idle@n',0),('idle@w',0),('attack@s',0),('attack@s',4),('idle@costas',0),('attack@costas',4)]
sel=[x for x in L]
for p in range(0,len(sel),10):
    g=sel[p:p+10];im=Image.new('RGB',(90+len(cols)*110,20+len(g)*125),'#222');dr=ImageDraw.Draw(im)
    for i,(k,f) in enumerate(cols):dr.text((95+i*110,4),k+' '+str(f),fill='white')
    for j,s in enumerate(g):
        A=Image.open(f'{d}/{s}.jpg');dr.text((3,60+j*125),s,fill='yellow')
        for i,(k,f) in enumerate(cols):
            y=rows.index(k)*c;im.paste(A.crop((f*c+20,y+15,f*c+130,y+138)),(90+i*110,20+j*125))
    im.save(f'{d}/_res{p//10}.jpg',quality=88)
