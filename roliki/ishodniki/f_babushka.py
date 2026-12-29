from lib import *
GR=dict(skin='e0b394',top='7d5a86',skirt='4b4f6b',bottom='6a5a4a',shoes='5a3a2a',hair='dcdcdc',style='bun',fem=True,old=True,h=.93)
def glasses(m,c='c9a24a'):
    K=m.k; g=mat(c,.3,metal=1)
    for x in(-1,1): tube([(x*.047*K+.036*K*math.cos(a*.5236),-.142*K,.15*K+.034*K*math.sin(a*.5236)) for a in range(12)],.0035*K,g,closed=True,parent=m.head)
    tube([(-.012*K,-.145*K,.155*K),(.012*K,-.145*K,.155*K)],.003*K,g,parent=m.head)
def build(c):
    # 1. гостиная
    A=coll('dom'); room(5,5,2.7,mat('b99b72',.9),mat('6b4128',.5))
    for i in range(11): box((.012,.012,2.5),mat('a88a62',.9),(-2.4+.48*i,-.005,1.35))
    box((3.4,2.6,.02),mat('7a2f2c',.95),(0,-1.9,.01)); box((2.9,2.1,.024),mat('c49a5a',.95),(0,-1.9,.01)); box((2.7,1.9,.028),mat('6b2523',.95),(0,-1.9,.01))
    box((.95,.8,.42),mat('48634f',.9),(-.75,-1.2,.25),.08); box((.95,.24,1.15),mat('48634f',.9),(-.75,-.78,.6),.1)
    for x in(-1,1): box((.2,.85,.68),mat('3f5846',.9),(-.75+x*.5,-1.2,.34),.08)
    cyl(.02,1.5,mat('8a6a3a',.4),(-1.75,-.6,0)); lamp=mat('ffd9a0',.6,3); cyl(.24,.3,lamp,(-1.75,-.6,1.45),.15); light('POINT',(-1.75,-.7,1.6),(0,0,0),70,2,(1,.78,.5))
    for x,z,s in((-.1,1.75,.5),(.75,1.7,.65)): box((s,.04,s*1.2),mat('5a3d22',.5),(x,-.03,z)); box((s*.8,.05,s*.95),mat('cbbd98',.8),(x,-.035,z)); ball(s*.16,mat('6c5a4a',.8),(x,-.06,z+.06),(1,.3,1.2))
    light('AREA',(1.5,-4.5,2.6),(-.3,-1.2,.9),130,1.8,(1,.9,.78)); light('AREA',(-2.2,-3.6,2),(-.6,-1.2,1),40,1.2,(.8,.88,1))
    g1=Man(**GR); glasses(g1); k1=Man(skin='e2ab88',top='c8553d',bottom='31405c',hair='6b3f22',style='messy',h=.72); k2=Man(skin='e2ab88',top='d9a531',bottom='5b3a6b',hair='7a4a26',style='braid',h=.66,fem=True)
    sock=[]
    bx=bpy.data.objects.new('bx',None); A.objects.link(bx); box((.3,.2,.1),mat('3b7f8f',.6),parent=bx); box((.31,.05,.104),mat('f0d060',.5),parent=bx)
    for x in(-.06,.06): tube([(x,-.02,.03),(x,-.02,.16),(x,-.05,.2),(x,-.12,.2)],[.035,.035,.036,.03],mat('b8483a',.95),parent=bx); 
    for x in(-.06,.06): tube([(x,-.02,.07),(x,-.02,.1)],.0365,mat('f2ead8',.95),parent=bx)
    def s1(t,T):
        world((.35,.3,.28),.35)
        n=ramp(t,2.6,2.9)*math.sin((t-2.6)*7)*math.exp(-max(0,t-2.6)*1.2)
        hs=k1.W3((0,0,0)) if hasattr(k1,'W') else V(); u=ramp(t,.1,.9); p=V((.12,-1.62,.93+.03*math.sin(t*3)))+V((.35,-.1,0))*(1-u); bx.location=p; bx.rotation_euler=(0,0,.3)
        k1.pose(at=(.5,-1.55,0),yaw=-1.25,hL=('w',p+V((.12,-.1,-.05))),hR=('w',p+V((.12,.12,-.05))),lean=.08,hpitch=-.05,hyaw=.1); k1.face(1.05,(0,.2),.6,(1.2,.35+.3*abs(math.sin(t*9))*(t<2)))
        k2.pose(at=(.35,-2.2,0),yaw=-2.0+.1,hL=(.1,-.25,.8),hR=(-.1,-.25,.8),pelvis=(0,0,.93+.03*abs(math.sin(t*6))),hpitch=-.1); k2.face(1.1,(0,.3),.7,(1.1,.6))
        g1.pose(at=(-.75,-1.2,0),yaw=.75,pelvis=(0,0,.53),lean=.02,hL=(.2,-.36,.62),hR=(-.2,-.36,.62),fL=(.12,-.5,.075),fR=(-.12,-.5,.075),hpitch=.1+.22*max(0,n),hyaw=.15)
        bl=.1 if 1.4<t<1.52 else 1; g1.face(bl*(.8 if t>2.4 else 1),(.5,-.25 if t<2.2 else .5*(t>3.1)),.2-.5*(t>3.1),(.8,.16 if t<2.4 else .22+.2*abs(math.sin(t*10))*(t<3.5)))
        cam(c,(.55-.05*t,-4.4+.12*t,1.42),(-.2,-1.35,.95),36)
    # 2. гараж
    B=coll('garazh'); room(5.4,6,2.9,mat('4b5259',.9),mat('3a3b3d',.6))
    for i in range(6): box((1.5,.32,.04),mat('6a4d32',.8),(1.7,-.18,.5+.42*i) if i<4 else (-1.9,-.18,.6+.5*(i-4)))
    r=random.Random(2)
    for i in range(4):
        for j in range(4): cyl(r.uniform(.05,.09),r.uniform(.12,.24),mat(r.choice(['a8452f','3d6b80','c9a23c','70757a']),.5),(1.1+.36*j,-.2,.53+.42*i),n=20)
    for z in(.13,.36,.59): o=tube([(-1.9+.3*math.cos(a*.314),-.8+.3*math.sin(a*.314),z) for a in range(20)],.105,mat('141416',.8),closed=True)
    cyl(.03,.9,mat('55595d',.4,metal=1),(0,-1.35,0)); cyl(.28,.03,mat('55595d',.4,metal=1),(0,-1.35,0))
    lb=light('SPOT',(.2,-1.2,2.8),(0,-1.4,.9),900,1,(1,.85,.62),1.5,.8); fl=light('AREA',(-2,-4.5,2.4),(0,-1.4,1),120,1.5,(.5,.65,1)); hd=[light('SPOT',(x,-1.52,1.12),(x*4,-4.8,1.0),0,.6,(.7,.87,1),.9,.6) for x in(-.09,.09)]
    G=Guitar(); g2=Man(**GR); glasses(g2)
    # чехол: сетка-складки, улетает вверх-вбок
    N=26; cv=[];cf=[]
    for i in range(N+1):
        for j in range(N+1):
            x,z=(i/N-.5)*1.5,1.62-j/N*1.62; w=min(1,.35+j/N*1.1); cv.append((x*w*.72,-1.52-.13*math.sin(math.pi*i/N)-.05*math.sin(i*1.9+j*.25)*(j/N),z))
    for i in range(N):
        for j in range(N): a=i*(N+1)+j; cf.append((a,a+N+1,a+N+2,a+1))
    cl=obj(mesh(cv,cf),mat('8f8a7c',.95)); b0=[V(v) for v in cv]; cl.modifiers.new('s','SOLIDIFY').thickness=.012
    def garage(t,T):
        world((.12,.15,.22),.35); u=ramp(t,.55,1.25)
        for v,p in zip(cl.data.vertices,b0):
            k=sat((p.x+.5)); d=sm(sat(u*1.7-(1-k)*.7)); v.co=p+V((1.9*d+.15*math.sin(p.z*9+t*14)*d*(1-d)*4,-.55*d*(1-d)*3,1.1*math.sin(math.pi*d*.75)*d-1.0*d*d+.12*math.sin(p.x*12+t*18)*d*(1-d)*4))
        cl.data.update(); cl.hide_render=u>=1
        G.at(Matrix.Translation((0,-1.45,1.28))@Matrix(((1,0,0),(0,0,-1),(0,1,0))).to_4x4()@Matrix.Rotation(math.pi,4,'Z')@Matrix.Translation((0,-.45,0)))
        e=ramp(t,1.4,1.5)*(1 if t>1.72 else (t<1.58)); G.set(head=22*e+.05,red=14*e+.1,plat=.05+.12*ramp(t,1.9,2.4),strg=[ramp(t,1.75+.06*i,1.8+.06*i)*.6 for i in range(6)])
        for h in hd: h.data.energy=130*e
        hh=V((.5+1.0*u,-1.85-.25*u,1.1+.55*math.sin(math.pi*u*.8)))
        g2.pose(at=(.72,-2.05,0),yaw=2.15,hR=('w',hh+V((.05,-.02,0))) ,hL=(.27,-.1,.75),lean=.05-.15*u,twist=-.3*u,hyaw=.1); g2.face(1,(0,.2),.3,(1,.3))
        cam(c,(-.55+.05*t,-4.7+.22*t,1.3),(.12,-1.5,1.0),38)
    # 4. сцена: молодеет
    C=coll('scena'); ST=Stage(); G2=Guitar(); vs=[]
    for d,gl in((GR,1),(dict(GR,top='23232a',skirt=None,bottom='2c3040',shoes='141416',h=.95),1),(dict(GR,top='1d1d22',skirt=None,bottom='2a2f42',shoes='141416',hair='8a5a34',style='curls',old=False,h=.98),0),(dict(skin='e8b797',top='17171b',bottom='28324d',shoes='101012',hair='b5532a',style='braid',fem=True,h=1.),0)):
        k=coll('v%d'%len(vs)); m=Man(**d); vs.append((k,m))
        if gl: glasses(m)
        if len(vs)>1:
            for i in range(7): ball(.009,mat('d0d4da',.2,metal=1),(0,0,0),parent=m.P['torso']).location=(-.1+.033*i,-.118,.36+.02*abs(i-3))
    ft=light('AREA',(0,-2.6,2.6),(0,0,2),0,1.5)
    CH=[0,1.765,2.647,3.53]
    def rock(t,T):
        i=max(k for k in range(4) if t>=CH[k]); k,m=vs[i]; show(C,k); hit=math.exp(-(t-CH[i])*7); world((.03,.04,.09),.5)
        b=t*136/60; st=math.sin(b*2*math.pi); s=[max(0,1-abs(((b*2)%1)*6-j)) for j in range(6)]
        play(m,G2,t,at=(0,0,1),strum=st,plat=.05+.16*(.5+.5*math.sin(t*2.2)),nod=abs(math.sin(math.pi*b)),side=.05*math.sin(math.pi*b),fL=(.2,-.12,.075),fR=(-.2,.08,.075),hyaw=.15+.1*math.sin(t*2),twist=.12*math.sin(math.pi*b/2))
        G2.set(plat=G2.plat,strg=[.35+x for x in s],lit=[.4+.6*(int(b*2)%4==j) for j in range(4)],head=16+30*hit,red=20)
        m.face(1.15 if i<3 else .9,(.3,0),.8*(i<2),(1.25,.8),-.15*(i>1),smile=i!=1); ST.go(t,hit); ft.data.energy=0
        if i<3: z=.14*(t-CH[i]); cam(c,(.5-.35*i,-2.75+z,2.25),(.1,0,2.2),34,.03*math.sin(t*3))
        else: z=t-CH[3]; cam(c,(-1.0+.5*z,-3.4-1.9*z,2.0+.35*z),(.1,0,2.05+.12*z),30)
    # 5. внуки в дверях
    D=coll('vnuki'); box((5,.1,3),mat('4b5259',.9),(0,.05,1.5)); box((5,4,.1),mat('3a3b3d',.6),(0,-1.9,-.05)); box((1.25,.06,2.1),mat('ffd9a0',.6,1.2),(0,.0,1.05)); 
    for x in(-1,1): box((.1,.14,2.2),mat('6a4d32',.7),(x*.67,-.02,1.1))
    box((1.44,.14,.1),mat('6a4d32',.7),(0,-.02,2.2)); light('AREA',(.8,-3,2),(0,-.3,1),45,1,(.6,.8,1)); light('AREA',(0,-.05,1.9),(0,-2,0),30,1,(1,.8,.5))
    kk1=Man(skin='e2ab88',top='c8553d',bottom='31405c',hair='6b3f22',style='messy',h=.72); kk2=Man(skin='e2ab88',top='d9a531',bottom='5b3a6b',hair='7a4a26',style='braid',h=.66,fem=True)
    fs=tube([(0,0,0),(0,0,-.12),(0,-.02,-.17),(0,-.09,-.18)],[.035,.035,.036,.03],mat('b8483a',.95))
    def kids(t,T):
        world((.2,.2,.3),.35); fl=math.exp(-((t*2.27)%1)*3)
        kk1.pose(at=(-.25,-.4,0),yaw=.1,hL=(.2,-.2,.72),hR=(-.24,-.12,.75),hpitch=-.05); kk1.face(1.55,(0,.15),1.6,(.95,1.6))
        kk2.pose(at=(.27,-.42,0),yaw=-.1,hL=(.12,-.17,1.18),hR=(-.12,-.17,1.18),eL=(1,.2,-.6),eR=(-1,.2,-.6),hpitch=-.05); kk2.face(1.55,(0,.15),1.6,(.8,1.7))
        q=ramp(t,.45,.95)**2; fs.location=(-.25-.24*.72,-.55,.55*(1-q)+.2*q-.02); fs.rotation_quaternion=Quaternion((0,1,0),q*1.3)
        cam(c,(0,-2.35-.1*t,1.12),(0,0,.95),36)
    return [(0,4.2,(A,),s1),(4.2,7.0,(B,),garage),(7.0,8.75,'ins',('e0b394','7d5a86','left',42.437)),(8.75,14.4,(C,),rock),(14.4,16.0,(D,),kids)]
SUB=[(.3,2.3,'Внуки подарили бабушке носочки.'),(2.7,5.4,'Она сказала: спасибо. И ушла в гараж.')]
SLOGAN='Никогда не |поздно.'
