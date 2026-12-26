"""Copied from Legacy/tools/sprites/photo.py and changed here: Martí's heads and what they are made of come from heads.py (heads.json beside his
parts), and his pen sheets are baked by the pool too (PEN). bake.py runs it.

The photographic looks of Martí, Gómez and Maceo (Fabio, 2026-12-24): every row of their sheets relit from their own cut parts, posed as
the pen sheet poses them. Each part's hatching is averaged to a continuous tone, its outline blown up into a round body, its materials
named (MAT); each frame is then lit as a photograph and the cloth's own pen weave laid back over it.

    py tools/sprites/photo.py SEPIA                 all three men, every row, and the riders
    py tools/sprites/photo.py ETCHED marti          one man
    py tools/sprites/photo.py SEPIA maceo --try Turn,ClimbBack out.png     look at rows without writing the sheet

Writes <sheet>_<LOOK>.png pages and their table, cell for cell the pen sheet's (<sheet>_INK): the same widths, Pad, Grip, Span and Front
boxes, so a look never changes how he plays. After a pen bake that changes those, run this again. A new look is a line in LOOKS and a
name in Services/Sheets/Looks.cs. Needs opencv and scipy (py -m pip install opencv-python-headless scipy), or their copy in LIB.
"""
import argparse, copy, importlib, json, os, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
LIB=Path(os.environ.get('PATRIA_LIB',ROOT/'inspections'/'realism'/'lib'))
if LIB.exists(): sys.path.insert(0,str(LIB))
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np, cv2
from PIL import Image, ImageDraw
import scipy.sparse as sp, scipy.sparse.linalg as sl
WHO=('marti','gomez','maceo')
#--- His own script first: marti measures its bones as it is imported, and Maceo is taller. A pool's processes see the same arguments.
MAN=next((a for a in sys.argv[1:] if a in WHO),'marti')
importlib.import_module(MAN)
import marti
cv2.setNumThreads(1)
G=lambda a,s: cv2.GaussianBlur(a.astype(np.float32),(0,0),s)

# --- What each part is made of -----------------------------------------------------------------------------------------------------
# Materials: polygons in each part's own source pixels, a box or a disc; later ones win.
BUT=lambda pts,r=10:[('metal',('disc',x,y,r)) for x,y in pts]
MAT={
'marti':{
 'head':[('hair','ALL'),('skin',[(0,60),(40,62),(62,62),(88,64),(96,80),(98,110),(104,140),(120,150),(135,140),(155,138),(162,160),(158,190),(168,205),(195,228),(100,300),(80,270),(25,270),(0,215)]),
         ('hair',[(18,142),(34,133),(64,140),(62,148),(36,144),(20,152)]),('hair',[(8,206),(22,199),(40,203),(54,208),(68,218),(83,227),(103,231),(84,237),(66,237),(48,231),(28,230),(12,234)]),
         ('linen',[(88,292),(190,228),(200,250),(108,318),(96,320)]),('cloth',[(108,316),(200,248),(232,240),(232,363),(108,363)]),('hair',[(60,320),(108,312),(112,363),(60,363)])],
 'torso':[('linen',[(56,44),(118,0),(128,22),(60,66)]),('linen',[(78,60),(84,72),(50,150),(32,205),(22,190),(24,150),(42,95)]),('hair',[(28,36),(62,44),(84,62),(74,92),(34,90)])],
 'near_arm':[('linen',[(92,310),(146,264),(152,282),(104,328)]),('skin',[(104,328),(152,282),(202,310),(202,388),(110,388)])],
 'far_arm':[('linen',[(38,266),(98,290),(92,308),(36,284)]),('skin',[(0,284),(38,282),(90,306),(70,374),(0,374)])]},
'gomez':{
 'head':[('hair','ALL'),('skin',[(20,110),(60,55),(100,40),(140,42),(156,80),(160,125),(176,140),(210,130),(230,150),(225,200),(228,262),(110,318),(96,290),(110,262),(116,232),(90,222),(60,200),(40,182),(0,190),(0,140)]),
         ('linen',[(76,322),(236,258),(244,280),(112,350),(98,364)])],
 'torso':[('linen',[(90,60),(190,10),(196,40),(130,80),(120,110),(66,205),(54,165),(92,110)]),('metal',[(208,62),(300,92),(296,112),(206,82)]),('metal',[(6,104),(80,70),(80,82),(8,114)]),
          ('linen',[(126,166),(212,162),(212,206),(128,208)]),('sash',[(54,348),(246,344),(246,396),(54,402)])]
          +BUT([(58,126),(122,132),(44,186),(96,188),(46,224),(82,224),(66,264),(66,308),(66,348),(66,392)])+BUT([(138,226),(166,226),(196,226)],13),
 'near_arm':[('metal',[(48,6),(114,46),(90,58),(36,20)]),('linen',[(144,358),(210,312),(216,332),(152,378)]),('skin',[(156,376),(214,330),(262,380),(262,430),(170,430)])],
 'far_arm':[('metal',[(54,10),(110,48),(84,62),(26,34)]),('linen',[(50,346),(126,380),(116,396),(46,368)]),('skin',[(0,370),(46,366),(112,394),(80,495),(0,495)])]+BUT([(142,320),(132,344),(126,356)],7),
 'coat_tail':BUT([(180,230),(182,258)])},
'maceo':{
 'head':[('hair','ALL'),('skin',[(44,110),(62,72),(84,46),(170,50),(184,90),(188,130),(192,190),(196,165),(220,158),(260,160),(262,200),(240,236),(262,290),(116,345),(110,318),(150,300),(180,232),(120,226),(90,218),(60,196),(20,196),(30,160)]),
         ('hair',[(60,126),(74,118),(130,142),(124,148),(74,134)]),
         ('linen',[(108,362),(264,292),(278,346),(122,412)])],
 'torso':[('linen',[(64,36),(176,6),(186,50),(80,98),(66,80)]),('linen',[(190,62),(248,102),(214,126),(170,88)]),('leather',[(40,376),(206,370),(206,420),(40,424)]),('metal',[(38,370),(74,370),(74,424),(38,424)])]
          +BUT([(70,112),(48,154),(36,198),(34,242),(36,286),(42,328),(52,362),(88,228)]),
 'near_arm':[('linen',[(84,8),(154,44),(130,62),(76,24)]),('linen',[(44,388),(122,424),(112,442),(40,406)]),('skin',[(0,410),(40,404),(100,432),(84,492),(0,492)])]+BUT([(172,326),(160,346),(146,368),(132,390)],8),
 'far_arm':[('linen',[(42,6),(116,48),(92,64),(34,24)]),('linen',[(68,354),(142,382),(136,398),(64,376)]),('skin',[(0,380),(62,374),(110,396),(96,488),(0,488)]),]+BUT([(172,316),(162,336),(152,356)],8)}}
# The parts the Stand and Walk never showed: speaking heads, open hands, and the views from behind and in front.
MORE = {
"marti": {
 "head_speaking": [("hair","ALL"),("skin",[(118,62),(135,53),(165,50),(185,58),(197,80),(204,118),(229,160),(222,182),(200,190),(196,205),(206,235),(192,272),(148,275),(145,290),(38,235),(38,206),(60,192),(60,150),(75,137),(95,150),(105,163),(122,150),(126,115)]),
   ("hair",[(150,128),(165,113),(196,112),(197,121),(168,127)]),("hair",[(141,223),(161,211),(175,197),(189,185),(218,176),(220,190),(205,207),(193,208),(179,218),(161,224)]),("hair",[(180,212),(196,210),(196,222),(184,224)]),
   ("linen",[(36,234),(145,288),(140,305),(125,305),(34,250)]),("cloth",[(20,250),(34,250),(125,305),(155,300),(155,347),(20,347)]),("hair",[(120,303),(152,300),(157,347),(118,347)])],
 "open_hand": [("linen",[(25,50),(45,47),(42,101),(22,101)]),("skin",[(45,0),(171,0),(171,101),(42,101),(46,47)])],
 "back_head": [("hair","ALL"),("skin",(26,130,46,206)),("skin",(184,130,205,206)),("skin",[(60,227),(170,227),(172,262),(58,262)]),
   ("linen",[(53,251),(70,253),(118,262),(165,253),(180,251),(181,270),(150,279),(118,283),(85,279),(52,271)]),("cloth",[(52,272),(85,280),(118,284),(150,280),(181,271),(205,358),(25,358)])],
 "back_torso": []},
"gomez": {
 "head_speaking": [("hair","ALL"),("skin",[(20,112),(60,55),(100,34),(145,38),(158,80),(164,125),(180,142),(210,130),(233,150),(230,205),(238,262),(118,322),(100,300),(100,264),(125,255),(128,228),(95,222),(65,196),(40,178),(0,180),(0,145)]),
   ("linen",[(112,330),(240,256),(250,276),(130,345),(112,350),(98,330)]),("cloth",[(118,350),(250,277),(325,330),(325,412),(60,412),(100,350)]),("metal",[(218,335),(255,318),(308,345),(265,372)])],
 "open_hand": [("linen",[(28,50),(52,45),(60,55),(56,126),(24,118)]),("skin",[(52,0),(191,0),(191,126),(57,126),(50,90),(52,45)])],
 "back_head": [("hair","ALL"),("skin",(26,134,43,210)),("skin",(227,134,244,210)),("skin",[(75,231),(195,231),(195,272),(75,272)]),
   ("linen",[(57,258),(95,265),(135,270),(180,265),(213,258),(213,272),(135,285),(57,272)]),("cloth",[(57,272),(135,285),(213,272),(240,364),(30,364)])],
 "back_torso": [("sash",(0,390,320,432))]},
"maceo": {
 "head_speaking": [("hair","ALL"),("skin",[(45,110),(62,75),(84,48),(165,48),(182,90),(186,130),(190,165),(203,168),(235,160),(255,170),(258,200),(242,240),(255,250),(260,295),(115,352),(110,330),(150,300),(180,250),(172,226),(115,234),(88,216),(60,200),(20,192),(30,160)]),
   ("hair",[(58,128),(72,120),(128,144),(122,150),(72,136)]),("linen",[(112,365),(264,294),(280,350),(125,420)])],
 "open_hand": [("linen",[(28,55),(50,50),(52,130),(24,130)]),("skin",[(50,0),(175,0),(175,145),(52,145)])],
 "back_head": [("hair","ALL"),("skin",(22,158,45,246)),("skin",(236,158,260,246)),("skin",[(78,244),(202,244),(202,280),(180,292),(100,292),(78,280)]),
   ("linen",[(70,277),(100,292),(140,294),(180,292),(212,277),(248,384),(32,384)])],
 "back_torso": [("linen",[(44,56),(95,36),(98,46),(50,72)]),("linen",[(210,46),(214,36),(288,62),(282,80)]),("leather",[(95,275),(242,275),(242,312),(95,312)])],
 "back_arm": [("linen",[(14,374),(50,374),(90,395),(85,426),(8,402)]),("metal",("disc",103,335,7)),("metal",("disc",98,352,7)),("metal",("disc",91,369,7))],
 "back_hand": [("skin","ALL")],
 "front_torso": [("linen",[(133,15),(150,5),(230,5),(238,20),(238,50),(182,78),(170,78),(133,55)]),("hair",[(142,15),(185,8),(230,15),(210,38),(160,38)]),("linen",[(48,80),(112,46),(118,60),(56,90)]),("linen",[(250,50),(262,44),(325,72),(318,88)]),
   ("leather",[(98,72),(118,66),(275,268),(262,284),(248,278)]),("leather",(98,288,278,330)),("metal",(166,287,202,333)),("linen",[(22,440),(70,434),(72,458),(25,468)]),("linen",[(288,445),(337,455),(335,475),(288,465)])]
   +BUT([(184,94),(184,128),(184,197),(184,229),(184,263),(184,353),(106,180),(255,176)],9)+BUT([(10,389),(12,409),(14,427),(351,400),(347,418),(344,437)],5),
 "front_head": [("hair","ALL"),("skin",[(40,46),(110,40),(175,43),(186,110),(212,125),(215,160),(200,195),(180,200),(180,250),(45,250),(40,200),(10,185),(8,130),(30,126)]),
   ("hair",[(10,192),(60,190),(100,175),(125,178),(165,190),(205,190),(180,205),(130,205),(100,200),(60,207)]),("hair",[(55,216),(80,205),(130,205),(160,216),(166,250),(110,262),(60,250)]),("hair",[(48,117),(84,107),(92,115),(60,119)]),("hair",[(118,115),(125,107),(162,115),(150,119)])],
 "three_head": [("hair","ALL"),("skin",[(45,70),(72,42),(135,38),(148,90),(150,130),(158,165),(160,130),(185,118),(208,130),(205,165),(182,195),(200,215),(222,232),(90,270),(110,240),(95,205),(88,186),(45,174),(18,160),(20,140)]),
   ("hair",[(42,110),(60,99),(95,109),(88,114),(60,111)])]}}
for w in MAT: MAT[w].update(MORE[w])
HEADS=json.loads((marti.PARTS/'heads.json').read_text(encoding='utf-8')) if MAN=='marti' else dict(moved={},materials={})
MAT[MAN].update({n:[(k,v if isinstance(v[0],(int,float,str)) else [tuple(q) for q in v]) for k,v in m] for n,m in HEADS['materials'].items()})
for n,x in HEADS['moved'].items(): marti.SPEC[n].update({k:(marti.SPEC[n][k][0]+x,marti.SPEC[n][k][1]) for k in 'ab'})
KINDS=['skin','hair','linen','leather','metal','sash']
# How near the view each part lies, for the shadows it throws on the ones behind it.
DEPTH=dict(far_arm=.12,coat_tail=.22,far_thigh=.32,far_shin=.32,near_thigh=.45,near_shin=.45,torso=.60,vaina=.66,head=.72,head_speaking=.72,near_arm=.88,open_hand=.88,
           back_arm=.50,back_hand=.50,back_torso=.60,back_head=.72,front_torso=.60,front_head=.72,three_head=.72)
# Whose tones each other view's materials are brought to.
FACE,COAT=('head','near_arm','torso'),('near_arm','torso','head')
LIKE=dict(head_speaking=FACE,open_hand=COAT,back_head=FACE,front_head=FACE,three_head=FACE,back_hand=COAT,back_torso=COAT,back_arm=COAT,front_torso=COAT)

def dress(who):
    """Marti's rig set up as that man, as his own script sets it."""
    assert who==MAN,f'{who} asked of a rig set up as {MAN}'
    if who=='marti': marti.poses.RUN_BOB=1.5
    else: importlib.import_module(who)

def corrected(opened):
    """A part from art/<who>/photo where there is one drawn for these looks (marti_head.py), else the pen's."""
    def get(name):
        p=marti.PARTS/'photo'/f'{name}.png'
        return Image.open(p).convert('RGBA') if p.exists() else opened(name)
    return get

def leant(im,th):
    """A picture of which way he faces, after a turn by th: what it says turned with it."""
    bb=im.getbbox()
    if not bb: return im
    a=np.asarray(im).copy(); b=a[bb[1]:bb[3],bb[0]:bb[2]]
    x,y=b[...,0]/127.5-1,b[...,1]/127.5-1; c,q=np.cos(th),np.sin(th)
    b[...,0]=np.clip((c*x-q*y+1)*127.5,0,255); b[...,1]=np.clip((q*x+c*y+1)*127.5,0,255)
    return Image.fromarray(a)

def inflate(mask):
    """Height of a body with this outline: round where it is a tube, solved from the outline alone."""
    k=2; m=cv2.resize(mask.astype(np.float32),None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA)>.5
    m=np.pad(m,1); n=int(m.sum()); idx=-np.ones(m.shape,int); idx[m]=np.arange(n)
    ys,xs=np.nonzero(m); rows=[np.arange(n)];cols=[np.arange(n)];v=[np.full(n,4.)]
    for dy,dx in((0,1),(0,-1),(1,0),(-1,0)):
        j=idx[ys+dy,xs+dx]; o=j>=0; rows.append(np.nonzero(o)[0]);cols.append(j[o]);v.append(np.full(o.sum(),-1.))
    A=sp.csc_matrix((np.concatenate(v),(np.concatenate(rows),np.concatenate(cols))),shape=(n,n))
    u=np.zeros(m.shape); u[m]=sl.spsolve(A,np.ones(n))
    h=np.sqrt(2*u)[1:-1,1:-1]*k
    return cv2.resize(h.astype(np.float32),(mask.shape[1],mask.shape[0]),interpolation=cv2.INTER_CUBIC)

def fill(v,w,s):
    """v where w, spread smoothly into the rest from the nearest it has."""
    out=v*w; have=w.astype(np.float32).copy()
    for q in (s,s*2,s*4,s*10,s*30):
        a,b=G(v*w,q),G(w,q); t=np.where(b>1e-3,a/np.maximum(b,1e-6),0); g=(have<.5)&(b>1e-3); out[g]=t[g]; have[g]=1
    return out

def means(b):
    """Each material's mean tone on him standing, the tone that takes its own colour."""
    b=b.astype(np.float32)/255; w=np.concatenate([b[...,8:11],b[...,12:15]],-1); w=np.dstack([np.clip(1-w.sum(-1),0,1),w])*b[...,3:4]
    return [max(.05,float((w[...,m]*b[...,0]).sum()/max(w[...,m].sum(),1))) for m in range(7)]

def buffers(who):
    dress(who)
    marti.TINT=None; marti.LIFT={}; marti.HEEL_INK=None
    for s in marti.SPEC.values(): s.pop('tint',None)
    drawn=corrected(marti.open_part); loads=marti.load_part
    def orig(name): # the part as marti loads it, off the picture itself
        hook,marti.open_part=marti.open_part,drawn
        try: return loads(name)
        finally: marti.open_part=hook
    cache={}; legs={}
    def maps(name):
        if name in cache: return cache[name]
        img,fx=orig(name) if name in marti.SPEC else (drawn(name),None); a=np.asarray(img).astype(np.float32); h,w=a.shape[:2]
        lum=a[...,:3]@np.array([.299,.587,.114],np.float32)/255; al=a[...,3]/255; own=al
        if name.endswith(('_thigh','_shin')):
            side=name.split('_')[0]; ot=np.asarray(orig(side+('_shin' if name.endswith('_thigh') else '_thigh'))[0]).astype(np.float32)
            ol=ot[...,:3]@np.array([.299,.587,.114],np.float32)/255; lum=np.where(ot[...,3]>al*255,ol,lum); al=np.maximum(al,ot[...,3]/255)
        base=name if name in MAT[who] else 'head' if name.startswith('head') else name; flip=name in marti.SPEC and marti.SPEC[name]['flip']; face_part=name.endswith('head') or name.startswith('head')
        lab=Image.new('L',(w,h),0); d=ImageDraw.Draw(lab)
        for kind,shape in MAT[who].get(base,[]):
            v=(KINDS.index(kind)+1) if kind in KINDS else 0
            if shape=='ALL': d.rectangle((0,0,w,h),fill=v)
            elif shape[0]=='disc': x,y,r=shape[1:]; d.ellipse((x-r,y-r,x+r,y+r),fill=v)
            elif isinstance(shape[0],(int,float)): d.rectangle(shape,fill=v)
            else: d.polygon(shape,fill=v)
        if name.endswith('_shin'):
            y=marti.SPEC[name]['b'][1]; d.rectangle((0,y+2,w,h),fill=KINDS.index('leather')+1)
        lab=np.asarray(lab)
        if flip: lab=lab[:,::-1]
        skin=(lab==1).astype(np.float32)
        # Outline: the torn, haloed cut edge eased; the inked contour taken off the silhouette and its tone filled from inside.
        hard=((al>.6)).astype(np.float32)
        cut=name.endswith(('_thigh','_shin'))
        body=hard
        if who=='marti' and name.endswith(('_thigh','_shin')): # the torn flap at the front of his knee
            ex=lambda y:(lambda x:(x.min(),x.max()))(np.nonzero(body[y]>0)[0]); y0,y1=125,250; (l0,r0),(l1,r1)=ex(y0),ex(y1); body=body.copy()
            for y in range(y0,y1):
                q=(y-y0)/(y1-y0); body[y,:max(0,int(l0+(l1-l0)*q)-3)]=0; body[y,int(r0+(r1-r0)*q)+4:]=0
        big=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))
        if who=='gomez' and name in ('near_arm','far_arm'): # the grey wedges left at his fist's corners
            b2=cv2.copyMakeBorder(body,40,40,40,40,cv2.BORDER_CONSTANT); op=cv2.morphologyEx(b2,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(45,45)))[40:-40,40:-40]
            body=np.where(skin>0,op,body)
        es=7. if who=='marti' else 5.
        smooth=np.clip((G(body,es)-.55)*(es+.5)+.5,0,1)*(1-G(skin,3))+np.clip((G(body,1.6)-.62)*3+.5,0,1)*G(skin,3)
        inner=cv2.erode((smooth>.5).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))).astype(np.float32)
        face=cv2.erode((smooth>.5).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))).astype(np.float32)
        hand=cv2.erode((smooth>.5).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))).astype(np.float32)
        good=np.where(skin>0,hand if 'arm' in name or 'hand' in name else face,inner)
        src=fill(lum,good*(al>.6),2.0)
        # The hatching averaged to a continuous tone, inside each material only.
        tone=np.zeros_like(src); 
        for k in range(len(KINDS)+1):
            m=(lab==k).astype(np.float32)
            if not m.any(): continue
            s={0:4.6 if who=='marti' else 3.4,1:1.8,2:2.0,3:1.6,4:2.2,5:1.0,6:1.6}[k]
            t=G(src*m,s)/np.maximum(G(m,s),1e-4)
            if k==1: # skin: stipple away, the drawn features kept
                b=cv2.bilateralFilter(t.astype(np.float32),0,.16,4.0); t=.55*b+.45*t
            tone=np.where(m>0,t,tone)
        if face_part: tone=.5*tone+.5*G(tone,1.5)
        solid=(smooth>.5)
        if name=='torso': solid=np.vstack([solid,np.repeat(solid[-60:-59],80,0)])
        H=inflate(solid)[:h]
        H=G(H,2.0)*(.8 if base in('torso','coat_tail','back_torso','front_torso') else 1.)
        bump=np.where(lab==1,7.,np.where(lab==0,9. if who=='marti' else 13.,np.where(lab==2,4.,4.)))
        Hd=G(src,3.0)*G(bump,3)
        gx,gy=cv2.Sobel(H+Hd,cv2.CV_32F,1,0,ksize=3)/8,cv2.Sobel(H+Hd,cv2.CV_32F,0,1,ksize=3)/8
        nz=1/np.sqrt(1+gx*gx+gy*gy); nx,ny=G(-gx*nz,1.),G(-gy*nz,1.)
        alpha=smooth
        if cut: # the thigh fades out over the shin across the knee, the shin runs on up under it
            if name.endswith('_thigh'):
                dist=cv2.distanceTransform((np.pad(own,((0,0),(0,0)))>.5).astype(np.uint8),cv2.DIST_L2,5)
                o2=(ot[...,3]>127)&(own<.5); dk=cv2.distanceTransform((~o2).astype(np.uint8),cv2.DIST_L2,5)
                alpha=smooth*np.clip(dk/9,0,1)*(cv2.dilate((own>.5).astype(np.uint8),np.ones((5,5)))>0)
            else: alpha=smooth*(cv2.dilate((own>.5).astype(np.uint8),np.ones((21,1)))>0)
        cav=np.clip(tone/np.maximum(fill(G(src,14),np.ones_like(src),2),.02),0,2)/2
        lit=fill(lum,face*(al>.6),1.0)
        if name=='back_head' and who!='marti': lit=np.clip(tone+(lit-tone)*2.2,0,1) # its hair was tiled soft
        if name in LIKE: # its tones brought to those of his profile parts, so a face or a coat does not change light as he turns
            for k in range(len(KINDS)+1):
                m=(lab==k)&(smooth>.5); want=told(LIKE[name],k)
                if m.sum()<40 or want is None: continue
                g=float(np.clip(want/max(float(tone[m].mean()),1e-3),.5,2.2)); s=(lab==k); tone=np.where(s,np.clip(tone*g,0,1),tone); lit=np.where(s,np.clip(lit*g,0,1),lit)
        depth=np.full((h,w),DEPTH[base],np.float32)
        one=[(G((lab==i+1).astype(np.float32),.8 if not face_part or i>1 else dict(marti=2.5,gomez=3.,maceo=7.)[who])) for i in range(6)]
        enc=dict(tone=(tone,lit,depth),norm=(nx*.5+.5,ny*.5+.5,cav),m1=one[:3],m2=one[3:])
        cache[name]=({k:Image.fromarray(np.round(np.clip(np.dstack(list(v)+[alpha]),0,1)*255).astype(np.uint8)) for k,v in enc.items()},fx)
        return cache[name]
    def told(names,k):
        """The mean tone of a material on the first of those parts that has enough of it."""
        for n in names:
            e=maps(n)[0]; t=np.asarray(e['tone']); a1,a2=np.asarray(e['m1']),np.asarray(e['m2']); w=np.dstack([a1[...,:3],a2[...,:3]])/255.
            q=(w[...,k-1] if k else 1-np.clip(w.sum(-1),0,1))*(t[...,3]>127)
            if q.sum()>150: return float((q*t[...,0]).sum()/q.sum()/255)
        return None
    mode=['tone']
    marti.load_part=lambda n:(maps(n)[0][mode[0]],maps(n)[1])
    marti.open_part=lambda n: maps(n)[0][mode[0]]
    #--- A picture of which way he faces, mirrored or turned, faces the other way too.
    def other(im):
        if mode[0]!='norm': return im
        a=np.asarray(im).copy(); a[...,0]=np.where(a[...,3]>0,255-a[...,0],a[...,0]); return Image.fromarray(a)
    mir,fli,spu=marti.mirrored,marti.flipped,marti.spun
    marti.mirrored=lambda im,mx,resample=Image.BICUBIC: other(mir(im,mx,resample)); marti.flipped=lambda im: other(fli(im))
    def spun(im,deg,center): im=spu(im,deg,center); return leant(im,np.radians(deg)) if mode[0]=='norm' else im
    marti.spun=spun
    marti.KNEE_INK=1.0
    halves=marti.halves
    def soft(img,at,normal,margin): # the forearm fades in over the upper arm at the elbow
        f,q=halves(img,at,normal,margin+8 if margin==10 else margin)
        if margin!=10: # the trouser ends straight at the hem, without the shoe's instep
            a=np.asarray(f).copy(); y0=int(at[1])-16; xs=np.nonzero(a[y0,:,3]>127)[0]
            if len(xs): a[y0:,:max(0,xs.min()-2),3]=0; a[y0:,xs.max()+3:,3]=0
            return Image.fromarray(a),q
        a=np.asarray(q).copy(); yy,xx=np.mgrid[:a.shape[0],:a.shape[1]]; k=np.hypot(*normal); d=((xx-at[0])*normal[0]+(yy-at[1])*normal[1])/k; side=((xx-at[0])*normal[1]-(yy-at[1])*normal[0])/k
        line=side[(np.abs(d-6)<1.5)&(a[...,3]>127)] # the forearm's root a half round as broad as the sleeve, no corner past a bent elbow
        if len(line)>4:
            mid,r=(line.max()+line.min())/2,(line.max()-line.min())/2; a[...,3]=(a[...,3]*np.where(d<r-10,np.clip(r-np.hypot(d-(r-10),side-mid)+.5,0,1),1)).astype(np.uint8)
        whole['fore']=Image.fromarray(a.copy())
        a[...,3]=(a[...,3]*np.clip((d+17)/26,0,1)).astype(np.uint8); return f,Image.fromarray(a)
    marti.halves=soft; whole={}
    split=marti.Rig.split_arm
    def split_arm(self,name,*a): # and the whole one kept, to lie under the elbow
        split(self,name,*a); p=copy.copy(self.pieces[name+'_fore']); p.image=whole['fore'].resize(p.image.size,Image.LANCZOS); self.pieces[name+'_fore_whole']=p
    marti.Rig.split_arm=split_arm
    layer=marti.Piece.layer
    def turned(self,size,at,direction,stretch=1.0):
        im=layer(self,size,at,direction,stretch)
        return leant(im,self.matrix(at,direction)[0]) if mode[0]=='norm' else im
    marti.Piece.layer=turned
    rigs={}
    for m in('tone','norm','m1','m2'):
        mode[0]=m; r=rigs[m]=marti.Rig()
        for key in('vaina_full','vaina_empty'):
            p=r.pieces[key]; a=np.asarray(p.image).astype(np.float32)/255; al=a[...,3]; l=a[...,:3]@np.array([.3,.59,.11],np.float32)
            H=inflate(al>.5); gy=cv2.Sobel(H,cv2.CV_32F,0,1,ksize=3)/8; o=np.ones_like(al)
            e=dict(tone=(G(l,1),l,o*DEPTH['vaina']),norm=(o*.5,(-gy/np.sqrt(1+gy*gy))*.5+.5,o*.5),m1=(o*0,)*3,m2=(o,o*0,o*0))[m]
            p.image=Image.fromarray(np.round(np.clip(np.dstack(list(e)+[al]),0,1)*255).astype(np.uint8))
    def frame(pose,width,front=False):
        """One pose as data, 17 channels: tone and pen, depth, alpha, facing, hollows, materials, and his near arm's alpha."""
        o=[]; near=hand=None
        for m in('tone','norm','m1','m2'):
            mode[0]=m; got=marti.render(rigs[m],pose,width,front=front and m=='tone')
            if m=='tone': hand=got[1]; near=np.asarray(got[2])[...,3:] if len(got)>2 else None
            o.append(np.asarray(got[0]))
        if pose.get('back'): # his arms hang behind the coat there: under it, not over
            d=o[0].copy(); d[...,2]=np.where(d[...,2]>200,130,d[...,2]); o[0]=d
        o.append(np.zeros_like(o[0][...,3:]) if near is None else near)
        return np.dstack(o),hand
    mode[0]='tone'
    stand=frame(marti.poses.row('Stand',None,70,24,rigs['tone'])[0],110)[0]
    return frame,means(stand)

# --- Light -------------------------------------------------------------------------------------------------------------------------
lin=lambda c:(np.array(c,np.float32)/255)**2.2
#        cloth, skin, hair, linen, leather, metal, sash
COL={'marti':[(68,63,58),(208,162,132),(50,37,30),(236,229,214),(46,34,28),(190,150,80),(120,90,60)],
     'gomez':[(54,62,84),(206,158,130),(226,221,210),(236,229,214),(58,42,32),(214,172,92),(176,138,74)],
     'maceo':[(146,128,95),(146,100,72),(42,33,29),(232,223,204),(86,54,35),(214,172,92),(120,90,60)]}
FOLD=[.85,1.,.55,.8,.8,.7,.8]
SPEC=[(.035,8),(.06,18),(.10,16),(.03,8),(.35,38),(.9,45),(.12,16)]
WRAP=np.array([[.12]*3,[.34,.24,.19],[.15]*3,[.3]*3,[.0]*3,[.0]*3,[.1]*3],np.float32)
#      the pen's own hatching laid back over the photo, by material: cloth, skin, hair, linen, leather, metal, sash
WEAVE={w:[c,.28,.45,.35,.5,.3,s] for w,c,s in(('marti',.42,.5),('gomez',.62,.7),('maceo',.48,.5))}
def unit(v): v=np.array(v,np.float32); return v/np.linalg.norm(v)
#            key dir (x right=ahead, y down, z to us), key rgb, sky, ground, rim dir, rim rgb, shadow, exposure
LOW_SUN=dict(k=unit((.80,-.38,.42)),key=(1.10,.93,.72),sky=(.13,.155,.20),gnd=(.08,.065,.05),r=unit((-.86,-.42,-.22)),rim=(4.6,3.9,2.9),sh=.75,reach=26,soft=2.6,ev=1.05)
LUM=np.array([.21,.72,.07],np.float32)
# How much of each material's lightness is kept, so what is pale on him does not glow: cloth, skin, hair, linen, leather, metal, sash.
DIM=dict(marti=[.85,.9,1,.62,1,.7,1],gomez=[.8,.9,.5,.5,.9,.6,.8],maceo=[.40,1,1,.45,.8,.55,.8])
# Light; colour kept in the skin and in the rest; times the weave; tint; gain; contrast. SEPIA is his G7, ETCHED his G8.
LOOKS=dict(
 SEPIA=dict(light=dict(LOW_SUN,key=(.70,.62,.52),rim=(1.4,1.2,.95),sh=.82),skin=.16,rest=.14,weave=1.3,tint=(1.10,1,.80),gain=.98,con=1.14),
 ETCHED=dict(light=dict(LOW_SUN,key=(.74,.70,.64),rim=(1.2,1.1,1.),sh=.88),skin=.5,rest=.5,weave=2.3,tint=(1,1,.98),gain=1.02,con=1.22))
def shift(a,dx,dy): return cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(a.shape[1],a.shape[0]))
def shade(buf,who,L,means,cols,weave):
    b=buf.astype(np.float32)/255
    t,e,d,al=[b[...,i] for i in range(4)]
    n=b[...,4:6]*2-1; cav=b[...,6]*2
    w=np.concatenate([b[...,8:11],b[...,12:15]],-1); w=np.dstack([np.clip(1-w.sum(-1),0,1),w]); w/=np.maximum(w.sum(-1,keepdims=True),1e-4)
    soft=w[...,0]+w[...,4]; ez=np.clip((G(al,3.2)-.40)*4,0,1); al=al*(1-soft*(1-ez))
    n=n*.96; nz=np.sqrt(np.clip(1-(n**2).sum(-1),.02,1)); N=np.dstack([n,nz]); N/=np.linalg.norm(N,axis=-1,keepdims=True)
    # Shadows of the limbs nearer us, and the dimming where a limb lies close to another.
    dm=d*al; sh=np.zeros_like(d)
    q=[5,10,16,22,L['reach']]
    for s in q: sh=np.maximum(sh,np.clip((shift(dm,-L['k'][0]*s,-L['k'][1]*s)-d-.03)/.05,0,1)*(1-.35*s/L['reach']))
    sh=G(sh,L['soft'])*L['sh']
    ao=np.zeros_like(d)
    for s in(5,12): ao+=np.clip(G(dm,s)/np.maximum(G(al,s),.05)-d,0,.25)*2.0
    ao=np.clip(1-ao,.3,1)*(.62+.38*np.clip((d-.1)/.4,0,1))
    ao3=ao[...,None]; vis=(1-sh)[...,None]
    ndl=N@L['k']; half=unit(L['k']+np.array([0,0,1])); ndh=np.clip(N@half,0,1); rim=np.clip(N@L['r'],0,1)
    up=(.5-.5*N[...,1])[...,None]
    amb=(np.array(L['sky'],np.float32)*up+np.array(L['gnd'],np.float32)*(1-up))*ao3
    key=np.array(L['key'],np.float32); rc=np.array(L['rim'],np.float32)
    out=np.zeros(t.shape+(3,),np.float32)
    for m in range(7):
        wm=w[...,m]
        if wm.max()<.01: continue
        f=np.clip(t/means[m],.05,2.2)**(FOLD[m]*(1.1 if m==1 else 1))
        f=f*np.clip(1+weave[m]*(e-t)/np.maximum(means[m],.12),.10,2.6)
        wr=WRAP[m]; dif=np.clip((ndl[...,None]+wr)/(1+wr),0,1)
        if m==1: vis_m=vis**np.array([.9,1.,1.05],np.float32)
        else: vis_m=vis
        c=cols[m]*f[...,None]*(amb+key*dif*vis_m)
        ks,p=SPEC[m]; c+=(ks*ndh**p*np.clip(f,.3,1.6)*(1-sh)*np.clip(ao,0,1))[...,None]*key
        c+=(rim**2.0)[...,None]*rc*(cols[m]*1.1+.05)*np.clip(f,.5,1.4)[...,None]*ao3
        out+=c*wm[...,None]
    x=out*L['ev']*1.25
    x=np.clip((x*(1+x/5.5))/(1+x*.72),0,1)      # a film's shoulder
    s=x**(1/2.2)
    return s,al

def look(b,who,name,mm):
    """One frame of buffers in that look: its colours 0 to 1 and its alpha."""
    k=LOOKS[name]; cols=[]
    for m,c in enumerate(COL[who]):
        q=lin(c); y=q@LUM; g=DIM[who][m]
        if m==1: y=y*np.array([1.04,1.,.86],np.float32) # greyed skin leans olive, never lilac
        q=q*g; y=y*g; cols.append(np.clip(y+(q-y)*(k['skin'] if m==1 else k['rest']),0,1).astype(np.float32))
    s,al=shade(b,who,k['light'],mm,cols,[v*(k['weave'] if m!=1 else 1+(k['weave']-1)*.5) for m,v in enumerate(WEAVE[who])])
    y=(s@LUM)[...,None]; s=y+(s-y)*(1-.35*(1-(k['skin']+k['rest'])/2))
    s=s*np.array(k['tint'],np.float32)*k['gain']; s=np.clip(s+.18*(s-G(s,1.6)),0,1)
    return np.clip(.34+(s-.34)*k['con'],0,1),al

# --- Baking ------------------------------------------------------------------------------------------------------------------------
def ready(who):
    global FRAME,MEANS
    FRAME,MEANS=buffers(who)

def picture(s,al):
    q=(np.clip(np.dstack([s,al]),0,1)*255+.5).astype(np.uint8); q[q[...,3]==0]=0
    return Image.fromarray(q)

def lit(job):
    """A pose in each look asked for: its cell, where his hand is, and his near arm over what it holds."""
    pose,width,front,names=job; b,hand=FRAME(pose,width,front); out={}
    for n in names:
        s,al=look(b,MAN,n,MEANS); out[n]=(picture(s,al),hand)+((picture(s,np.minimum(b[...,16]/255.,al)),) if front else ())
    return out

def pen_heads():
    """The pen's own heads, their hair darker than the photographs'."""
    opened=marti.open_part
    marti.open_part=lambda n: Image.open(marti.PARTS/'pen'/f'{n}.png').convert('RGBA') if (marti.PARTS/'pen'/f'{n}.png').exists() else opened(n)

def pen_ready():
    global RIG
    pen_heads()
    marti.poses.RUN_BOB=1.5; RIG=marti.Rig()

def penned(job): return marti.render(RIG,*job[:2],front=job[2])

def pen(pool):
    """His pen sheet, riders and status portrait. Its cells, grips and pads are the ones it had: written as PEN by the INK sheet's table, for bake.py to name."""
    import rider
    pen_heads(); marti.poses.RUN_BOB=1.5; marti.LOOK='PEN'
    marti.render_all=lambda rig,frames,width,front: list(pool.map(penned,[(p,width,front) for p in frames]))
    marti.bake(None); rider.main('marti')

def bake(who,names,pool,only=None,riders=True):
    """The whole sheet in each look by marti.bake, its frames drawn by the pool; each frame is posed once for all the looks."""
    dress(who); kept={}
    def rows(rig,frames,width,front):
        key=len(kept) if marti.LOOK==names[0] else rows.at
        if marti.LOOK==names[0]: kept[key]=list(pool.map(lit,[(p,width,front,names) for p in frames]))
        rows.at=key+1
        return [m[marti.LOOK] for m in kept[key]]
    marti.render_all=rows; marti.ROUND_BITS=1; marti.PORTRAIT=None
    for n in names: marti.LOOK=n; rows.at=0; marti.bake(None,only)
    if riders:
        marti.render=lambda rig,pose,width,front=False: next(iter(pool.map(lit,[(pose,width,front,[marti.LOOK])])))[marti.LOOK]
        import rider
        for n in names: marti.LOOK=n; rider.main(who)

def attempt(who,name,pool,states,path):
    """Rows side by side over a mid tone, to look at."""
    dress(who); rig=marti.Rig(); strips=[]
    for st,ca,wd,n,_ in marti.ROWS:
        if st in states and not ca:
            m=marti.MARGIN*3; F=marti.poses.row(st,ca,wd,n,rig); F=[F[i] for i in sorted({round(i*(n-1)/7) for i in range(8)})]
            strips.append(np.hstack([np.asarray(r[name][0])[m-60:m+510,m-90:] for r in pool.map(lit,[(p,wd+40,False,[name]) for p in F])]))
    W=max(s.shape[1] for s in strips); page=Image.new('RGBA',(W,sum(s.shape[0] for s in strips)),(150,156,148,255)); y=0
    for s in strips: page.alpha_composite(Image.fromarray(s),(0,y)); y+=s.shape[0]
    page.convert('RGB').save(path)

if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    ap=argparse.ArgumentParser()
    ap.add_argument('looks',help='one or more of '+', '.join(LOOKS)+', by commas'); ap.add_argument('who',nargs='*',default=list(WHO))
    ap.add_argument('--try',dest='states',nargs=2,metavar=('ROWS','PNG')); ap.add_argument('--only',nargs='+',help='bake only these rows, the rest kept')
    ap.add_argument('--jobs',type=int,default=6)
    args=ap.parse_args(); names=args.looks.split(',')
    #--- The Unity repo has no Content.mgcb to enter a picture in.
    import pages; sys.path.insert(0,str(ROOT/'tools'/'ballpen')); import build
    pages.sync_mgcb=lambda *a: None; build.register=lambda *a: None
    if names==['PEN']:
        with ProcessPoolExecutor(args.jobs,initializer=pen_ready) as pool: pen(pool)
        sys.exit()
    for who in args.who:
        #--- One man a process: each man's script dresses the one rig.
        if len(args.who)>1:
            import subprocess; subprocess.run([sys.executable,__file__,args.looks,who,'--jobs',str(args.jobs)]+(['--only']+args.only if args.only else []),check=True); continue
        with ProcessPoolExecutor(args.jobs,initializer=ready,initargs=(who,)) as pool:
            if args.states: attempt(who,names[0],pool,args.states[0].split(','),args.states[1])
            else: bake(who,names,pool,args.only,riders=not args.only)
