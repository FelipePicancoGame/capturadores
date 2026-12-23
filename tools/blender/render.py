import sys;sys.argv=sys.argv
exec(open('mon.py').read())
cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=11.2;co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co
el=math.radians(6);co.location=(0,-30*math.cos(el),4.75+30*math.sin(el));co.rotation_euler=(math.pi/2-el,0,0)
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=24;S.cycles.use_denoising=False;S.cycles.transparent_max_bounces=48;S.cycles.max_bounces=1;S.render.film_transparent=True;S.view_settings.view_transform='Standard'
S.render.resolution_x=S.render.resolution_y=RES;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
import os;os.makedirs(OUTD,exist_ok=True)
# direcoes: rotacao do bicho em volta do eixo z (olhando pra -y = sul)
ROT=dict(s=0,se=45,e=90,ne=135,n=180,nw=225,w=270,sw=315)
for d in DIRS:
    root.rotation_euler=(0,0,math.radians(ROT[d]))
    for f in FR:
        pose(f/12*2*math.pi,WALK);S.render.filepath=f'{OUTD}/{d}_{f:02d}.png';bpy.ops.render.render(write_still=True)
