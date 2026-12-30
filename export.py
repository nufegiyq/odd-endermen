# The three endermen: one Java pack, one Bedrock pack and rig.txt (bones and loose pieces for the plugin). No Mojang textures: everything is painted here.
# Every bone is built out of cut boxes, so the same boxes can also be handed out one slice at a time when the wind takes him.
import json,os,random,shutil,zipfile,struct,zlib,math
import motion,crawl,ghost; HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); NS='oddenders'; W=128; n4=lambda q: round(q,4)+0; r=random.Random(11); hexa=lambda s: tuple(int(s[i:i+2],16) for i in(0,2,4)); LOOK='slender'
# --- paint: patches of 32 x 32, near-black next to dark gray, and five that shine
DIM=.72; PATCH=dict(SK=(['35303d','2b2732','221f29','1a1720'],[2,4,4,2]),HI=(['363140','2e2a36','28242f'],[2,3,2]),LO=(['17141c','121016','0d0b10'],None),VOID=(['050406','080609'],None),EYE=(['c24dff','cb5cff','b93df8'],None),CORE=(['eec2ff','e6b2ff'],None),DEEP=(['9a2fd0','a93be0','8a27bd'],None),EDGE=(['5a1c80','662391'],None),UPA=(['332e3c','2d2935','28242f'],[2,3,2]),UPB=(['3d3847','373241','312d3a'],[2,3,2])); AT={k:((i%4)*32,(i//4)*32) for i,k in enumerate(PATCH)}; GLOW={'EYE','CORE','DEEP','EDGE'}
px=[[(0,0,0,0)]*W for _ in range(W)]
for k,(cols,wt) in PATCH.items():
    for y in range(32):
        for x in range(32): c=hexa(r.choices(cols,wt)[0]); px[AT[k][1]+y][AT[k][0]+x]=(*(c if k in GLOW or k[:2]=='UP' else tuple(int(q*DIM) for q in c)),255)
def png(path,alpha=None):
    raw=b''.join(b'\0'+b''.join(bytes((*p[:3],p[3] if not alpha or not p[3] else alpha(x,y))) for x,p in enumerate(row)) for y,row in enumerate(px)); ch=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',W,W,8,6,0,0,0))+ch(b'IDAT',zlib.compress(raw,9))+ch(b'IEND',b''))
# --- bones
B={}; ORDER=[]
def bone(n,par,pv): B[n]=dict(par=par,pv=pv,els=[]); ORDER.append(n)
def box(n,c,s,t='SK',turn=None,cut=None,slice_=0): # middle and size, in the whole drawing; turn=(axis,degrees) round its own middle; cut=(axis, [places]) makes slices 0, 1, 2...
    lo=[c[i]-s[i]/2 for i in range(3)]; hi=[c[i]+s[i]/2 for i in range(3)]; parts=[(lo,hi,slice_)]
    if cut:
        ax,at=cut; at=sorted(at,reverse=True); parts=[]; top=hi[ax]
        for i,y in enumerate(at+[-1e9]):
            y=max(y,lo[ax]); 
            if top>y: l,h_=lo[:],hi[:]; h_[ax]=top; l[ax]=y; parts.append((l,h_,i))
            top=min(top,y)
    for l,h_,i in parts:
        d=[h_[k]-l[k] for k in range(3)]; F={}
        for f,(a,b) in dict(north=(0,1),south=(0,1),east=(2,1),west=(2,1),up=(0,2),down=(0,2)).items():
            w,h2=[max(1,min(32,round(d[k]))) for k in(a,b)]; F[f]=(AT[t][0]+r.randint(0,32-w),AT[t][1]+r.randint(0,32-h2),w,h2)
        B[n]['els'].append(dict(lo=l,hi=h_,F=F,turn=(turn[0],turn[1],[(l[k]+h_[k])/2 for k in range(3)]) if turn else None,slice=i,glow=t in GLOW,t=t))
def head_():
    box('head',(0,HY+.8,HZ+.75),(1.8,5,1.8),slice_=2)
    for i,(x,y) in enumerate(((1.4,6.95),(-1.4,6.95),(1.4,4.45),(-1.4,4.45))): [box('head',(x,HY+y,HZ+z),(2.8,2.5,2.9),slice_=i+4*(z>0)) for z in(-1.45,1.45)]
    box('head',(0,HY+8.4,HZ+.1),(4.6,.6,4.8),slice_=0)
    for g in(1,-1):
        box('lids',(g*1.55,HY+4.95,HZ-2.93),(2,.22,.16),'LO'); box('eyes',(g*1.55,HY+5.1,HZ-2.88),(2.55,1.45,.2),'VOID'); box('eyes',(g*1.55,HY+5.1,HZ-2.96),(2,.95,.2),'EYE',(2,g*5),slice_=(1-g)//2); box('eyes',(g*1.46,HY+5.1,HZ-3.02),(.84,.42,.2),'CORE',(2,g*5),slice_=(1-g)//2)
    box('jaw',(0,HY+2.3,HZ),(5.1,1.9,5.4)); box('jaw',(0,HY+1.2,HZ),(4.1,.5,4.4),'LO')
    top=HY+3.2; D=4.4; Z=HZ-2.7
    for k in range(6):
        u=(k+.5)/6; y=top-D*u; box('maw',(0,y,Z+1),(4.3,D/6+.05,.3),'DEEP' if k<3 else 'EDGE',slice_=k//2); w=4.3*(.82-.5*u); box('maw',(0,y,Z+.86),(w,D/6+.05,.2),'EYE' if k<3 else 'DEEP',slice_=k//2)
        if k<3: box('maw',(0,y,Z+.74),(w*.45,D/6+.05,.2),'CORE' if k<2 else 'EYE',slice_=k//2)
    for g in(1,-1): box('strands',(g*2.15,top-D/2,Z+1.3),(.45,D,1.8),'LO')
    for i,x in enumerate((-1.62,-.85,.12,.95,1.66)): box('strands',(x,top-D/2,Z+.05+(i%2)*.4),(.3+.14*(i%3==0),D,.3),'LO' if i%2 else 'SK')
def hands_(q,X,Y): # hanging down from a wrist at height Y
    for n,sp in(('hand_',.9),('claw_',1.9)):
        box(n+q,(X,Y-.3,0),(1.9,2,1.7),'HI')
        for k in(-1,0,1): # each finger: straight out of the palm, then bent
            a=k*.62; lean=k*(4 if sp<1 else 24); s_,c_=math.sin(math.radians(lean)),math.cos(math.radians(lean)); x0,y0=X+a,Y-1.2; box(n+q,(x0+s_*1.35,y0-c_*1.35,0),(.62,2.9,.62),'SK',(2,lean)); x1,y1=x0+s_*2.7,y0-c_*2.7; l2=lean*.35; s2,c22=math.sin(math.radians(l2)),math.cos(math.radians(l2)); box(n+q,(x1+s2*1.3,y1-c22*1.3,0),(.46,2.8,.46),'LO',(2,l2))
def slender():
    global HY,HZ
    HY=44.8; HZ=-.3
    bone('root',None,(0,0,0)); bone('hips','root',(0,28,0)); bone('body','root',(0,28.5,0)); bone('chest','body',(0,34,0)); bone('head','chest',(0,HY,HZ)); bone('lids','head',(0,HY+4.95,HZ-2.9)); bone('eyes','head',(0,HY+5.1,HZ-2.9)); bone('jaw','head',(0,HY+2.3,HZ+1.4)); bone('maw','head',(0,HY+3.2,HZ-2.7)); bone('strands','head',(0,HY+3.2,HZ-2.7))
    for q,g in(('r',1),('l',-1)):
        bone('leg_'+q,'root',(g*1.9,28,0)); bone('shin_'+q,'leg_'+q,(g*1.9,14.4,0)); bone('foot_'+q,'shin_'+q,(g*1.9,1,0)); bone('arm_'+q,'chest',(g*4.5,41.4,0)); bone('fore_'+q,'arm_'+q,(g*4.5,27.2,0))
        for h_ in('hand_','claw_'): bone(h_+q,'fore_'+q,(g*4.5,13.2,0))
    bone('held','chest',(0,29.6,-9.2))
    box('hips',(0,28.2,.1),(4.6,2.4,2.5)); C3=(1,[39,36.4,33.8,31]); box('body',(0,31.6,.1),(3.9,5,2.3),cut=C3); box('chest',(0,37.6,.1),(5.6,7.6,2.8),cut=C3); box('chest',(0,41.6,0),(7.8,1.5,2.5)); box('chest',(0,43.6,-.1),(1.7,3.9,1.7))
    head_()
    for q,g in(('r',1),('l',-1)):
        X=g*4.5; L=g*1.9; c2=(1,[37,32]); c3=(1,[23,18]); box('arm_'+q,(X,34.3,0),(1.55,14.9,1.55),cut=c2); box('fore_'+q,(X,20.2,0),(1.3,14.6,1.3),cut=c3); box('fore_'+q,(X,27.2,0),(1.75,1.9,1.75),'HI')
        box('leg_'+q,(L,21.3,0),(1.7,14.2,1.7),cut=(1,[24.8,21.3,17.8])); box('shin_'+q,(L,7.7,0),(1.4,14,1.4),cut=(1,[11.2,7.7,4.2])); box('shin_'+q,(L,14.4,0),(1.8,2,1.8),'HI')
        box('foot_'+q,(L,.6,-.6),(1.9,1.2,3))
        for k in(-1,0,1): box('foot_'+q,(L+k*.7,.35,-3),(.5,.7,2.2),'LO',(1,-k*9))
        hands_(q,X,13.2)
def folded(): # drawn standing on straight limbs; crawl.py folds him up
    global HY,HZ
    HY,HZ=crawl.HEAD[1],crawl.HEAD[2]; bone('root',None,(0,0,0)); bone('torso','root',crawl.HIP); bone('chest','root',crawl.MID); bone('neck','root',crawl.SHO); bone('head','root',(0,HY,HZ)); bone('lids','head',(0,HY+4.95,HZ-2.9)); bone('eyes','head',(0,HY+5.1,HZ-2.9)); bone('jaw','head',(0,HY+2.3,HZ+1.4)); bone('maw','head',(0,HY+3.2,HZ-2.7)); bone('strands','head',(0,HY+3.2,HZ-2.7))
    for q,g in(('r',1),('l',-1)):
        for up,lo,(x,y,z),A in(('leg_','shin_',(2.2,13.8,8),crawl.LEG),('arm_','fore_',(4.2,15.6,-5.4),crawl.ARM)):
            bone('aim_'+up+q,'root',(g*x,y,z)); bone(up+q,'aim_'+up+q,(g*x,y,z)); bone(lo+q,up+q,(g*x,y-A,z)); w1,w2,j=(1.8,1.5,2.1) if up=='leg_' else (1.6,1.35,1.9); cut=lambda t: (1,[t-A/3,t-2*A/3])
            box(up+q,(g*x,y-A/2,z),(w1,A+.7,w1),cut=cut(y)); box(lo+q,(g*x,y-A*1.5,z),(w2,A+.7,w2),cut=cut(y-A)); box(lo+q,(g*x,y-A,z),(j,j,j),'HI')
        bone('foot_'+q,'root',(g*3.9,1,7.4)); X,Z=g*3.9,7.4; box('foot_'+q,(X,.6,Z-.6),(1.9,1.2,3)); [box('foot_'+q,(X+k*.7,.35,Z-3),(.5,.7,2.2),'LO',(1,-k*9)) for k in(-1,0,1)]
        X,Z=g*4.8,-8.4
        for n,sp in(('hand_',5),('claw_',22)): # flat on the ground, fingers forward
            bone(n+q,'root',(X,1,Z)); box(n+q,(X,.9,Z),(2,1.6,2.1),'HI')
            for k in(-1,0,1):
                l1,l2=k*sp,k*sp*.4; s1,c1=math.sin(math.radians(l1)),math.cos(math.radians(l1)); x0,z0=X+k*.68,Z-.9; box(n+q,(x0+s1*1.3,.55,z0-c1*1.3),(.62,.62,2.8),'SK',(1,-l1)); x1,z1=x0+s1*2.6,z0-c1*2.6; s2,c2=math.sin(math.radians(l2)),math.cos(math.radians(l2)); box(n+q,(x1+s2*1.2,.35,z1-c2*1.2),(.46,.46,2.6),'LO',(1,-l2))
    bone('held','root',(0,8,-14)); H=crawl.HIP; c=(2,[H[2]-3,H[2]-7,H[2]-10.4]); T=crawl.T_; z=lambda t: H[2]-T*t
    for n,t0,t1,w,h_ in(('torso',-.05,.56,4,2.6),('chest',.42,.8,4.9,3.1),('chest',.6,1.02,6.2,3.4)): box(n,(0,H[1],(z(t0)+z(t1))/2),(w,h_,z(t0)-z(t1)+.7),cut=c)      # two parts, so his back can bend
    box('chest',(0,H[1],z(1)),(9.6,1.9,1.9),slice_=3)
    for k in range(7): t=.04+k*.15; zz=z(t); box('chest' if t>.5 else 'torso',(0,H[1]+1.55+.3*(t>.5),zz),(1.1,1,1.1),'HI',slice_=sum(zz<q for q in c[1]))
    box('neck',(0,crawl.SHO[1],crawl.SHO[2]-2.5),(1.8,1.8,5.6)); head_()
def unraveled(): # no legs: his body thins out into a tail of ash.
    global HY,HZ
    HY,HZ=40.9,-.3; g_=random.Random(12); bone('root',None,(0,0,0)); bone('body','root',ghost.HIP); bone('head','body',(0,HY,HZ)); bone('lids','head',(0,HY+4.95,HZ-2.9)); bone('eyes','head',(0,HY+5.1,HZ-2.9)); bone('jaw','head',(0,HY+2.3,HZ+1.4)); bone('maw','head',(0,HY+3.2,HZ-2.7)); bone('strands','head',(0,HY+3.2,HZ-2.7)); bone('held','body',(0,27,-9.2))
    c=(1,[36.4,33.4,30.4]); box('body',(0,29.2,.1),(4.6,7.6,2.6),cut=c); box('body',(0,35,.1),(6.2,6.6,3.1),cut=c); box('body',(0,38.4,0),(8.4,1.6,2.8)); box('body',(0,40.2,-.1),(1.7,3.6,1.7)); head_()
    crumb=lambda n,x,y,z,s,sl: box(n,(x,y,z),(s,s,s),g_.choice(('SK','SK','HI','LO')),(g_.choice((0,1,2)),g_.uniform(-44,44)),slice_=sl)
    for x,y,z,s_ in((-4.1,39.3,.9,1.3),(-3.2,39.6,1.3,.8),(-4.4,38.2,1.5,.9),(-2.9,33.6,1.7,.8),(-2.4,28.6,1.5,.9)): crumb('body',x,y,z,s_,0 if y>36.4 else 1 if y>33.4 else 3)       # the side that frays
    for x,y,z,s_ in((-2.3,HY+5.6,2.7,.9),(-1.2,HY+7.6,2.6,.7),(-2.9,HY+4.6,1.8,.7)): crumb('head',x,y,z,s_,4)
    for q,g in(('r',1),('l',-1)):
        X=g*4.9; bone('arm_'+q,'body',(X,38.2,0)); bone('fore_'+q,'arm_'+q,(X,26.6,0)); [bone(h_+q,'fore_'+q,(X,15.7,0)) for h_ in('hand_','claw_')]
        box('arm_'+q,(X,32.4,0),(1.65,12.3,1.65),cut=(1,[34.4,30.6])); box('fore_'+q,(X,21.2,0),(1.4,11.2,1.4),cut=(1,[23.4,19.8])); box('fore_'+q,(X,26.6,0),(1.9,2,1.9),'HI'); hands_(q,X,15.7)
    n=ghost.TAIL; L=ghost.SEG; top=ghost.HIP[1]
    for i in range(n):
        T='tail_%d'%i; y=top-L*i; bone(T,'tail_%d'%(i-1) if i else 'root',(0,y,.1))
        wd=(4.3,3.7,2.9,2.1,1.4,.9)[i]; dp=(2.6,2.4,2.1,1.7,1.3,.9)[i]
        if i<3: box(T,(0,y-L*.25,.1),(wd,L*.5+.5,dp),cut=(1,[y-L*.5])); box(T,((-1)**i*.2,y-L*.75,.1),(wd*.9,L*.5+.4,dp*.94),slice_=1)
        else: # the end is loose: pieces that only just hang together
            for k in range(3): u=(k+.5)/3; f=.25*(i-2); s_=wd*(1.05-.2*u); box(T,(g_.uniform(-f,f),y-L*u,.1+g_.uniform(-f,f)),(s_,L/3*(.95-.07*(i-3)),s_*.9),g_.choice(('SK','HI','LO')),(1,g_.uniform(-40,40)),slice_=k//2)
        for k in range((0,1,3,4,4,3)[i]): f=wd*.5+.35+.5*i*.35; a=g_.uniform(0,6.28); crumb(T,f*math.cos(a),y-L*g_.uniform(.1,1),.1+f*.8*math.sin(a),g_.uniform(.4,.85),1 if i<3 else k%2)
    for i,(x,y,z) in enumerate(ghost.MOTES):
        bone(f'ash_{i}','body',(x,y,z)); s_=(1.35,1.1,.9)[i%3]; crumb(f'ash_{i}',x,y,z,s_,0); crumb(f'ash_{i}',x+1.3,y+.7*(-1)**i,z+.9,s_*.6,0); crumb(f'ash_{i}',x-.6,y-1.2,z+1.6,s_*.5,0); crumb(f'ash_{i}',x+.4,y+1.7,z+2.6,s_*.55,0); crumb(f'ash_{i}',x-1.5,y+.5,z+2.2,s_*.4,0)
def bumps(seed): # bumpy skin: small patches that really stand out, one or two shades up
    n_=0
    for n in ORDER:
        base=[c for c in B[n]['els']]
        for c in base:
            lo,hi=c['lo'],c['hi']; L=[hi[k]-lo[k] for k in range(3)]; s=sorted(L)
            if c['t'] not in('SK','HI') or c['turn'] or n in('eyes','lids','maw','strands') or s[0]<1.05 or s[2]<1.6: continue
            n_+=1; g=random.Random(seed*1000+n_); limb=s[1]<2.3; long_=L.index(s[2])
            for a in range(3):
                if limb and a==long_: continue
                u,v=[k for k in range(3) if k!=a]
                for end in(0,1):
                    if n=='jaw' and a==1 and end or n=='head' and a==1 and not end: continue        # where jaw and skull meet
                    want=L[u]*L[v]/(6.2 if limb else 5.4); want=int(want)+(g.random()<want%1); used=[]
                    for _ in range(want*16):
                        if len(used)>=want: break
                        W1=(.75,.95,1.15) if limb else (.9,1.2,1.7,2.1); sz=[g.choice(W1),g.choice(W1)]
                        if limb: sz[0 if u==long_ else 1]=g.choice((1.1,1.6,2.2))
                        if sz[0]>L[u]-.3 or sz[1]>L[v]-.3: continue
                        p=[g.uniform(.15,L[u]-sz[0]-.15),g.uniform(.15,L[v]-sz[1]-.15)]
                        if any(p[0]<q[0]+q[2]+.35 and q[0]<p[0]+sz[0]+.35 and p[1]<q[1]+q[3]+.35 and q[1]<p[1]+sz[1]+.35 for q in used): continue
                        d=g.choice((.16,.2,.26) if limb else (.2,.28,.36)); l,h_=[0]*3,[0]*3; l[u]=lo[u]+p[0]; l[v]=lo[v]+p[1]; h_[u]=l[u]+sz[0]; h_[v]=l[v]+sz[1]; l[a],h_[a]=(hi[a]-.05,hi[a]+d) if end else (lo[a]-d,lo[a]+.05)
                        top=[(l[k]+h_[k])/2 for k in range(3)]; top[a]=h_[a]-.02 if end else l[a]+.02
                        if any(o is not c and all(o['lo'][k]<=top[k]<=o['hi'][k] for k in range(3)) for o in base): continue                        # inside another part of him
                        if n=='head' and a==2 and not end and any(abs(top[0]-e*1.55)<1.3+sz[0]/2 and abs(top[1]-HY-5.1)<.75+sz[1]/2 for e in(1,-1)): continue    # his eyes stay clear
                        used.append((*p,*sz)); q=g.random(); t='UPB' if q<.25 else 'UPA' if q<.75 else 'SK'; F={}
                        for f in('north','south','east','west','up','down'): F[f]=(AT[t][0]+g.randrange(30),AT[t][1]+g.randrange(30),2,2)
                        B[n]['els'].append(dict(lo=l,hi=h_,F=F,turn=None,slice=c['slice'],glow=False,t=t))
# --- blocks he can carry on Bedrock: the player's own game has these textures (top, sides)
BLOCKS=[('grass_block','grass_carried','grass_side_carried'),('dirt','dirt','dirt'),('coarse_dirt','coarse_dirt','coarse_dirt'),('podzol','dirt_podzol_top','dirt_podzol_side'),('mycelium','mycelium_top','mycelium_side'),('sand','sand','sand'),('red_sand','red_sand','red_sand'),('gravel','gravel','gravel'),('clay','clay','clay'),('crimson_nylium','crimson_nylium_top','crimson_nylium_side'),('warped_nylium','warped_nylium_top','warped_nylium_side'),('pumpkin','pumpkin_top','pumpkin_side'),('melon','melon_top','melon_side'),('tnt','tnt_top','tnt_side'),('mud','mud','mud'),('moss_block','moss_block','moss_block')]
def main():
    def w(p,o): os.makedirs(os.path.dirname(p),exist_ok=True); json.dump(o,open(p,'w'),indent=1)
    for d in('jpack','bpack'): shutil.rmtree(d,ignore_errors=True)
    J=f'jpack/assets/{NS}'; os.makedirs(J+'/textures/item'); os.makedirs('bpack/textures/entity'); w('jpack/pack.mcmeta',{"pack":{"description":"New endermen","min_format":97,"max_format":97}}); png(f'{J}/textures/item/{LOOK}.png')
    lit=lambda x,y: 25 if any(a<=x<a+32 and b<=y<b+32 for a,b in(AT[k] for k in GLOW)) else 255; png(f'bpack/textures/entity/enders_{LOOK}.png',lit)          # on Bedrock a low alpha means "shines by itself"
    TINT=[{"type":"minecraft:custom_model_data","index":0,"default":16777215}]; rig=[]; geos=[]; told=[]
    def cubes(els,mid): # -> Java elements round mid, Bedrock cubes
        E=[]; Q=[]
        for c in els:
            lo,hi=c['lo'],c['hi']; e={"from":[n4(8+lo[k]-mid[k]) for k in range(3)],"to":[n4(8+hi[k]-mid[k]) for k in range(3)],**({"light_emission":15,"shade":False} if c['glow'] else {}),"faces":{}}; q={"origin":[n4(-hi[0]),n4(lo[1]),n4(lo[2])],"size":[n4(hi[k]-lo[k]) for k in range(3)],"uv":{}}
            for f,(u,v,fw,fh) in c['F'].items(): s=16/W; e["faces"][f]={"uv":[u*s,v*s,(u+fw)*s,(v+fh)*s],"texture":"#skin","tintindex":0}; q["uv"][f]={"uv":[u,v],"uv_size":[fw,fh]}
            if c['turn']: k,a,p=c['turn']; e["rotation"]={"origin":[n4(8+p[i]-mid[i]) for i in range(3)],"axis":'xyz'[k],"angle":n4(a)}; q["pivot"]=[n4(-p[0]),n4(p[1]),n4(p[2])]; q["rotation"]=[n4(a*(1 if k==2 else -1)) if k==i else 0 for i in range(3)]
            assert all(-16<=x<=32 for x in e["from"]+e["to"]),(e["from"],e["to"]); E.append(e); Q.append(q)
        return E,Q
    ds=lambda i,s: {"identifier":f"geometry.oddenders.{i}","texture_width":s,"texture_height":s,"visible_bounds_width":7,"visible_bounds_height":6,"visible_bounds_offset":[0,1.5,0]}
    for look,build,Q in(('slender',slender,motion),('folded',folded,crawl),('unraveled',unraveled,ghost)):
        B.clear(); ORDER.clear(); build(); bumps(5); rig.append(f'look {look} {Q.SIZE}'); geo=[]; blocks=[]; rs=random.Random(5); pieces=[]
        def model(n,els): w(f'{J}/models/item/{look}_{n}.json',{"textures":{"skin":f"{NS}:item/{LOOK}","particle":f"{NS}:item/{LOOK}"},"elements":els}); w(f'{J}/items/{look}_{n}.json',{"model":{"type":"minecraft:model","model":f"{NS}:item/{look}_{n}","tints":TINT}})
        for n in ORDER:
            b=B[n]; pv=b['pv']; rig.append(' '.join(map(str,['bone',n,b['par'] or '-',*map(n4,pv),1 if b['els'] else 0]))); g={"name":n,"pivot":[-pv[0]+0,pv[1],pv[2]]}
            if b['par']: g["parent"]=b['par']
            geo.append(g); blocks.append(dict(g))
            if not b['els']: continue
            model(n,cubes(b['els'],pv)[0]); loose=n not in('lids','strands','claw_r','claw_l')
            if n not in Q.scales() and loose or n=='maw' or n=='eyes':
                for i in sorted({c['slice'] for c in b['els']}):
                    els=[c for c in b['els'] if c['slice']==i and not(n=='eyes' and not c['glow'])]; mid=[(min(c['lo'][k] for c in els)+max(c['hi'][k] for c in els))/2 for k in range(3)]; s=f'{n}_{i}'; model('s_'+s,cubes(els,mid)[0])
                    P=dict(late=.62*min(1,max(0,(mid[0]+8)/16))+.38*rs.random(),far=24+16*rs.random(),up=5*math.sin(mid[1]*.35)+3*rs.uniform(-.6,1),side=rs.uniform(-7,7),sx=rs.uniform(-80,80),sy=rs.uniform(-100,100)); pieces.append((s,n,mid,P)); rig.append(' '.join(map(str,['slice',s,n,*(n4(mid[k]) for k in range(3)),1 if els[-1]['glow'] else 0,*(n4(v) for v in P.values())])))
            if n in Q.scales() or not loose: g["cubes"]=cubes(b['els'],pv)[1]
            else:
                for s,bn,mid,P in pieces:
                    if bn==n: geo.append({"name":'s_'+s,"parent":n,"pivot":[-mid[0]+0,mid[1],mid[2]],"cubes":cubes([c for c in b['els'] if c['slice']==int(s.rsplit('_',1)[1])],pv)[1]})
        if look=='unraveled': next(q for q in geo if q['name']=='body')['locators']={'middle':[0,25,0]}
        geos.append({"description":ds(look,W),"bones":geo}); told.append((look,Q,pieces)); print(look,sum(1 for b in B.values() if b['els']),'pieces whole,',len(pieces),'in the wind,',sum(len(b['els']) for b in B.values()),'boxes')
        if look!='slender': continue
        uv=lambda: {"uv":[0,0],"uv_size":[16,16]}; cube=lambda fs: {"origin":[-4,25.6,-13.2],"size":[8,8,8],"uv":{f:uv() for f in fs}}
        side=[dict(q) for q in blocks]; tops=[dict(q) for q in blocks]; next(q for q in side if q['name']=='held')['cubes']=[cube(('north','south','east','west','down'))]; next(q for q in tops if q['name']=='held')['cubes']=[cube(('up',))]
        geos+=[{"description":ds('side',16),"bones":side},{"description":ds('top',16),"bones":tops}]
    w('bpack/models/entity/oddenders.geo.json',{"format_version":"1.12.0","minecraft:geometry":geos})
    open('rig.txt','w').write('\n'.join(rig)+'\n'); open('blocks.txt','w').write('\n'.join(q[0] for q in BLOCKS)+'\n'); open('plug/src/enders/Gait.java','w').write(motion.java()); open('plug/src/enders/Crawl.java','w').write(motion.java(crawl)); open('plug/src/enders/Ghost.java','w').write(motion.java(ghost))
    import bedrock; bedrock.write(w,told,BLOCKS); shutil.copy(f'{J}/textures/item/{LOOK}.png','jpack/pack.png'); shutil.copy('jpack/pack.png','bpack/pack_icon.png')
    def pack(d,out): # fixed dates, so the same model always gives the same file
        with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
            for q,ds_,fs in os.walk(d):
                ds_.sort()
                for f in sorted(fs): i=zipfile.ZipInfo(os.path.relpath(os.path.join(q,f),d),(2026,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; z.writestr(i,open(os.path.join(q,f),'rb').read())
    pack('jpack',f'{NS}-java.zip'); pack('bpack',f'{NS}.mcpack'); print('java',os.path.getsize(f'{NS}-java.zip'),'bedrock',os.path.getsize(f'{NS}.mcpack'))
if __name__=='__main__': main()
