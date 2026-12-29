import bpy,math,random
from mathutils import Vector as V,Matrix,Quaternion
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
FPS=24; UP=V((0,0,1))
sat=lambda x:min(1.,max(0.,x)); sm=lambda u:(lambda u:u*u*(3-2*u))(sat(u))
def ramp(t,a,b): return sm((t-a)/(b-a))
def mix(a,b,u): return a+(b-a)*u
MATS={}
def mat(c,rough=.6,em=0,metal=0,name=None):
    if isinstance(c,str): c=tuple((int(c[i:i+2],16)/255)**2.2 for i in(0,2,4))
    k=(tuple(c),rough,em,metal,name)
    if k in MATS: return MATS[k]
    m=bpy.data.materials.new(name or 'm'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if em: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=em
    MATS[k]=m; return m
def emis(m,v): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=v
CUR=[None]
def coll(name):
    c=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); CUR[0]=c; return c
def show(*cs):
    for c in bpy.context.scene.collection.children: c.hide_render=c not in cs
def obj(me,m=None,loc=(0,0,0),smooth=True,name='o',parent=None):
    if m is not None: me.materials.append(m)
    if smooth and me.polygons: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); o.location=loc; CUR[0].objects.link(o); o.rotation_mode='QUATERNION'
    if parent: o.parent=parent
    return o
def mesh(v,f,name='me'):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v],[],f); me.update(); return me
def rev(prof,n=20,sx=1,sy=1,cap=True):
    """тело вращения вокруг Z: prof=[(r,z)...]"""
    v=[];f=[]
    for r,z in prof:
        for i in range(n): a=2*math.pi*i/n; v.append((r*math.cos(a)*sx,r*math.sin(a)*sy,z))
    for j in range(len(prof)-1):
        for i in range(n): k=(i+1)%n; f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    if cap: f+= [tuple(range(n))[::-1],tuple((len(prof)-1)*n+i for i in range(n))]
    return mesh(v,f)
def cap_prof(l,r0,r1,k=5):
    p=[(max(1e-4,r0*math.sin(math.pi/2*i/k)),-r0*math.cos(math.pi/2*i/k)) for i in range(k+1)]
    p+=[(mix(r0,r1,i/4),l*i/4) for i in range(1,4)]
    return p+[(max(1e-4,r1*math.cos(math.pi/2*i/k)),l+r1*math.sin(math.pi/2*i/k)) for i in range(k+1)]
def limb(l,r0,r1,m,**k): return obj(rev(cap_prof(l,r0,r1),16),m,**k)
def ball(r,m,loc=(0,0,0),s=(1,1,1),n=20,**k):
    pr=[(max(1e-4,math.sin(math.pi*i/12)),-math.cos(math.pi*i/12)) for i in range(13)]
    me=rev(pr,n); me.transform(Matrix.Diagonal((r*s[0],r*s[1],r*s[2],1))); return obj(me,m,loc,**k)
def cyl(r,h,m,loc=(0,0,0),r2=None,n=32,**k):
    k.setdefault('smooth',False); o=obj(rev([(r,0),(r if r2 is None else r2,h)],n),m,loc,**k); return o
def box(s,m,loc=(0,0,0),bev=0,rot=0,**k):
    x,y,z=[a/2 for a in s]
    me=mesh([(a,b,c) for a in(-x,x) for b in(-y,y) for c in(-z,z)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    k.setdefault('smooth',False); o=obj(me,m,loc,**k); o.rotation_quaternion=Quaternion(UP,rot)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3
    return o
def tube(pts,r,m,n=8,closed=False,**k):
    pts=[V(p) for p in pts]; v=[];f=[]; N=len(pts); t0=None
    for i,p in enumerate(pts):
        t=(pts[(i+1)%N] if (closed or i<N-1) else p)-(pts[i-1] if (closed or i) else p); t.normalize()
        if t0 is None: a=t.orthogonal().normalized()
        else: a=(a-t*a.dot(t)).normalized()
        t0=t; b=t.cross(a); rr=r[i] if isinstance(r,(list,tuple)) else r
        v+=[p+(a*math.cos(2*math.pi*j/n)+b*math.sin(2*math.pi*j/n))*rr for j in range(n)]
    for i in range(N if closed else N-1):
        for j in range(n): q=(i+1)%N; f.append((i*n+j,i*n+(j+1)%n,q*n+(j+1)%n,q*n+j))
    if not closed: f+=[tuple(range(n))[::-1],tuple((N-1)*n+j for j in range(n))]
    return obj(mesh(v,f),m,**k)
def text(s,size,m,loc,rot=(math.pi/2,0,0),ext=.004,align='CENTER',font='C:/Windows/Fonts/ariblk.ttf',**k):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.extrude=ext; c.align_x=align; c.align_y='CENTER'; c.font=bpy.data.fonts.load(font,check_existing=True)
    c.materials.append(m); o=bpy.data.objects.new('t',c); o.location=loc; o.rotation_euler=rot; CUR[0].objects.link(o)
    if k.get('parent'): o.parent=k['parent']
    return o
def light(kind,loc,to,e,size=1,col=(1,1,1),spot=.8,blend=.4):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=col
    if kind=='AREA': l.size=size
    elif kind=='SPOT': l.spot_size=spot; l.spot_blend=blend; l.shadow_soft_size=size*.1
    elif kind=='POINT': l.shadow_soft_size=size*.1
    o=bpy.data.objects.new('l',l); CUR[0].objects.link(o); o.location=loc
    o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); return o
def frame(z,x,at):
    """матрица: ось Z вдоль z, X по возможности вдоль x"""
    z=z.normalized(); x=x-z*x.dot(z)
    x=x.normalized() if x.length>1e-5 else z.orthogonal().normalized()
    return Matrix.Translation(at)@Matrix([x,z.cross(x),z]).transposed().to_4x4()
def ik(a,t,l1,l2,pole):
    d=t-a; L=min(max(d.length,abs(l1-l2)+.02),(l1+l2)*.999); d.normalize(); t=a+d*L
    c=(l1*l1+L*L-l2*l2)/(2*l1*L); p=pole-d*pole.dot(d); p.normalize()
    return a+d*l1*c+p*l1*math.sqrt(max(0,1-c*c)),t
class Man:
    """кукла: pose() считает всё заново на каждый кадр"""
    def __init__(s,skin='d9a07c',top='2d3e63',bottom='30343f',shoes='1a1a1c',hair=None,style=None,h=1.,fem=False,skirt=None,sleeve=1,eyes='1b1b1b',old=False,beard=None):
        s.k=h; K=h; sk=mat(skin,.55); tp=mat(top,.75); bt=mat(bottom,.8); sh=mat(shoes,.4)
        s.P={}; s.fem=fem; w=.86 if fem else 1; s.old=old
        s.l=dict(ua=.285*K,fa=.255*K,th=.43*K,sn=.43*K,sw=.185*K*w,hw=.09*K)
        s.head=bpy.data.objects.new('head',None); CUR[0].objects.link(s.head); s.head.rotation_mode='QUATERNION'; H=s.head
        ball(.135*K,sk,(0,0,.12*K),(.88,.95,1.12),n=28,parent=H)
        ball(.022*K,sk,(0,-.135*K,.105*K),(.85,1.1,1),parent=H)
        for x in(-1,1): ball(.03*K,sk,(x*.12*K,.01*K,.11*K),(.4,.8,1.2),parent=H)
        wm=mat('f5f3ee',.25); bk=mat(eyes,.2); hm=mat(hair,.6) if hair else mat('3a2a20',.6)
        s.eye=[];s.pup=[];s.brow=[]
        for x in(-1,1):
            s.eye.append(ball(.029*K,wm,(x*.047*K,-.112*K,.15*K),(1,.55,1.2),parent=H))
            s.pup.append(ball(.013*K,bk,(x*.047*K,-.129*K,.15*K),(1,.4,1.15),parent=H))
            s.brow.append(tube([(-.03*K,0,0),(0,-.004*K,.006*K),(.03*K,0,0)],.0065*K,mat('cfcfcf' if old else (hair or '2a1d15'),.7),parent=H))
        s.mouth=ball(.03*K,mat('5a1f1c',.5),(0,-.122*K,.05*K),(1,.35,.35),parent=H)
        s.smi=tube([(math.cos(a)*.036*K,-.004*K,.018*K+math.sin(a)*.028*K) for a in [math.pi*(1.08+.84*i/10) for i in range(11)]],.0055*K,mat('5a1f1c',.5),loc=(0,-.122*K,.05*K),parent=H)
        if beard: ball(.1*K,mat(beard,.8),(0,-.055*K,.035*K),(1,.75,.85),parent=H); s.mouth.location.y=-.14*K
        s.hair=[]
        if style:
            top_=ball(.145*K,hm,(0,.022*K,.15*K),(.93,.95,.98),n=28,parent=H); s.hair.append(top_)
            if style=='bun': s.hair.append(ball(.07*K,hm,(0,.07*K,.30*K),parent=H))
            if style=='braid':
                s.hair.append(tube([(.06*K,.1*K,.1*K),(.13*K,.08*K,-.02*K),(.15*K,-.02*K,-.14*K),(.14*K,-.07*K,-.28*K),(.13*K,-.08*K,-.38*K)],[.04*K,.034*K,.034*K,.028*K,.015*K],hm,parent=H))
                s.hair.append(tube([(-.11*K,-.09*K,.22*K),(0,-.135*K,.232*K),(.11*K,-.09*K,.22*K)],.022*K,hm,parent=H))
            if style=='long':
                for x in(-1,1): s.hair.append(tube([(x*.1*K,.02*K,.2*K),(x*.14*K,.01*K,.05*K),(x*.13*K,-.01*K,-.12*K),(x*.1*K,.0,-.24*K)],[.04*K,.05*K,.05*K,.02*K],hm,parent=H))
            if style=='messy':
                r=random.Random(3)
                for i in range(16):
                    a=r.uniform(0,2*math.pi); q=V((math.cos(a)*.1,math.sin(a)*.1+.02,r.uniform(.2,.28)))*K
                    o=limb(.06*K,.028*K,.004*K,hm,parent=H); o.matrix_basis=frame(V((q.x,q.y,q.z-.1*K)),V((1,0,0)),q); s.hair.append(o)
            if style=='curls':
                r=random.Random(5)
                for i in range(46):
                    a=r.uniform(0,math.pi*2); z=r.uniform(-.06,.3); 
                    if math.sin(a)<-.45 and z<.21: continue
                    rr=.135*math.sqrt(max(.08,1-((z-.12)/.2)**2))
                    s.hair.append(ball(r.uniform(.035,.052)*K,hm,(math.cos(a)*rr*K,(math.sin(a)*rr+.02)*K,z*K),n=10,parent=H))
        P=s.P
        P['neck']=limb(.1*K,.045*K,.045*K,sk)
        pr=[(.1,-.09),(.135,-.02),(.128,.1),(.12,.2),(.15,.33),(.165,.42),(.13,.5),(.05,.545)] if fem else [(.1,-.09),(.14,-.02),(.14,.1),(.145,.2),(.17,.33),(.185,.42),(.15,.5),(.05,.545)]
        P['torso']=obj(rev([(r*K,z*K) for r,z in pr],24,1,.66),tp)
        sb=P['torso'].modifiers.new('s','SUBSURF'); sb.render_levels=1
        P['hip']=ball(.15*K,bt if not skirt else mat(skirt,.8),s=(1,.75,.75))
        for x in 'LR':
            P['ua'+x]=limb(s.l['ua'],.056*K,.045*K,tp); P['fa'+x]=limb(s.l['fa'],.045*K,.034*K,tp if sleeve else sk)
            P['cuff'+x]=cyl(.041*K,.03*K,tp)
            hnd=ball(.043*K,sk,s=(.62,1,1.15)); parts=[hnd]
            P['ha'+x]=hnd; s.fing(hnd,sk,K,1 if x=='L' else -1)
            P['th'+x]=limb(s.l['th'],.082*K if not skirt else .11*K,.062*K if not skirt else .095*K,bt if not skirt else mat(skirt,.85)); P['sn'+x]=limb(s.l['sn'],.06*K,.043*K,bt if not skirt else sk)
            P['ft'+x]=ball(.062*K,sh,s=(.8,1.9,.75))
        s.sk=None
        if skirt: s.sk=obj(rev([(.12*K,.08*K),(.165*K,-.02*K),(.22*K,-.25*K),(.27*K,-.5*K)],28,1,.85),mat(skirt,.85))
    def fing(s,h,sk,K,sd):
        for i in range(4):
            y=(-.028+.019*i)*K
            tube([(0,y,.03*K),(.004*K*sd*-1,y,.06*K),(-.018*K*sd,y,.082*K),(-.034*K*sd,y,.088*K)],[.0115*K,.011*K,.0105*K,.008*K],sk,parent=h)
        tube([(0,-.035*K,-.005*K),(-.015*K*sd,-.058*K,.02*K),(-.03*K*sd,-.055*K,.045*K)],[.014*K,.0125*K,.009*K],sk,parent=h)
    def face(s,eye=1,look=(0,0),brow=0,mouth=(1,.3),tilt=0,smile=False):
        K=s.k
        for i,x in enumerate((-1,1)):
            s.eye[i].scale=(1,1,max(.06,eye)); s.pup[i].scale=(1,1,min(1,max(.06,eye)))
            s.pup[i].location=((x*.047+look[0]*.013)*K,-.129*K,(.15+look[1]*.014)*K)
            s.brow[i].location=(x*.048*K,-.128*K,(.198+.014*brow+.012*(eye-1))*K); s.brow[i].rotation_quaternion=Quaternion((0,1,0),x*tilt)
        s.mouth.scale=(mouth[0],1,mouth[1]*2); s.mouth.hide_render=smile; s.smi.hide_render=not smile
    def pose(s,at=(0,0,0),yaw=0,pelvis=(0,0,.93),lean=0,side=0,twist=0,hyaw=0,hpitch=0,hroll=0,hL=None,hR=None,eL=(.6,.5,-.7),eR=(-.6,.5,-.7),fL=None,fR=None,kL=(.15,-1,.1),kR=(-.15,-1,.1),handL=None,handR=None,cz=1):
        """все координаты местные (кукла смотрит в -Y); hL/hR/fL/fR могут быть мировыми, если Matrix-хелпер W"""
        K=s.k; W=Matrix.Translation(V(at))@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(getattr(s,'tip',0),4,'X'); s.W=W; Wi=W.inverted()
        loc=lambda p,d: V(d)*K if p is None else (Wi@p[1] if isinstance(p,tuple) and p[0]=='w' else V(p)*K)
        pv=V(pelvis)*K
        T=Matrix.Translation(pv)@Matrix.Rotation(twist,4,'Z')@Matrix.Rotation(lean,4,'X')@Matrix.Rotation(side,4,'Y')
        s.T=W@T; P=s.P
        P['torso'].matrix_world=W@T@Matrix.Diagonal((1,1,cz,1)); P['hip'].matrix_world=W@Matrix.Translation(pv)
        nk=T@V((0,0,.53*K)); P['neck'].matrix_world=W@frame(T.to_3x3()@UP,V((1,0,0)),nk)
        HM=Matrix.Translation(T@V((0,-.01*K,.6*K)))@Matrix.Rotation(twist+hyaw,4,'Z')@Matrix.Rotation(lean*.3+hpitch,4,'X')@Matrix.Rotation(hroll,4,'Y')
        s.head.matrix_world=W@HM
        for x,sd,h,e,hd,dflt in(('L',1,hL,eL,handL,(.27,-.05,.8)),('R',-1,hR,eR,handR,(-.27,-.05,.8))):
            a=T@V((sd*s.l['sw'],0,.44*K)); t=loc(h,dflt); m,t=ik(a,t,s.l['ua'],s.l['fa'],V(e))
            P['ua'+x].matrix_world=W@frame(m-a,V((1,0,0)),a); P['fa'+x].matrix_world=W@frame(t-m,V((1,0,0)),m)
            P['cuff'+x].matrix_world=W@frame(t-m,V((1,0,0)),t-(t-m).normalized()*.03*K)
            z=(t-m).normalized()
            if hd: P['ha'+x].matrix_world=Matrix.Translation(W@(t+z*.03*K))@hd.to_4x4()
            else: P['ha'+x].matrix_world=W@frame(z,V((1,0,0)) ,t+z*.03*K)
        for x,sd,ft,k in(('L',1,fL,kL),('R',-1,fR,kR)):
            a=pv+V((sd*s.l['hw'],0,-.02*K)); t=loc(ft,(sd*.11,0,.075)); m,t=ik(a,t,s.l['th'],s.l['sn'],V(k))
            P['th'+x].matrix_world=W@frame(m-a,V((1,0,0)),a); P['sn'+x].matrix_world=W@frame(t-m,V((1,0,0)),m)
            P['ft'+x].matrix_world=W@Matrix.Translation(t+V((0,-.05*K,-.03*K)))
        if s.sk:
            sit=pelvis[2]<.8; s.sk.hide_render=sit; s.sk.matrix_world=W@Matrix.Translation(pv)
            for x in 'LR': P['th'+x].hide_render=not sit
    def W3(s,p): return s.W@(V(p)*s.k)
class Guitar:
    def __init__(s,color=None):
        with bpy.data.libraries.load(str(ROOT/'guitar.blend')) as (a,b): b.objects=[n for n in a.objects]
        s.o={}
        for o in b.objects: CUR[0].objects.link(o); s.o[o.name.split('.')[0]]=o
        s.root=s.o['g_root']; s.root.rotation_mode='QUATERNION'; s.m={}
        for o in s.o.values():
            if o.type=='MESH':
                for sl in o.data.materials:
                    if sl: s.m[sl.name.split('.0')[0] if not sl.name.startswith('Red') else sl.name]=sl
        s.str=[s.m['Струна %d'%i] for i in range(1,7)]; s.car=[s.m['Лад %d'%i] for i in range(1,5)]
        s.drl=[m for n,m in s.m.items() if n.startswith('DRL')]; s.red=[m for n,m in s.m.items() if n.startswith('Red')]
        s.lens=[m for n,m in s.m.items() if n.startswith('Far lens')]
        if color:
            for n in('bronze','frame','body','teal','gold','copper'):
                if n in s.m: s.m[n].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=mat(color).node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value
        s.set()
    def set(s,plat=.042,cars=(-.021,-.0042,.0042,.021),lit=(0,0,0,0),strg=(0,)*6,head=6,red=6):
        s.o['g_plat'].location=(0,plat,0)
        for i in range(4): s.o['g_t%d'%(i+1)].location=(cars[i],0,0); emis(s.car[i],lit[i]*3)
        for m,v in zip(s.str,strg): emis(m,v*5)
        for m in s.drl: emis(m,head)
        for m in s.lens: emis(m,head*.6)
        for m in s.red: emis(m,red)
        s.plat=plat
    def at(s,M): s.root.matrix_world=M
    def p(s,x,y,z): return s.root.matrix_world@V((x,y,z))
HOLD=Matrix(((0,-1,0),(0,0,-1),(1,0,0)))      # гитара x->вверх, -y->влево героя, z->вперёд
def play(man,g,t,at=(0,0,0),yaw=0,strum=0,plat=None,tilt=.22,scale=1.,nod=0,off=(-.05,-.185,.17),lean=-.04,**k):
    """герой держит гитару и бьёт по струнам; strum -1..1"""
    kw=dict(at=at,yaw=yaw,lean=lean+nod*.05,hpitch=.18+nod*.16,hyaw=.25); kw.update(k); pv=V(kw.get('pelvis',(0,0,.93)))
    K=man.k; W=Matrix.Translation(V(at))@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(getattr(man,'tip',0),4,'X')
    G=W@Matrix.Translation((pv+V(off))*K)@Matrix.Rotation(-tilt,4,'Y')@HOLD.to_4x4()@Matrix.Scale(scale,4)@Matrix.Translation((0,-.66,0)); g.at(G)
    if plat is not None: g.plat=plat; g.o['g_plat'].location.y=plat
    r=g.p(.045+strum*.045,.69,.062); l=g.p(-.052,g.plat+.022,.0)
    R=G.to_3x3().normalized()
    hr=frame(R@V((-.35,-1,-.15)),R@V((0,0,1)),V()).to_3x3(); hl=frame(R@V((.25,-.1,1)),R@V((-1,0,0)),V()).to_3x3()
    man.pose(hL=('w',l),hR=('w',r),handL=hl,handR=hr,eL=(.5,.1,-1),eR=(-1,.35,-.2),**kw)
def cam(c,loc,to,lens=35,roll=0,fstop=None,focus=None):
    c.location=loc; q=(V(to)-V(loc)).to_track_quat('-Z','Y'); c.rotation_mode='QUATERNION'; c.rotation_quaternion=q@Quaternion((0,0,1),roll); c.data.lens=lens
    c.data.clip_start=.02; c.data.dof.use_dof=bool(fstop)
    if fstop: c.data.dof.aperture_fstop=fstop; c.data.dof.focus_distance=focus or (V(to)-V(loc)).length
def room(w,d,h,wall,floor,back=0):
    """комната без передней стены: задняя стена на y=back"""
    box((w,d,.1),floor,(0,back-d/2,-.05)); box((w,.1,h),wall,(0,back+.05,h/2))
    for x in(-1,1): box((.1,d,h),wall,(x*(w/2+.05),back-d/2,h/2))
    box((w,.03,.12),mat('efe9dd',.5),(0,back-.015,.06))
class Crowd:
    def __init__(s,x0,x1,y0,y1,z=0,n=220,seed=1,col=('17171f','20202c','2a1f2c'),dz=0):
        r=random.Random(seed); s.g=[]
        for k in range(6):
            v=[];f=[]
            for i in range(n//6):
                y=r.uniform(y0,y1); p=V((r.uniform(x0,x1),y,z+dz*(y-y0)/(y1-y0) if y1!=y0 else z)); h=r.uniform(1.5,1.85)
                def add(prof,off,R=Matrix(),n=8):
                    b=len(v)
                    for rr,zz in prof:
                        for j in range(n): a=2*math.pi*j/n; v.append(p+off+R@V((rr*math.cos(a),rr*math.sin(a),zz)))
                    for a in range(len(prof)-1):
                        for j in range(n): f.append((b+a*n+j,b+a*n+(j+1)%n,b+(a+1)*n+(j+1)%n,b+(a+1)*n+j))
                add([(.15,.5),(.2,h-.45),(.17,h-.32),(.05,h-.25)],V()); add([(.02,h-.26),(.09,h-.2),(.105,h-.12),(.08,h-.03),(.01,h)],V())
                if r.random()<.7:
                    for sd in(-1,1):
                        if r.random()<.75: add([(.045,0),(.035,.5),(.045,.56),(.01,.6)],V((sd*.2,0,h-.4)),Matrix.Rotation(sd*r.uniform(0,.35),3,'Y')@Matrix.Rotation(r.uniform(-.3,.2),3,'X'))
            s.g.append(obj(mesh(v,f),mat(col[k%len(col)],.8)))
    def bob(s,t,bpm=136,a=.09):
        for k,o in enumerate(s.g): o.location.z=a*abs(math.sin(math.pi*(t*bpm/60+(k%3)*.13)))
class Stage:
    """сцена с лучами и толпой; артист в (0,0,1), зрители в -Y"""
    def __init__(s,hue=((.1,.5,1),(1,.12,.35),(1,.6,.15)),n=260):
        box((14,7,1),mat('121217',.35),(0,.8,.5)); box((22,.1,9),mat('08080c',.9),(0,4.4,4.5)); box((80,60,.02),mat('0a0a0f',.8),(0,-20,0))
        for x in(-5,-3.4,3.4,5):
            for z in(1.5,2.5): box((1.4,.8,.95),mat('17171b',.6),(x,2.6,z),.03); 
            for z in(1.5,2.5):
                o=cyl(.36,.02,mat('2c2c33',.5),(x,2.19,z)); o.rotation_quaternion=Quaternion((1,0,0),math.pi/2)
        for z in(6.4,6.9): box((13,.08,.08),mat('30303a',.4,metal=1),(0,2.4,z))
        s.beam=[];s.sp=[]
        for i in range(7):
            x=-5.4+1.8*i; c=hue[i%len(hue)]; m=bpy.data.materials.new('beam'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
            o_=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); lw=nt.nodes.new('ShaderNodeLayerWeight'); mt=nt.nodes.new('ShaderNodeMath'); g=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); m2=nt.nodes.new('ShaderNodeMath')
            e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=1.0; lw.inputs[0].default_value=.35
            nt.links.new(g.outputs['Generated'],sp.inputs[0]); mt.operation='SUBTRACT'; mt.inputs[0].default_value=1; nt.links.new(lw.outputs['Facing'],mt.inputs[1])
            m2.operation='MULTIPLY'; nt.links.new(mt.outputs[0],m2.inputs[0]); m3=nt.nodes.new('ShaderNodeMath'); m3.operation='MULTIPLY'; m3.inputs[1].default_value=.13; m4=nt.nodes.new('ShaderNodeMath'); m4.operation='SUBTRACT'; m4.inputs[0].default_value=1; nt.links.new(sp.outputs[2],m4.inputs[1]); nt.links.new(m4.outputs[0],m3.inputs[0]); nt.links.new(m3.outputs[0],m2.inputs[1])
            nt.links.new(m2.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o_.inputs[0]); m.surface_render_method='BLENDED'
            b=obj(rev([(.06,0),(.95,8)],24,cap=False),m,(x,2.3,6.5)); b.visible_shadow=False; s.beam.append(b)
            if i%2==0: s.sp.append(light('SPOT',(x,1.6,6.4),(x*.15,0,1.6),700,1,c,.5))
        s.key=light('AREA',(-1.8,-3.2,4.2),(0,0,1.9),160,1.2,(1,.93,.85)); s.rim=light('AREA',(2.6,2,4),(0,0,2),220,.8,(.5,.75,1))
        s.crowd=Crowd(-9,9,-13,-3.6,n=n)
        s.fl=light('AREA',(0,-9,7),(0,-6,0),260,6,(.35,.45,.9))
    def go(s,t,hit=0):
        for i,b in enumerate(s.beam):
            d=V((math.sin(t*1.7+i*1.1)*.55,-.35+.25*math.sin(t*1.3+i),-1)); b.matrix_world=frame(d,V((1,0,0)),b.location)
        s.crowd.bob(t); s.key.data.energy=160+260*hit
def setup(w=1280,h=720,samples=12):
    sc=bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for c in list(sc.collection.children): sc.collection.children.unlink(c)
    sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=samples; sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.resolution_percentage=100; sc.render.fps=FPS
    sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=93
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
    sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True
    cd=bpy.data.cameras.new('c'); c=bpy.data.objects.new('c',cd); sc.collection.objects.link(c); sc.camera=c; return c
def world(col,e=1):
    b=bpy.context.scene.world.node_tree.nodes['Background']; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=e
