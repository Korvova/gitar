from lib import *
from f_klub import acoustic
FACE=Matrix(((1,0,0),(0,0,-1),(0,1,0))).to_4x4()@Matrix.Rotation(math.pi,4,'Z')@Matrix.Translation((0,-.885,0))   # гитара стоит грифом вверх, лицом к нам
def soft(col,e=1.,k=.5,beam=False):
    """светящийся туман (пятно) или луч: прозрачность из шума и градиента"""
    m=bpy.data.materials.new('soft'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
    out=N('ShaderNodeOutputMaterial'); em=N('ShaderNodeEmission'); tr=N('ShaderNodeBsdfTransparent'); mx=N('ShaderNodeMixShader'); tc=N('ShaderNodeTexCoord'); em.inputs[0].default_value=(*col,1); em.inputs[1].default_value=e
    mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; k2=N('ShaderNodeMath'); k2.operation='MULTIPLY'; k2.inputs[1].default_value=k; k2.use_clamp=True; mp=N('ShaderNodeMapping')
    if beam:
        sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sp.inputs[0]); s=N('ShaderNodeMath'); s.operation='SUBTRACT'; s.inputs[0].default_value=1; L(sp.outputs[2],s.inputs[1]); lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.4; f=N('ShaderNodeMath'); f.operation='SUBTRACT'; f.inputs[0].default_value=1; L(lw.outputs['Facing'],f.inputs[1]); L(s.outputs[0],mu.inputs[0]); L(f.outputs[0],mu.inputs[1])
    else:
        no=N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; no.inputs['Detail'].default_value=5; L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],no.inputs['Vector']); r=N('ShaderNodeMapRange'); r.inputs[1].default_value=.42; r.inputs[2].default_value=.75; L(no.outputs[0],r.inputs[0])
        gm=N('ShaderNodeMapping'); gm.inputs['Location'].default_value=(-1,-1,0); gm.inputs['Scale'].default_value=(2,2,0); L(tc.outputs['UV'],gm.inputs[0]); gr=N('ShaderNodeTexGradient'); gr.gradient_type='SPHERICAL'; L(gm.outputs[0],gr.inputs[0]); L(r.outputs[0],mu.inputs[0]); L(gr.outputs[1],mu.inputs[1])
    L(mu.outputs[0],k2.inputs[0]); L(k2.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs[0]); m.surface_render_method='BLENDED'; return m,mp,k2
def fog(loc,w,h,col,e=1.,k=.5):
    me=mesh([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[(0,1,2,3)]); u=me.uv_layers.new()
    for i,q in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[i].uv=q
    m,mp,kk=soft(col,e,k); o=obj(me,m,loc,smooth=False); o.visible_shadow=False; return o,mp,kk
def beam(r,l,col,e=1.,k=.4): m,_,kk=soft(col,e,k,True); o=obj(rev([(.03,0),(r,l)],28,cap=False),m); o.visible_shadow=False; return o,kk
def gear(r,n,w,m,loc,sp=5):
    """шестерня в плоскости XZ: зубья, обод, спицы, ступица"""
    e=bpy.data.objects.new('gear',None); CUR[0].objects.link(e); e.location=loc; e.rotation_mode='QUATERNION'; h=r*4.4/n; P=[]
    for i in range(n):
        for a,q in((-.27,r-h/2),(-.16,r+h/2),(.16,r+h/2),(.27,r-h/2)): t=2*math.pi*(i+a)/n; P.append((q*math.cos(t),q*math.sin(t)))
    ri=r*.74; K=len(P); v=[];f=[]
    for y in(-w/2,w/2): v+=[(x,y,z) for x,z in P]+[(ri*math.cos(2*math.pi*(i/4-.27/4*0)/n),y,ri*math.sin(2*math.pi*(i/4)/n)) for i in range(K)]
    for i in range(K): j=(i+1)%K; f+=[(i,j,K+j,K+i),(2*K+j,2*K+i,3*K+i,3*K+j),(j,i,2*K+i,2*K+j),(K+i,K+j,3*K+j,3*K+i)]
    o=obj(mesh(v,f),m,parent=e,smooth=False); b=o.modifiers.new('b','BEVEL'); b.width=.006; b.segments=2; b.limit_method='ANGLE'
    for i in range(sp): a=2*math.pi*i/sp; q=box((ri*1.02,w*.6,r*.1),m,(ri*.5*math.cos(a),0,ri*.5*math.sin(a)),.006,parent=e); q.rotation_quaternion=Quaternion((0,1,0),-a)
    for q,ww in((r*.2,1.5),(r*.09,2.1)): c_=cyl(q,w*ww,m,(0,w*ww/2,0),parent=e); c_.rotation_quaternion=Quaternion((1,0,0),math.pi/2)
    return e
def build(c):
    # 1. шестерни в тумане
    A=coll('shest'); br=[mat(q,.32,metal=1) for q in('b98242','8a5a34','c9a566','6d5a4c')]; GR=[]
    def gg(r,n,x,y,z,s,ph=0,k=0): GR.append((gear(r,n,.09,br[k],(x,y,z)),s*18/n,ph)); return GR[-1]
    gg(.62,24,-.35,0,1.2,1,0,0); gg(.36,14,.6,0,1.42,-1,.12,2); gg(.29,11,.98,.0,.9,1,.2,1); gg(.95,36,.85,.55,2.1,-1,0,3); gg(.8,30,-1.45,.4,2.15,-1,.1,1); gg(.5,19,-1.35,.05,.62,-1,.1,2); gg(1.5,54,.1,1.3,.6,1,0,3); gg(.22,9,.17,-.32,.72,-1.5,0,2); gg(.42,16,1.6,-.25,1.75,1,0,0)
    k1=light('AREA',(-2.2,-2.2,3.2),(0,0,1.2),150,1.2,(1,.68,.36)); light('AREA',(2.8,.4,2.6),(0,0,1.3),150,1.0,(.35,.55,1)); light('AREA',(0,2.6,1),(0,0,1.3),120,2,(.9,.6,.35)); box((14,.1,9),mat('0a0c12',1),(0,3,2))
    fa=[fog((-.6,-.6,.7),4.6,2.2,(.35,.42,.55),.5,.8),fog((.9,-.95,.9),4.4,2.2,(.5,.42,.34),.45,.7),fog((0,.9,1.2),7,4,(.25,.33,.5),.5,.9)]
    # 2. зал учебников
    Z=coll('zal'); box((40,30,.1),mat('2c2a30',.8),(0,0,-.05)); box((40,.2,14),mat('2f333f',.95),(0,4.2,7)); r=random.Random(11); bc=[mat(q,.75) for q in('6a2e2a','2f4a5a','6b5a34','3d5140','57405f','7a4a2c','39404f')]; pg=mat('cbbf9f',.9)
    def book(x,y,z,a,s=1.,tl=0):
        w,d,h=r.uniform(.24,.34)*s,r.uniform(.32,.42)*s,r.uniform(.04,.085)*s; q=Quaternion(UP,a); m=r.choice(bc)
        for dz in(0,h): box((w,d,.008),m,(x,y,z+dz),rot=a)
        box((.01,d,h),m,V((x,y,z+h/2))+q@V((-w/2,0,0)),rot=a); box((w-.02,d-.025,h-.008),pg,(x,y,z+h/2),rot=a); return h+.008
    for i in range(46):
        x=r.uniform(-4.4,4.4); y=r.uniform(.2,3.6)
        if abs(x)<.8 and y<1.2: continue
        z=0; H=r.uniform(.5,1.4)+max(0,y-.6)*r.uniform(.4,1.1)
        while z<H: z+=book(x+r.uniform(-.05,.05),y+r.uniform(-.05,.05),z,r.uniform(-.5,.5)+(1.57 if r.random()<.4 else 0))
    for i in range(26): book(r.uniform(-2.8,2.8),r.uniform(-1.6,-.2),0,r.uniform(0,6)) if i%2 else book(r.choice((-1,1))*r.uniform(1.0,2.8),r.uniform(-1.8,.6),0,r.uniform(0,6))
    for x in(-3.6,3.6): cyl(.38,9,mat('1c2029',.95),(x,2.9,0))
    box((1.3,.05,3.2),mat('9cc4ff',.5,2.2),(-1.5,4.05,4.3)); [box((.06,.09,3.2),mat('1c1f28',.8),(-1.5+dx,4.0,4.3)) for dx in(-.64,-.2,.22,.64)]; [box((1.3,.09,.06),mat('1c1f28',.8),(-1.5,4.0,z)) for z in(2.8,3.7,4.6,5.5)]
    mb,_,_=soft((.45,.65,1),.7,.17,True); q=obj(rev([(.5,0),(1.7,6)],28,cap=False),mb); q.visible_shadow=False; q.matrix_world=frame(V((1.35,-4.0,-4.0)),V((1,0,0)),V((-1.5,3.8,4.6)))
    light('SPOT',(-1.7,-2.2,4.8),(0,0,.9),1500,1.5,(.62,.78,1),.75,.8); light('AREA',(2.6,-2.4,1.6),(0,0,.9),45,1.2,(1,.7,.42)); light('AREA',(1.4,2.2,2.6),(0,0,1),90,1,(.5,.65,1))
    bo=mat('e3dac2',.6); dk=mat('0c0a0a',.9); sd=bpy.data.objects.new('skel',None); Z.objects.link(sd)
    def kost(a,b,rr=.016):
        a,b=V(a),V(b); tube([a,a.lerp(b,.12),a.lerp(b,.88),b],[rr*1.5,rr*.8,rr*.8,rr*1.5],bo,parent=sd); ball(rr*1.75,bo,a,n=10,parent=sd); ball(rr*1.75,bo,b,n=10,parent=sd)
    tube([(0,.02,.5),(0,.06,.72),(0,.05,.9),(0,.01,1.06)],.02,bo,parent=sd); [ball(.031,bo,(0,.02+.04*math.sin(i/9*3),.54+.055*i),(1,1,.55),n=10,parent=sd) for i in range(10)]
    for i in range(6): w=(.10,.125,.14,.145,.135,.11)[i]; z=.7+.052*i; tube([(w*math.sin(a),.05-w*.78*math.cos(a)*-1-w*.35,z-.045*(1-math.cos(a+math.pi))*.6) for a in[2*math.pi*j/22 for j in range(22)]],.0085,bo,closed=True,parent=sd)
    tube([(-.13,.03,.5),(-.06,.05,.56),(.06,.05,.56),(.13,.03,.5)],.034,bo,parent=sd); tube([(-.17,.03,1.0),(0,-.03,.985),(.17,.03,1.0)],.012,bo,parent=sd)
    for s,el,ha in((1,(.33,-.02,.78),(.36,-.27,.86)),(-1,(-.32,-.05,.76),(-.12,-.29,.72))): kost((s*.17,.03,1.0),el); kost(el,ha,.013); ball(.026,bo,ha,n=10,parent=sd); [tube([V(ha),V(ha)+V((-.03*s+.014*j,-.03,-.03)),V(ha)+V((-.04*s+.017*j,-.02,-.075))],.0065,bo,parent=sd) for j in range(4)]; kost((s*.1,.02,.5),(s*.17,-.42,.52),.02); kost((s*.17,-.42,.52),(s*.15,-.4,.06),.017); ball(.045,bo,(s*.15,-.46,.035),(.8,1.8,.6),parent=sd)
    sk=bpy.data.objects.new('skull',None); Z.objects.link(sk); sk.parent=sd; sk.location=(0,-.0,1.1); sk.rotation_mode='QUATERNION'
    ball(.112,bo,(0,.0,.1),(.9,1.05,1),n=28,parent=sk); ball(.07,bo,(0,-.055,.035),(.95,.85,.8),parent=sk); [ball(.03,dk,(x*.042,-.096,.095),(1,.55,1.1),parent=sk) for x in(-1,1)]; ball(.014,dk,(0,-.114,.05),(.8,.5,1.3),n=10,parent=sk); jaw=ball(.056,bo,(0,-.05,-.02),(1,.95,.45),parent=sk); tz=[box((.013,.012,.018),mat('f5efdc',.5),(-.036+.0145*i,-.108+.0011*(i-2.5)**2*.6,.004),parent=sk) for i in range(6)]
    n0=len(Z.objects); gt,fc=acoustic('8a5a30','3a2418',.92); 
    for o in list(Z.objects)[-9:]: o.hide_render=True
    gt.rotation_mode='QUATERNION'; gt.matrix_world=Matrix.Translation((-.16,-.22,.68))@Matrix.Rotation(math.pi/2-.3,4,'Y')@Matrix.Translation((0,0,-.22))
    m=mat('4a3222',.7); box((.5,.46,.05),m,(0,.08,.43),.01); box((.5,.05,.75),m,(0,.32,.8),.01); [box((.05,.05,.42),m,(x,y,.21)) for x in(-.21,.21) for y in(-.11,.27)]
    pt=mat('dfe6ee',.8,.35)
    def web(p,u,w,R,n=9,k=5,a0=0,a1=6.283):
        p,u,w=V(p),V(u).normalized(),V(w).normalized(); A_=[a0+(a1-a0)*i/(n-1) for i in range(n)]; rr=[R*r.uniform(.75,1.1) for _ in A_]; d=lambda i,q: p+(u*math.cos(A_[i])+w*math.sin(A_[i]))*rr[i]*q
        for i in range(n): tube([p,d(i,1)],.0011,pt,n=4)
        for j in range(1,k+1): tube([d(i,j/(k+.4)*(1 if i%2 else .93)) for i in range(n)],.0009,pt,n=4)
    web((.4,-.1,1.12),(1,0,.1),(0,.1,1),.33); web((-.3,-.1,1.0),(1,.2,0),(0,.3,1),.24); web((.16,-.3,.56),(1,0,0),(0,.1,-1),.26,6,5,0,3.14); web((-.12,-.12,1.2),(-1,.1,-.2),(0,.2,-1),.3,6,4,0,1.9)
    du=[(ball(.005,mat('cfe0ff',.8,2.5),n=6),V((r.uniform(-2.2,2.2),r.uniform(-2.6,.6),r.uniform(.2,2.9)))) for _ in range(70)]
    # 3. гроза, повозка с сияющим ящиком
    S=coll('groza'); box((90,90,.1),mat('1d2420',.95),(0,20,-.05)); box((90,2.6,.02),mat('3a322a',.95),(0,0,.01)); [box((90,.22,.03),mat('241f1a',.9),(0,y,.015)) for y in(-.42,.42)]
    for i in range(9): ball(1,mat(('10161c','0c1116')[i%2],1),(-26+6.6*i,14+3*(i%3),-1),(7,3,r.uniform(3.2,6)))
    for x,y,h in((-5.2,3.2,3.2),(6.6,3.8,3.9),(10.5,2.8,3.0),(-9.5,4.5,3.6),(-2.2,6.5,3.3)):
        tk=mat('0b0c0e',.95); tube([(x,y,0),(x+.1,y,h*.4),(x-.1,y,h*.8),(x+.15,y,h)],[.17,.12,.08,.03],tk)
        for j in range(7): a=r.uniform(-1.3,1.3); z=h*r.uniform(.42,.9); l=r.uniform(.6,1.3); q=V((x,y,z)); tube([q,q+V((math.sin(a)*l*.5,0,l*.3)),q+V((math.sin(a)*l,0,l*.42)),q+V((math.sin(a)*l*1.2,0,l*.8))],[.05,.035,.022,.008],tk)
    T_=bpy.data.objects.new('tel',None); S.objects.link(T_); wd=mat('5a3c28',.8); dw=mat('38251a',.85); box((2.0,1.0,.07),wd,(0,0,.72),.01,parent=T_); [box((2.0,.05,.2),wd,(0,y,.85),.01,parent=T_) for y in(-.5,.5)]; WH=[]
    for x in(-.62,.62):
        for y in(-.62,.62):
            w=bpy.data.objects.new('wh',None); S.objects.link(w); w.parent=T_; w.location=(x,y,.45); w.rotation_mode='QUATERNION'; tube([(.42*math.cos(a),0,.42*math.sin(a)) for a in[2*math.pi*j/28 for j in range(28)]],.035,dw,closed=True,parent=w); WH.append(w)
            for j in range(4): a=math.pi*j/4; tube([(.41*math.cos(a),0,.41*math.sin(a)),(-.41*math.cos(a),0,-.41*math.sin(a))],.017,dw,parent=w)
            ball(.07,dw,parent=w,n=12)
    def yashik(p,e_,k=1.):
        e=bpy.data.objects.new('ya',None); CUR[0].objects.link(e); e.location=p; bk=mat('2a1d17',.5); g=bpy.data.materials.new('sv'); g.use_nodes=True; b=g.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.62,.22,1); b.inputs['Emission Strength'].default_value=e_
        kr=bpy.data.objects.new('kr',None); CUR[0].objects.link(kr); kr.parent=e; kr.location=(0,.25*k,.36*k); kr.rotation_mode='QUATERNION'
        box((1.3*k,.5*k,.34*k),bk,(0,0,.17*k),.012*k,parent=e); box((1.26*k,.46*k,.02*k),g,(0,0,.35*k),parent=e); box((1.32*k,.52*k,.09*k),bk,(0,-.25*k,.05*k),.012*k,parent=kr)
        zl=mat('c79a4a',.3,metal=1)
        for x in(-.62,-.22,.22,.62): box((.05*k,.52*k,.35*k),zl,(x*k,0,.172*k),.004,parent=e); box((.05*k,.535*k,.1*k),zl,(x*k,-.25*k,.05*k),.004,parent=kr)
        return e,kr,g
    ya,_,yg=yashik((-.15,0,.76),16,.95); ya.parent=T_; yl=light('POINT',(-.15,-.75,1.35),(0,0,0),70,3,(1,.62,.25)); yl.parent=T_; yh,_,yk=fog((-.15,-.4,1.2),3.4,2.4,(1,.55,.2),.7,.5); yh.parent=T_
    pl=mat('20242c',.9); obj(rev([(.33,0),(.27,.35),(.2,.62),(.1,.78)],20,1,.8),pl,(.82,0,.76),parent=T_); ball(.14,pl,(.84,0,1.6),(1,.95,1.15),parent=T_); ball(.095,mat('050506',1),(.91,-.03,1.58),(1,1,1.1),parent=T_); tube([(.85,-.2,1.32),(1.05,-.26,1.16),(1.25,-.2,1.2)],[.06,.05,.035],pl,parent=T_)
    lo=mat('2b211d',.8); gm_=mat('15100e',.9); LG=[]; ball(.33,lo,(2.35,0,1.12),(1.75,.85,.95),parent=T_); ball(.3,lo,(2.75,0,1.16),(1,.85,1),parent=T_); ball(.31,lo,(1.95,0,1.16),(1,.9,1.02),parent=T_)
    hd=bpy.data.objects.new('hd',None); S.objects.link(hd); hd.parent=T_; hd.location=(2.9,0,1.3); hd.rotation_mode='QUATERNION'; tube([(-.02,0,-.08),(.18,0,.22),(.34,0,.5)],[.2,.15,.11],lo,parent=hd); tube([(.27,0,.56),(.45,0,.48),(.64,0,.3)],[.1,.095,.06],lo,parent=hd); [limb(.09,.03,.006,lo,loc=(.28,y,.62),parent=hd) for y in(-.05,.05)]; tube([(-.1,0,.12),(.06,0,.38),(.2,0,.62)],[.05,.07,.04],gm_,parent=hd)
    hv=tube([(1.68,0,1.3),(1.48,0,1.15),(1.42,0,.75)],[.05,.075,.02],gm_,parent=T_); [tube([(1.0,y,.8),(1.9,y,.98),(2.75,y,1.05)],.02,dw,parent=T_) for y in(-.32,.32)]
    for x,y in((1.95,-.14),(1.95,.14),(2.78,-.14),(2.78,.14)): LG.append((x,y,limb(.5,.075,.05,lo),limb(.46,.048,.035,lo),ball(.055,gm_,s=(1.2,1,.8))))
    MO=mat('dfe9ff',.5,30); ml=[]
    for sx,s0 in((-3.2,3),(3.6,9)):
        rr=random.Random(s0); p=V((sx,12.5,11)); P=[p.copy()]
        while p.z>1.6: p=p+V((rr.uniform(-.6,.6),0,-rr.uniform(.5,1.0))); P.append(p.copy())
        a=[tube(P,.045,MO,n=5)]; 
        for j in(4,7): q=P[j]; a.append(tube([q,q+V((.7,0,-.7)),q+V((1.0,0,-1.5)),q+V((1.7,0,-2.1))],.022,MO,n=5))
        ml.append(a)
    ra=[(box((.004,.004,r.uniform(.16,.3)),mat('9fb4d0',.5,.55)),V((r.uniform(-4,4),r.uniform(-4.2,1.5),r.uniform(0,4)))) for _ in range(190)]
    s1=light('AREA',(-6,9,9),(0,0,1),500,4,(.55,.7,1)); s2=light('AREA',(-3,-7,6),(0,0,1),60,3,(.5,.62,1)); fs=[fog((0,3.5,.7),26,3,(.25,.32,.45),.5,.8),fog((0,-1.7,.25),16,1.6,(.3,.36,.48),.4,.6)]
    # 4. ящик открывается, фары режут туман
    K=coll('kryshka'); box((30,30,.1),mat('14161c',.95),(0,0,-.05)); ye,kr,kg=yashik((0,0,0),2); GG=Guitar(); kl=light('POINT',(0,.12,.6),(0,0,0),0,3,(1,.66,.3)); ky=light('AREA',(-2.0,-3.0,2.6),(0,0,.9),0,1.2,(1,.9,.78)); kb=light('AREA',(1.8,1.6,2.8),(0,0,1.),60,1.2,(.4,.6,1)); kb2=light('AREA',(-2,1.8,2.2),(0,0,1.),60,1.2,(1,.5,.25))
    BM=[beam(.62,5.5,(.72,.86,1),1.5,.55) for _ in(0,1)]; SPT=[light('SPOT',(0,0,1),(0,-1,1),0,.6,(.75,.88,1),.5,.6) for _ in(0,1)]; up,upk=beam(1.1,4,(1,.62,.25),1.2,.35); fk=[fog((-1.6,-.9,.25),3.6,1.1,(.42,.5,.65),.3,.6),fog((1.7,-1.1,.2),3.6,1.1,(.4,.46,.6),.3,.6),fog((0,1.9,1.2),9,4,(.2,.28,.45),.3,.8)]
    # 5. один палец
    Q=coll('palec1'); GP=Guitar(); GM=HOLD.to_4x4()@Matrix.Translation((0,-.66,0)); hk=bpy.data.objects.new('hk',None); Q.objects.link(hk); hk.rotation_mode='QUATERNION'; sn=mat('dba482',.5)
    tube([(0,0,0),(0,.012,.035),(0,.014,.07),(0,.004,.105)],[.0085,.0098,.0108,.0125],sn,n=14,parent=hk); ball(.0088,sn,(0,0,0),n=14,parent=hk); ball(.036,sn,(.024,.0,.135),(1.15,.8,1),parent=hk); ng=ball(.0062,mat('f0c8b0',.3),(0,-.0065,.006),(.95,.4,1.35),n=12,parent=hk)
    for i in range(3): tube([(.02+.019*i,-.005,.108),(.02+.019*i,.018,.082),(.02+.019*i,.034,.1),(.021+.018*i,.026,.12)],.0105,sn,n=12,parent=hk)
    tube([(-.006,.01,.13),(-.012,.03,.105),(.004,.038,.09)],.011,sn,n=12,parent=hk); tube([(.024,0,.15),(.03,-.005,.24),(.04,-.01,.42)],[.028,.031,.036],sn,n=16,parent=hk); tube([(.031,-.006,.22),(.04,-.01,.5)],[.041,.05],mat('1c1e26',.9),n=18,parent=hk)
    light('AREA',(-.7,-1.0,.75),(0,0,0),7,.4,(1,.82,.62)); light('AREA',(.8,-.3,.6),(0,0,0),7,.35,(.45,.65,1)); vol=ball(.05,mat('ffb35a',.5,0),(9,9,9)); pw=light('POINT',(0,-.12,0),(0,0,0),0,.4,(1,.7,.35)); box((6,.1,4),mat('07080c',1),(0,.8,0))
    def drift(L,T,v=.12):
        for i,(o,mp,_) in enumerate(L): mp.inputs['Location'].default_value=(T*v*(1 if i%2 else -1),T*.05,T*.08)
    def shest(t,T):
        world((.10,.12,.17),.5); drift(fa,T)
        for g,s,p in GR: g.rotation_quaternion=Quaternion((0,1,0),p+s*(T*.55+.02*math.sin(T*9)))
        u=t/5; k1.data.energy=260*ramp(t,.2,1.8); cam(c,(.55-1.0*u,-3.1+.95*u,1.0+.3*u),(-.05,0,1.25),32+3*u,roll=.06-.09*u,fstop=1.6,focus=3.0-.95*u)
    def zal(t,T):
        world((.09,.11,.17),.5)
        for i,(o,p) in enumerate(du): o.location=p+V((.12*math.sin(T*.5+i),.08*math.cos(T*.4+i*2),-.05*t+.05*math.sin(T*.6+i*3)))
        u=sm(t/4.4); d=ramp(t,3.75,3.88); sk.rotation_quaternion=Quaternion((1,0,0),.22+.1*d)@Quaternion((0,1,0),.12+.05*d); jaw.location=(0,-.05,-.02-.035*d); cam(c,(1.9-1.75*u,-5.4+3.35*u,3.3-2.05*u),(-.2+.23*u,.3-.3*u,1.75-.78*u),29+9*u)
    FL=[(.35,0),(.5,0),(2.35,1),(2.5,1),(3.85,0)]
    def groza(t,T):
        f=0; k_=None
        for a,i in FL:
            if t>=a: z=math.exp(-(t-a)*9); f=max(f,z); k_=i if z>.3 else k_
        for i,a in enumerate(ml):
            for o in a: o.hide_render=not(k_==i)
        world((.05,.075,.13),.55+3.0*f); s1.data.energy=700+7000*f; s2.data.energy=170+900*f; drift(fs,T,.3); x=-2.9+.62*t; T_.location=(x,0,.015*abs(math.sin(t*9))); T_.rotation_euler=(0,.012*math.sin(t*7.3),0)
        for w in WH: w.rotation_quaternion=Quaternion((0,1,0),x/.45)
        puls=.8+.2*math.sin(t*5); emis(yg,16*puls); yl.data.energy=95*puls; yk.inputs[1].default_value=.55*puls; b=t*1.15*2*math.pi; hd.rotation_quaternion=Quaternion((0,1,0),.07*math.sin(b*2))
        for i,(lx,ly,a,q,h) in enumerate(LG):
            p=b+(0,math.pi,math.pi*1.5,math.pi/2)[i]; o=T_.matrix_basis; s=math.sin(p); top=V((lx+x,ly,.98)); ft=V((lx+x-.27*s,ly,.07+.16*max(0,math.cos(p)))); m_,ft=ik(top,ft,.5,.46,V((1 if i>1 else -1,0,0))); a.matrix_world=frame(m_-top,V((0,1,0)),top); q.matrix_world=frame(ft-m_,V((0,1,0)),m_); h.location=ft
        for o,p in ra: o.location=(p.x+x*.0,p.y,(p.z-T*8.5)%4); o.rotation_quaternion=Quaternion((0,1,0),.08)
        cam(c,(-1.6+.5*t,-7.0+.3*t,1.1+.05*t),(-1.5+.5*t,0,1.4),33)
    def kryshka(t,T):
        world((.05,.07,.12),.5); drift(fk,T,.2); o_=ramp(t,.35,1.05); g=ramp(t,.75,2.1); z=1 if t>1.95 else 0; f=math.exp(-(t-1.95)*4)*z
        kr.rotation_quaternion=Quaternion((1,0,0),.02*math.sin(t*50)*(t<.35)-1.95*o_); emis(kg,3+7*o_-5*z); kl.data.energy=3+30*o_-22*z; upk.inputs[1].default_value=.3*o_*(1-.8*z); up.matrix_world=Matrix.Translation((0,.22,.3)); ky.data.energy=22+110*g+60*f
        a=mix(-2.4,0,sm(g))+.25*ramp(t,1.95,3.4); GG.at(Matrix.Translation((0,.02,mix(-1.05,.62,g)))@Matrix.Rotation(a,4,'Z')@FACE); GG.set(plat=.06,head=(.5 if not z else 26+30*f),red=2+14*z,strg=[1.0*z*max(.3,f)]*6,lit=[z]*4)
        for i,x in enumerate((-1,1)):
            p=GG.root.matrix_world@V((-x*.1,.5,.045)); p=V((p.x,p.y,p.z)); d=V((x*(1.15-.35*ramp(t,1.95,3.3)),-1,.10+.05*math.sin(t*2))); BM[i][0].matrix_world=frame(d,V((1,0,0)),p); BM[i][0].hide_render=not z; BM[i][1].inputs[1].default_value=.2+.4*f; SPT[i].location=p; SPT[i].rotation_euler=d.to_track_quat('-Z','Y').to_euler(); SPT[i].data.energy=500*z
        k=.012*f*math.sin(t*70); cam(c,(.35-.12*t+k,-3.5+.35*t+.35*ramp(t,1.8,3.2),.95+k),(0,0,.5+.52*g),36)
    TCH=1.45
    def palec(t,T):
        world((.05,.06,.1),.35); GP.at(GM); z=t-TCH; on=z>=0; e=math.exp(-z*.9) if on else 0; GP.set(plat=.04,head=.15+1.2*e,red=.1+.8*e,strg=[0,0,0,2.2*e,0,0]); q=GP.p(0,.69,.0); s=GP.p(.0045,.69,.058)
        u=ramp(t,.15,TCH); w=ramp(t,TCH,TCH+.18); p=s+V((0,-.012,.012))+V((.09*(1-u),-.10*(1-u),.13*(1-u)))+V((0,-.012*w,-.02*w)); hk.matrix_world=Matrix.Translation(p)@Matrix.Rotation(-.42,4,'X')@Matrix.Rotation(-.3,4,'Y')@Matrix.Rotation(math.pi+.35,4,'Z')@Matrix.Scale(1,4)
        pw.location=s+V((0,-.06,0)); pw.data.energy=1.6*e; cam(c,s+V((-.17+.02*t,-.52+.015*t,.13)),s+V((.01,0,.04)),42)
    return [(0,5,(A,),shest),(5,9.6,(Z,),zal),(9.6,14.2,(S,),groza),(14.2,17.6,(K,),kryshka),(17.6,24.6,'kadry',()),(24.6,27.6,(Q,),palec),(27.6,34.2,'kadry',())]
SUB=[]
SLOGAN='Гитара, |которая понятна сразу.'
