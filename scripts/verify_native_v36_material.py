from pathlib import Path
import json,zipfile,hashlib,shutil
import numpy as np
from PIL import Image
from build_native_v36_material import ROOT,SRC,IDENT,OUT,PRE,W,H,resize,clean,STYLE,LABEL
Image.MAX_IMAGE_PIXELS=150000000
p=json.loads((OUT/'pet.json').read_text());old=json.loads((ROOT/'dist/codex-pet-v35-native/shockwave-tfp-v35-240/pet.json').read_text())
assert p['animations']==old['animations'] and p['fps']==old['fps'] and p['defaultAnimation']==old['defaultAnimation']
im=Image.open(OUT/'spritesheet.png').convert('RGBA');assert im.size==(32*W,9*H)
def frame(name,i):
 r=p['animations'][name]['row'];return np.array(im.crop((i*W,r*H,(i+1)*W,(r+1)*H)))
reference=np.array(resize(clean(Image.open(SRC/'robot.png')),(W,H)))
assert np.array_equal(reference,frame('idle',0))
for i in range(32):
 assert np.array_equal(frame('review',i),frame('idle',i))
 assert np.array_equal(frame('running-left',i),frame('running-right',i)[:,::-1])
 assert np.array_equal(frame('waiting',i)[55:],reference[55:])
assert np.array_equal(frame('jumping',0),reference) and np.array_equal(frame('jumping',31),reference)
# Both blinks close the gold optic; left/right gaze shifts the same source optic.
def eye(i):
 a=frame('idle',i)[165:255,170:265,:3].astype(float);mask=(a[:,:,0]>190)&(a[:,:,1]>140)&(a[:,:,2]<160);y,x=np.where(mask)
 return {'goldPixels':len(x),'centroidX':float(x.mean()) if len(x) else None}
stats={str(i):eye(i) for i in [0,5,13,21,28]}
assert stats['13']['goldPixels']<stats['0']['goldPixels']*.1 and stats['28']['goldPixels']<stats['0']['goldPixels']*.1
assert stats['5']['centroidX']-stats['21']['centroidX']>10
with zipfile.ZipFile(ROOT/'dist'/(IDENT+'.codex-pet')) as z:assert z.testzip() is None
report={'version':'3.6','style':LABEL+' approved material','displayPixels':360,'frame':[W,H],'pngMiB':round((OUT/'spritesheet.png').stat().st_size/1048576,2),'neutralFramePixelIdenticalToResizedApprovedReference':True,'allAnimationMetadataUnchanged':True,'idleCycleMs':8780,'eyeCheck':stats,'waitingBodyStable':True,'leftRightMirrored':True,'hoverEndpointsMatchIdle':True,'reviewMatchesIdle':True,'sourceRobotSHA256':hashlib.sha256((SRC/'robot.png').read_bytes()).hexdigest(),'totalFrames':268,'nativeOverlayImportTested':False}
(PRE/'validation.json').write_text(json.dumps(report,indent=2))
url='../codex-pet-v36-native/'+IDENT+'/spritesheet.png'
html='<!doctype html><meta charset="utf-8"><title>Shockwave V3.6 · '+LABEL+'原图材质</title><style>body{background:#232733;color:#eee;font:16px system-ui;padding:24px}main{display:flex;flex-wrap:wrap;gap:24px}.pet{width:333px;height:360px;background-image:url('+url+');background-size:10656px 3240px;image-rendering:pixelated}article{padding:12px;border:1px solid #555;border-radius:12px}img{width:333px;height:360px}</style><h1>V3.6 · '+LABEL+'原图材质 · 360px</h1><p>左侧为选定的 '+STYLE+' 原图；待机中除眼部外，角色材质、颜色和细节与原图一致。</p><main><article><h2>'+STYLE+' 原图基准</h2><img src="idle-360-retina.png"></article>'
for name,a in p['animations'].items():
 total=sum(a['frameDurationsMs']);elapsed=0;keys=[]
 for col,ms in enumerate(a['frameDurationsMs']):
  keys.append(str(elapsed/total*100)+'%{background-position:'+str(-col*333)+'px '+str(-a['row']*360)+'px;}');elapsed+=ms
 keys.append('100%{background-position:'+str(-(a['frames']-1)*333)+'px '+str(-a['row']*360)+'px;}')
 html+='<article><h2>'+name+'</h2><style>@keyframes pet-'+name+'{'+''.join(keys)+'}</style><div class="pet" style="animation:pet-'+name+' '+str(total/1000)+'s step-end infinite"></div></article>'
html+='</main><script>window.sheetProbe=new Image();sheetProbe.src='+json.dumps(url)+';</script>'
(PRE/'index.html').write_text(html)
print(json.dumps(report,indent=2))
