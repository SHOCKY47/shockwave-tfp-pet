#!/usr/bin/env python3
"""V3.6: animate approved 05 artwork, not a recolor of old artwork.
Uses deterministic bitmap rigging; host state logic and V3.5 timing untouched.
"""
from pathlib import Path
import ast,inspect,textwrap,json,math,zipfile,shutil,os
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,features
import build_native_v35 as baseline
import build_option05_v2_animations as v2
import slice_option05_parts as slicer
ROOT=Path(__file__).resolve().parents[1]
STYLE=os.environ.get('SHOCKWAVE_MATERIAL','05')
assert STYLE in ('04','05','06')
LABEL={'04':'04 旧化金属','05':'05 深海军蓝','06':'06 深靛蓝'}[STYLE]
SRC=ROOT/('src/material-v36-'+STYLE)
IDENT=f'shockwave-tfp-v36-{STYLE}-material-360'
OUT=ROOT/'dist/codex-pet-v36-native'/IDENT
PRE=ROOT/('dist/v36-material360-preview' if STYLE=='05' else f'dist/v36-material{STYLE}-360-preview')
W,H=666,720
TAU=math.tau
resize=baseline.resize

def clean(im):
 a=np.array(im.convert('RGBA'));a[a[:,:,3]==0,:3]=0
 return Image.fromarray(a)

def fit(im,size):
 box=im.getbbox();im=im.crop(box);scale=min(size[0]/im.width,size[1]/im.height)
 return resize(im,(round(im.width*scale),round(im.height*scale)))

def blank():return Image.new('RGBA',(W,H))
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def shifted(im,dx,dy):return im.transform(im.size,Image.Transform.AFFINE,(1,0,-dx,0,1,-dy),Image.Resampling.BICUBIC)

def mesh(im,displace,step=20):
 cells=[]
 for y in range(0,H,step):
  for x in range(0,W,step):
   x1=min(W,x+step);y1=min(H,y+step)
   pts=[]
   for px,py in [(x,y),(x,y1),(x1,y1),(x1,y)]:
    dx,dy=displace(px,py);pts.extend([px-dx,py-dy])
   cells.append(((x,y,x1,y1),tuple(pts)))
 return im.transform((W,H),Image.Transform.MESH,cells,Image.Resampling.BICUBIC)

def optic(im,gaze=0,blink=0):
 # Reference lens coordinates measured in approved 1206x1304 source.
 cx,cy=395/1206*W,{'04':377,'05':382,'06':371}[STYLE]/1304*H;r=78/1206*W
 out=im.copy()
 if abs(gaze)>1e-6:
  patch=im.crop((int(cx-r-2),int(cy-r-2),int(cx+r+3),int(cy+r+3)))
  yy,xx=np.mgrid[0:patch.height,0:patch.width];rad=np.sqrt((xx-patch.width/2)**2+(yy-patch.height/2)**2)
  mask=Image.fromarray(np.uint8(np.clip((r-rad)/12,0,1)*255))
  out.paste(shifted(patch,gaze*14,0),(int(cx-r-2),int(cy-r-2)),mask)
 if blink>0:
  clip=Image.new('L',(W,H));dc=ImageDraw.Draw(clip);dc.ellipse((cx-r,cy-r,cx+r,cy+r),fill=255)
  lids=blank();d=ImageDraw.Draw(lids);top=cy-r+2*r*.60*blink;bot=cy+r-2*r*.40*blink
  d.rectangle((cx-r-2,cy-r-2,cx+r+2,top),fill=((76,51,107,255) if STYLE=='04' else (24,30,65,255) if STYLE=='06' else (24,41,65,255)))
  d.rectangle((cx-r-2,bot,cx+r+2,cy+r+2),fill=((55,37,77,255) if STYLE=='04' else (20,23,50,255) if STYLE=='06' else (20,32,50,255)))
  for y,k in [(top,-1),(bot,1)]:
   d.line((cx-r,y,cx+r,y),fill=(7,13,23,255),width=3)
   d.line((cx-r,y+k*3,cx+r,y+k*3),fill=(80,108,142,255),width=2)
  a=np.array(lids);a[:,:,3]=np.uint8(a[:,:,3].astype(np.uint16)*np.array(clip)//255);out.alpha_composite(Image.fromarray(a))
 return out

def badge(im,text,alpha=255,red=False):
 out=im.copy();layer=blank();d=ImageDraw.Draw(layer)
 box=(160,2,510,53);edge=(255,85,105,alpha) if red else (164,140,208,alpha)
 d.rounded_rectangle(box,radius=14,fill=(15,23,38,alpha),outline=edge,width=2)
 d.text((335,27),text,font=v2.load_font(29),anchor='mm',fill=(255,190,199,alpha) if red else (223,229,245,alpha))
 out.alpha_composite(layer);return out

def make_rig(robot,tank):
 # Keep existing five-beat choreography, use 2x new material textures in every part.
 stage=resize(robot,(768,832));stage.crop((44,56,724,816)).save(SRC/'_hires_robot.png')
 t=resize(tank,(720,640));t.save(SRC/'_hires_tank.png')
 tree=ast.parse(Path(slicer.__file__).read_text());fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='main')
 end=next(i for i,x in enumerate(fn.body) if isinstance(x,ast.For))
 fn.body=fn.body[:end]+[ast.Return(value=ast.Name(id='parts',ctx=ast.Load()))]
 scope=dict(vars(slicer));scope['EXT_DIR']=str(SRC)
 scope['poly_mask']=lambda size,pts:slicer.poly_mask(size,[(x*2,y*2) for x,y in pts])
 scope['subtract_polys']=lambda mask,holes:slicer.subtract_polys(mask,[[(x*2,y*2) for x,y in pts] for pts in holes])
 exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),'material-slice','exec'),scope)
 parts=scope['main']()
 rig=object.__new__(v2.Option05Rig);rig.parts=parts
 rig.hires_robot=Image.open(SRC/'_hires_robot.png').convert('RGBA');rig.hires_tank=t
 code=textwrap.dedent(inspect.getsource(v2.Option05Rig.render_mechanical_transform_frame))
 code=code.replace('return c.resize((CW, CH), Image.LANCZOS)','return c')
 code=code.replace('(int(rx0), int(ry0))','(int(rx0*2), int(ry0*2))').replace('(int(tx0), int(ty0))','(int(tx0*2), int(ty0*2))')
 scope=dict(vars(v2));scope['SW']=768;scope['SH']=832
 scope['composite_part']=lambda canvas,part,pivot,pos,**kw:v2.composite_part(canvas,part,(pivot[0]*2,pivot[1]*2),(pos[0]*2,pos[1]*2),**kw)
 def hose(canvas,*args,**kwargs):
  layer=Image.new('RGBA',(384,416));v2.draw_dynamic_spiked_hose(layer,*args,**kwargs);canvas.alpha_composite(resize(layer,canvas.size))
 scope['draw_dynamic_spiked_hose']=hose
 exec(code,scope)
 def render(t):
  art=scope['render_mechanical_transform_frame'](rig,t,facing_right=False)
  # Internal accordion chassis behind separating armor: no transparent neck/waist gaps.
  inner=Image.new('RGBA',(768,832));d=ImageDraw.Draw(inner)
  u=smooth((t-.10)/.65);cx=310+70*u;top=280+90*u;bottom=640-15*u
  d.rounded_rectangle((cx-46,top,cx+46,bottom),radius=24,fill=(15,23,37,255),outline=(54,70,91,255),width=3)
  for yy in range(round(top+8),round(bottom-10),18):
   d.rounded_rectangle((cx-36,yy,cx+36,yy+9),radius=3,fill=(39,54,73,255),outline=(72,88,108,255),width=2)
  # Angled pistons stay inside armor footprint, their metal is visible during folding.
  for side in [-1,1]:
   d.line((cx+side*29,top+25,cx+side*62,bottom-25),fill=(9,16,27,255),width=14)
   d.line((cx+side*29,top+25,cx+side*62,bottom-25),fill=(87,102,122,255),width=7)
   d.line((cx+side*27,top+25,cx+side*60,bottom-25),fill=(147,160,177,255),width=2)
  inner.alpha_composite(art)
  return resize(inner,(W,H))
 return render

def main():
 OUT.mkdir(parents=True,exist_ok=True);PRE.mkdir(parents=True,exist_ok=True)
 robot=resize(clean(Image.open(SRC/'robot.png')),(W,H));salute=resize(clean(Image.open(SRC/'salute.png')),(W,H))
 rawtank=clean(Image.open(SRC/'tank.png'));tankimg=fit(rawtank,(624,554));tank=blank();tank.alpha_composite(tankimg,((W-tankimg.width)//2,H-tankimg.height-16))
 robot.save(PRE/'idle-360-retina.png');resize(robot,(333,360)).save(PRE/'idle-360px.png')
 tpl=ROOT/'templates/v35-timing-template.json'
 old=json.loads((tpl if tpl.exists() else ROOT/'dist/codex-pet-v35-native/shockwave-tfp-v35-240/pet.json').read_text())
 rows={};spec=[(0.,0.)]
 for start,end in [(0.,.8),(.8,0.)]:
  for k in range(1,6):
   t=(1-math.cos(math.pi*k/5))/2;spec.append((start+(end-start)*t,0.))
 spec += [(0.,b) for b in [.35,.8,1.,.8,.35,0.]]
 for start,end in [(0.,-.8),(-.8,0.)]:
  for k in range(1,6):
   t=(1-math.cos(math.pi*k/5))/2;spec.append((start+(end-start)*t,0.))
 spec += [(0.,b) for b in [.5,1.,.7,.25,0.]]
 rows['idle']=[optic(robot,g,b) for g,b in spec]
 # Warp only small suspension/cannon areas of the full tank, never recolor textures.
 drive=[]
 for i in range(32):
  u=i/32
  def displacement(x,y):
   cannon=math.exp(-((x-310)/210)**4-((y-260)/110)**4)
   rear=math.exp(-((x-570)/80)**4-((y-560)/80)**4)
   front=math.exp(-((x-330)/110)**4-((y-640)/80)**4)
   far=math.exp(-((x-105)/90)**4-((y-550)/70)**4)
   return (cannon*1.5*math.sin(TAU*u*4),1.5*math.sin(TAU*u*2)+cannon*3*math.sin(TAU*u*4+.7)+rear*2*math.sin(TAU*u*4+2)+front*2*math.sin(TAU*u*4)+far*2*math.sin(TAU*u*4+4))
  frame=blank();d=ImageDraw.Draw(frame)
  d.polygon([(580,580),(650,571+5*math.sin(TAU*u*2)),(621,585),(653,600),(578,594)],fill=(204,105,219,160))
  frame.alpha_composite(mesh(tank,displacement));dust=blank();d=ImageDraw.Draw(dust)
  for k in range(9):
   age=(u+k/9)%1;alpha=round(135*math.sin(math.pi*age)**1.3);x=550+age*108;y=688-age*32+(k%3)*3;r=3+age*10
   d.ellipse((x-r,y-r*.5,x+r,y+r*.5),fill=(144,145,167,alpha))
  frame.alpha_composite(dust);drive.append(frame)
 rows['running-right']=[f.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for f in drive]
 rows['running-left']=drive
 rows['waving']=[badge(salute,'LOGICAL.',round(220+25*(1-math.cos(TAU*i/32))/2)) for i in range(32)]
 transform=make_rig(robot,rawtank)
 tf=[]
 for i in range(16):
  if i==0:frame=robot.copy()
  elif i==15:frame=tank.copy()
  else:frame=transform(i/15)
  tf.append(frame)
 rows['jumping']=tf+list(reversed(tf))
 rows['failed']=[]
 for i in range(12):
  frame=badge(robot,'ILLOGICAL!',red=True);spark=blank();d=ImageDraw.Draw(spark)
  for k in range(5):
   x=95+k*112;y=220+(k%2)*130;off=math.sin(TAU*i/12+k)*5
   d.line([(x,y),(x+9,y-16),(x+off+1,y-20),(x+14,y-40)],fill=(255,65+int(45*math.sin(i)),110,220),width=2)
  frame.alpha_composite(spark);rows['failed'].append(frame)
 rows['waiting']=[badge(robot,'?',round(190+50*(1-math.cos(TAU*i/32))/2)) for i in range(32)]
 work=[]
 for i in range(32):
  frame=robot.copy();beam=blank();d=ImageDraw.Draw(beam)
  d.polygon([(104,528),(35,254),(208,254)],fill=(70,202,246,30));frame.alpha_composite(beam)
  globe=v2.render_earth_hologram(194,i*360/32,i/32);frame.alpha_composite(globe,(15,150+round(3*math.sin(TAU*i/32))));work.append(frame)
 rows['running']=work;rows['review']=rows['idle']
 sheet=Image.new('RGBA',(32*W,9*H))
 for name,anim in old['animations'].items():
  frames=rows[name];assert len(frames)==anim['frames'];row=anim['row']
  gif=[]
  for j,f in enumerate(frames):
   sheet.paste(f,(j*W,row*H));b=Image.new('RGBA',(333,360),(35,39,51,255));b.alpha_composite(resize(f,(333,360)));gif.append(b.convert('RGB'))
  gif[0].save(PRE/(name+'.gif'),save_all=True,append_images=gif[1:],duration=anim['frameDurationsMs'],loop=0,disposal=2)
  print('rendered',name,flush=True)
 sheet.save(OUT/'spritesheet.png',compress_level=9)
 print('PNG MiB',(OUT/'spritesheet.png').stat().st_size/1048576,flush=True)
 assert (OUT/'spritesheet.png').stat().st_size<=64*1048576,'PNG exceeds Orca import limit'
 p=dict(old);p.update(id=IDENT,displayName=f'Shockwave (V3.6 · {LABEL}原图材质 · 360px)',description=f'Approved {LABEL} artwork animated directly. Matching generated tank and salute material. 360px display, 666x720 PNG frames. All V3.5 animation rows, frame counts and timings preserved.',frame={'width':W,'height':H},spritesheetPath='spritesheet.png')
 (OUT/'pet.json').write_text(json.dumps(p,ensure_ascii=False,indent=2))
 with zipfile.ZipFile(ROOT/'dist'/(IDENT+'.codex-pet'),'w',zipfile.ZIP_DEFLATED) as z:
  for n in ['pet.json','spritesheet.png']:z.write(OUT/n,n)
 # Save exact source comparison evidence; unchanged neutral frame is the quality gate.
 assert np.array_equal(np.array(rows['idle'][0]),np.array(robot))
 strip=Image.new('RGB',(333*5,390),(35,39,51));d=ImageDraw.Draw(strip)
 for j,i in enumerate([0,5,13,21,28]):
  f=resize(rows['idle'][i],(333,360));strip.paste(f,(j*333,0),f);d.text((j*333+5,365),[f'Approved {STYLE} / neutral','Gaze right','Blink 1','Gaze left','Blink 2'][j],fill='white')
 strip.save(PRE/'eye-verification.png')
 for n in ['jumping','running-left']:
  strip=Image.new('RGB',(333*4,360),(35,39,51))
  for j,i in enumerate([0,5,10,15]):
   f=resize(rows[n][i],(333,360));strip.paste(f,(333*j,0),f)
  strip.save(PRE/(n+'-stages.png'))
 print('BUILT',OUT,flush=True)
if __name__=='__main__':main()
