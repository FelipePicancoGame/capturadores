
from bra import *
import os
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
os.makedirs('q',exist_ok=True);J=[]
for i in range(12):
    t=i/12*2*PI
    J+=[(frente(t),f'q/s_{i:02d}'),(costas(t),f'q/n_{i:02d}'),(lado(t),f'q/e_{i:02d}'),(lado(t,1,True),f'q/w_{i:02d}')]
with ThreadPoolExecutor(2) as ex:list(ex.map(lambda a:save(a[0],a[1],512),J))
C=Image.new('RGBA',(6*300,900),'#6b8a5e')
for r,d in enumerate('sen'):
    for i in range(6):C.alpha_composite(Image.open(f'q/{d}_{i*2:02d}.png').resize((300,300),1),(i*300,r*300))
C.convert('RGB').save('v2.png')
f=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
W,H=1180,900;fr=[];A='/home/claude/capturadores/'
ref=Image.open(A+'assets/lt1/brasalor_frente.webp').convert('RGBA');ref=ref.resize((int(ref.width*1.3),int(ref.height*1.3)),1)
bg=Image.open(A+'assets/cenarios/bg_campo.webp').convert('RGBA');print(bg.size);bw=bg.resize((W,int(bg.height*W/bg.width)),1)
fw=Image.open(A+'blobs/154199bf5a76725f3a68d6d9877df6d1.webp').convert('RGBA');fe=Image.open(A+'assets/anim/fagulho_e_walk.webp').convert('RGBA');ft=[(fw,8),(fe,10)]
q=lambda n:Image.open(n).convert('RGBA')
for t in range(12):
    I=Image.new('RGBA',(W,H),'#6b8a5e');d=ImageDraw.Draw(I)
    d.rectangle([0,0,W,46],fill='#1c2230');d.text((14,10),'TESTE 3: Brasalor desenhado pelo Claude, com pintura e passo novos',font=f(22),fill='white')
    d.text((60,58),'Retrato oficial',font=f(17),fill='white');I.alpha_composite(ref,(16,96))
    for i,(k,n) in enumerate([('s','de frente'),('e','de lado'),('n','de costas')]):
        I.alpha_composite(q(f'q/{k}_{t:02d}.png').resize((330,330),1),(275+i*300,76));d.text((390+i*300,58),n,font=f(17),fill='white')
    gy=430;h=H-gy;I.paste(bw.crop((0,max(0,bw.height-h),W,max(0,bw.height-h)+h)),(0,gy))
    d.rectangle([0,gy,W,gy+30],fill='#1c2230');d.text((14,gy+5),'No cenário do jogo, ao lado do Fagulho que já está no jogo',font=f(16),fill='white')
    y0=650
    for i,(im,n) in enumerate(ft):
        w=im.width//n;k=int(t*n/12);I.alpha_composite(im.crop((k*w,0,k*w+w,im.height)).resize((150,150*im.height//w),1),(30+i*150,y0+70))
    for i,k in enumerate('senw'):I.alpha_composite(q(f'q/{k}_{t:02d}.png').resize((215,215),1),(330+i*205,y0-5))
    fr.append(I.convert('RGB'))
fr[2].save('g.png')
P=fr[0].quantize(200);[None]
fr2=[x.quantize(palette=P,dither=0) for x in fr]
fr2[0].save('/home/claude/loja_fotos/Brasalor desenhado teste 3.gif',save_all=True,append_images=fr2[1:],duration=80,loop=0)
