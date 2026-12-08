#!/usr/bin/env python3
"""Native V3.5: stable waiting, smooth work/drive, long idle, honest hover round trip.
No changes to Orca. Each row loops; hover-leave and drag-entry transitions are NOT supported.
"""
from pathlib import Path
import json, math, shutil, zipfile
import numpy as np
from PIL import Image, ImageDraw
import build_option05_v3 as v3

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'dist/codex-pet-v35-native'
AUDIT=ROOT/'dist/v35-preview'
TAU=math.tau

def resize(im,size):
    a=np.asarray(im,dtype=np.float32)/255
    pm=np.concatenate([a[:,:,:3]*a[:,:,3:],a[:,:,3:]],axis=2)
    b=np.stack([np.asarray(Image.fromarray(pm[:,:,i]).resize(size,Image.Resampling.HAMMING)) for i in range(4)],axis=2)
    alpha=np.clip(b[:,:,3:],0,1)
    rgb=np.divide(b[:,:,:3],alpha,out=np.zeros_like(b[:,:,:3]),where=alpha>1e-5)
    return Image.fromarray(np.uint8(np.clip(np.concatenate([rgb,alpha],axis=2),0,1)*255+.5))

def badge(im,text,alpha=255):
    im=im.copy();d=ImageDraw.Draw(im)
    # Above the head; fixed position, never covering the optic.
    d.rounded_rectangle((100,3,282,36),radius=9,fill=(25,25,44,alpha),outline=(239,157,230,alpha),width=2)
    d.text((191,19),text,font=v3.v2.load_font(20),anchor='mm',fill=(255,229,250,alpha))
    return im

def main():
    AUDIT.mkdir(parents=True,exist_ok=True)
    rig=v3.Option05RigV3();rows={}
    # Two blinks and two eased glances in ~8.8s, with feet/body stationary.
    spec=[(0.,0.)]
    for start,end in [(0.,.8),(.8,0.)]:
        for k in range(1,6):
            t=(1-math.cos(math.pi*k/5))/2
            spec.append((start+(end-start)*t,0.))
    spec += [(0.,b) for b in [.35,.8,1.,.8,.35,0.]]
    for start,end in [(0.,-.8),(-.8,0.)]:
        for k in range(1,6):
            t=(1-math.cos(math.pi*k/5))/2
            spec.append((start+(end-start)*t,0.))
    spec += [(0.,b) for b in [.5,1.,.7,.25,0.]]
    assert len(spec)==32
    idle=[(rig.render_robot_pose_hd(gaze_vec=(g,0),head_tilt=g*1.2,blink=b),40) for g,b in spec]
    for i,hold in [(0,1600),(5,700),(10,700),(16,1700),(21,700),(26,700),(31,1400)]:
        idle[i]=(idle[i][0],idle[i][1]+hold)
    rows['idle']=idle
    # Restore suspension, independent cannon vibration, and visible trailing dust.
    drive=[]
    compose=v3.v2.composite_part
    for i in range(32):
        u=i/32
        def vibrate(canvas,part,pivot,pos,**kw):
            if part is rig.parts['tnk_cannon']:
                kw['angle_deg']=kw.get('angle_deg',0)+2.6*math.sin(TAU*u*4)
                pos=(pos[0]+1.4*math.sin(TAU*u*4),pos[1]+2.4*math.sin(TAU*u*4+0.7))
            for index,key in enumerate(['tnk_tread_rr','tnk_tread_fl','tnk_tread_fr']):
                if part is rig.parts[key]:
                    phase=TAU*u*4+index*TAU/3
                    kw['angle_deg']=kw.get('angle_deg',0)+1.8*math.sin(phase)
                    pos=(pos[0]+.8*math.sin(phase),pos[1]+2.0*math.sin(phase))
            return compose(canvas,part,pivot,pos,**kw)
        v3.v2.composite_part=vibrate
        try: tank=rig.render_transform_hd(.998,facing_right=True)
        finally: v3.v2.composite_part=compose
        tank=tank.transform(tank.size,Image.Transform.AFFINE,(1,0,0,0,1,-1.8*math.sin(TAU*u*2)),resample=Image.Resampling.BICUBIC)
        im=Image.new('RGBA',tank.size)
        d=ImageDraw.Draw(im)
        length=30+9*math.sin(TAU*u*2)
        d.polygon([(62,337),(62-length,331),(14,340),(62-length,348),(62,344)],fill=(246,111,216,195))
        im.alpha_composite(tank)
        # Particles fade in and out instead of popping at wrap-around.
        dust=Image.new('RGBA',tank.size);d=ImageDraw.Draw(dust)
        for k in range(9):
            age=(u+k/9)%1
            alpha=int(175*math.sin(math.pi*age)**1.3)
            x=112-age*100;y=397-age*34+(k%3)*3
            radius=3+age*9
            d.ellipse((x-radius,y-radius,x+radius,y+radius*.6),fill=(174,149,191,alpha))
            d.line((x+12,y+3,x+32,y+3),fill=(243,175,228,alpha),width=2)
        im.alpha_composite(dust)
        drive.append((im,40))
    rows['running-right']=drive
    rows['running-left']=[(im.transpose(Image.Transpose.FLIP_LEFT_RIGHT),ms) for im,ms in drive]
    # Keep the artist's actual salute pose; do not rotate a rigid arm behind the torso.
    atlas=Image.open(ROOT/'dist/plugin_atlas.webp').convert('RGBA')
    meta=json.loads((ROOT/'dist/plugin_atlas.json').read_text());cw,ch=meta['cellWidth'],meta['cellHeight']
    sr=meta['animations']['robot_salute']['row']
    salute_base=atlas.crop((cw,sr*ch,2*cw,(sr+1)*ch))
    salute=[(badge(salute_base,'LOGICAL.',round(210+35*(1-math.cos(TAU*i/32))/2)),100) for i in range(32)]
    rows['waving']=salute
    # Both directions as an explicit hover demonstration, NOT a mouse-leave transition.
    tf=[rig.render_transform_hd(i/15,facing_right=False) for i in range(16)]
    tf[0]=idle[0][0]  # Exact neutral endpoint shared with idle/review.
    hover=[(im,60) for im in tf]+[(im,60) for im in reversed(tf)]
    hover[15]=(hover[15][0],1800);hover[-1]=(hover[-1][0],6000)
    rows['jumping']=hover
    atlas=Image.open(ROOT/'dist/plugin_atlas.webp').convert('RGBA')
    meta=json.loads((ROOT/'dist/plugin_atlas.json').read_text());cw,ch=meta['cellWidth'],meta['cellHeight']
    r=meta['animations']['robot_failed']['row']
    rows['failed']=[(atlas.crop((i*cw,r*ch,(i+1)*cw,(r+1)*ch)),70) for i in range(12)]
    # Critical R6 fix: SAME body on every frame. Only a fixed badge's alpha breathes.
    base=rig.render_robot_pose_hd(gaze_vec=(0,0))
    waiting=[]
    for i in range(32):
        alpha=round(190+50*(1-math.cos(TAU*i/32))/2)
        waiting.append((badge(base,'?',alpha),100))
    rows['waiting']=waiting
    rows['running']=[(rig.render_robot_pose_hd(gaze_vec=(0,0),body_dx=22,arm_r_rot=26,arm_r_dx=4,arm_r_dy=-4,earth_spin=i*360/32,earth_pulse=i/32),50) for i in range(32)]
    # No native click acknowledgement or one-shot rows: avoid repeated completion poses.
    # Host completion notifications stay intact; review is visually identical to idle.
    rows['review']=idle
    summaries={}
    for display,fw,fh in [(240,444,480)]:
        ident=f'shockwave-tfp-v35-{display}';folder=OUT/ident;folder.mkdir(parents=True,exist_ok=True)
        sheet=Image.new('RGBA',(32*fw,9*fh));animations={}
        for row,(name,frames) in enumerate(rows.items()):
            for col,(im,ms) in enumerate(frames):sheet.alpha_composite(resize(im,(fw,fh)),(col*fw,row*fh))
            animations[name]={'row':row,'frames':len(frames),'frameDurationsMs':[ms for _,ms in frames]}
        pet={'id':ident,'displayName':f'Shockwave (V3.5 · {display}px)','description':f'Stable waiting; 32-frame drive and globe; 8.8s idle with two blinks and eased glances; review visually matches idle; tread suspension. Hover loops a robot/tank/robot demonstration. No native exit transition. Designed for {display}px at 2x DPI.', 'spritesheetPath':'spritesheet.webp','frame':{'width':fw,'height':fh},'fps':25,'defaultAnimation':'idle','animations':animations}
        sheet.save(folder/'spritesheet.webp',lossless=True,method=4)
        (folder/'pet.json').write_text(json.dumps(pet,ensure_ascii=False,indent=2))
        # Validate the written artifact, not only its in-memory representation.
        with Image.open(folder/'spritesheet.webp') as check:
            assert check.size==(fw*32,fh*9)
            r6=np.asarray(check.crop((0,6*fh,32*fw,7*fh)))
            cells=[r6[:,i*fw:(i+1)*fw] for i in range(32)]
            # Everything below the badge is pixel-identical including loop boundary.
            y=math.ceil(38*fh/416)+2
            visible=lambda c: np.concatenate([c[y:,:,:3].astype(np.uint16)*c[y:,:,3:],c[y:,:,3:]],axis=2)
            assert all(np.array_equal(visible(cells[0]),visible(c)) for c in cells)
        for a in animations.values():
            assert len(a['frameDurationsMs'])==a['frames']<=32
            assert all(0<ms<=60000 for ms in a['frameDurationsMs'])
        bundle=ROOT/'dist'/f'{ident}.codex-pet'
        with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED) as z:
            for name in ['pet.json','spritesheet.webp']:z.write(folder/name,name)
        dest=Path.home()/'.codex/pets'/ident;dest.mkdir(parents=True,exist_ok=True)
        for name in ['pet.json','spritesheet.webp']:shutil.copy2(folder/name,dest/name)
        summaries[ident]={'frame':[fw,fh],'sheet':[fw*32,fh*9],'bytes':(folder/'spritesheet.webp').stat().st_size,'animations':{n:{'frames':len(f),'durationMs':sum(ms for _,ms in f)} for n,f in rows.items()},'waitingBodyPixelIdentical':True}
        print('Built',ident,flush=True)
    for name in ['waiting','running','running-right','jumping','review','idle']:
        frames=[];dur=[]
        for im,ms in rows[name]:
            bg=Image.new('RGBA',im.size,(35,39,51,255));bg.alpha_composite(im)
            frames.append(resize(bg,(332,360)).convert('RGB'));dur.append(ms)
        frames[0].save(AUDIT/f'{name}.gif',save_all=True,append_images=frames[1:],duration=dur,loop=0,disposal=2)
        strip=Image.new('RGB',(332*4,360),(35,39,51))
        for k,idx in enumerate([0,8,16,24]):strip.paste(frames[idx],(k*332,0))
        strip.save(AUDIT/f'{name}-quarters.png')
    (AUDIT/'validation.json').write_text(json.dumps(summaries,indent=2))
    print('Validated all sizes and waiting body stability.',flush=True)
if __name__=='__main__':main()
