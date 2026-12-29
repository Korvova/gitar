from lib import *
def acoustic(body,dark,k=1.,broken=0):
    """обычная гитара с глазами: корпус стоит на стуле, гриф вверх"""
    e=bpy.data.objects.new('ac',None); CUR[0].objects.link(e); w=mat(body,.35); d=mat(dark,.5)
    n=48; pr=[]
    for i in range(n):
        a=2*math.pi*i/n; y=-math.cos(a); r=.19-.03*y+.0-.055*math.exp(-((y-.25)/.22)**2); x=math.sin(a); pr.append((x*r*1.02 if abs(x)>0 else 0,.24+.24*y))
    v=[(x*k,yy*k,z*k) for yy in(-.05,.05) for x,z in pr]; f=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    o=obj(mesh([(a,-b,c) for a,b,c in v],[q[::-1] for q in f]),w,parent=e,smooth=False); b=o.modifiers.new('b','BEVEL'); b.width=.006; b.segments=2; b.limit_method='ANGLE'
    for y in(-.052,): 
        q=cyl(.052*k,.003*k,mat('15100c',.9),(0,y*k,.27*k),parent=e); q.rotation_quaternion=Quaternion((1,0,0),math.pi/2)
    box((.05*k,.03*k,.42*k),d,(0,-.045*k,.64*k),parent=e); hd=box((.075*k,.02*k,.15*k),d,(0,-.035*k,.92*k),parent=e); hd.rotation_quaternion=Quaternion((1,0,0),-.15)
    box((.13*k,.012*k,.02*k),d,(0,-.055*k,.12*k),parent=e)
    for i in range(6):
        x=(-.0175+.007*i)*k
        if not(broken and i in(1,4)): tube([(x,-.064*k,.12*k),(x,-.064*k,.86*k)],.0011*k,mat('cfcab8',.3,metal=1),n=5,parent=e)
        else: tube([(x,-.064*k,.86*k),(x+.04*k,-.1*k,.8*k),(x+.09*k,-.09*k,.72*k),(x+.07*k,-.1*k,.66*k)],.0011*k,mat('cfcab8',.3,metal=1),n=5,parent=e)
    for i in range(3):
        for sd in(-1,1): ball(.012*k,mat('d8cfae',.3),(sd*.05*k,-.035*k,(.88+.04*i)*k),parent=e)
    E=[];P=[];B=[]
    for sd in(-1,1):
        E.append(ball(.036*k,mat('f5f3ee',.25),(sd*.055*k,-.058*k,.385*k),(1,.5,1.15),parent=e)); P.append(ball(.016*k,mat('16120f',.2),(sd*.055*k,-.077*k,.385*k),(1,.4,1.1),parent=e))
        B.append(tube([(-.035*k,0,0),(0,0,.008*k),(.035*k,0,0)],.006*k,d,loc=(sd*.055*k,-.062*k,.44*k),parent=e))
    M=ball(.045*k,mat('4a1a18',.6),(0,-.053*k,.19*k),(1,.3,.5),parent=e)
    arm=[tube([(sd*.17*k,0,.3*k),(sd*.25*k,-.06*k,.2*k),(sd*.2*k,-.14*k,.1*k)],.012*k,d,parent=e) for sd in(-1,1)]
    def face(eye=1,look=(0,0),brow=0,mouth=.3,tilt=0):
        for i,sd in enumerate((-1,1)):
            E[i].scale=(1,1,max(.07,eye)); P[i].scale=(1,1,min(1,max(.07,eye))); P[i].location=((sd*.055+look[0]*.014)*k,-.077*k,(.385+look[1]*.016)*k); B[i].location.z=(.44+.02*brow)*k; B[i].rotation_quaternion=Quaternion((0,1,0),sd*tilt)
        M.scale=(1-.3*(mouth>1),1,mouth)
    return e,face
def build(c):
    A=coll('podval'); room(6.4,6,2.8,mat('54463c',.95),mat('3b3029',.85))
    for i in range(14): box((.42,.02,.1),mat('5e4e43',.95),(-3+.33*i,-.01,.5+.42*(i%5)))
    box((1.5,.04,1),mat('3f5a72',.9),(-1.75,-.03,1.65)); text('КЛУБ\nЗАБЫТЫХ ГИТАР',.15,mat('f0e2b8',.6,.25),(-1.75,-.06,1.68))
    CH=[(-1.45,-1.5,.75),(-.55,-1.05,.25),(.55,-1.05,-.25),(1.45,-1.5,-.75)]
    COL=[('b5793a','4a2c1a'),('8a3a25','2c1a14'),('c9a25a','5a3a20'),('3f5b4c','22302a')]; gs=[]
    for (x,y,w),(a,b) in zip(CH,COL):
        for dx in(-.18,.18):
            for dy in(-.18,.18): o=cyl(.016,.44,mat('6a4b30',.7),(x+dx,y+dy,0),n=10)
        box((.44,.42,.035),mat('7a5737',.7),(x,y,.455),.01,w); bk=box((.42,.03,.34),mat('7a5737',.7),(x-math.sin(w)*.2*-1*-1,y+.2,.78),.01,w)
        e,f=acoustic(a,b,.86,broken=(x<-1)); e.location=(x,y,.475); e.rotation_euler=(0,0,w); gs.append((e,f))
    # пыль и паутина
    r=random.Random(7); du=[ball(.0028,mat('d9cdb4',.9,.6),(r.uniform(-2.4,2.4),r.uniform(-3.2,-.4),r.uniform(.4,2.4)),n=6) for _ in range(70)]; d0=[o.location.copy() for o in du]
    cy=light('SPOT',(0,-1.6,2.75),(0,-1.5,0),1500,1.2,(1,.82,.55),1.5,.7); light('AREA',(-1.5,-4.8,2.2),(0,-1.2,.8),190,2,(.65,.75,1)); cyl(.2,.13,mat('3a4a3c',.4),(0,-1.6,2.55),.05)
    # дверь справа и хозяин
    dr=bpy.data.objects.new('dv',None); A.objects.link(dr); dr.location=(2.75,-.06,0); box((.85,.05,2.05),mat('6b4a33',.7),(-.42,0,1.03),parent=dr); lg=light('AREA',(2.35,-.02,1.2),(1.4,-2.5,.6),0,1.1,(1,.86,.6)); glow=box((.8,.01,2.),mat('ffdca0',.5,1.0),(2.33,-.012,1.02))
    man=Man(skin='d69c78',top='3c6a7a',bottom='3a3a44',hair='4a3020',style='messy')
    gc=Guitar(); gc.at(Matrix.Translation((2.7,-1.0,.03))@Matrix.Rotation(-.55,4,'Z')@Matrix.Rotation(-.12,4,'X')@Matrix(((1,0,0),(0,0,-1),(0,1,0))).to_4x4()@Matrix.Rotation(math.pi,4,'Z')@Matrix.Translation((0,-.885,0)))
    hd=[light('SPOT',(2.62,-1.12,.42),(1.2,-3.6,.5),0,.5,(.7,.87,1),1.1,.7)]
    def base(t,sh=1):
        world((.3,.25,.22),.6)
        for o,p in zip(du,d0): o.location=p+V((.05*math.sin(t*.7+p.x*5),0,.05*math.sin(t*.5+p.y*7)))
        gc.set(head=.6,red=.6)
    def talk(who,t0,t1):
        def f(t,T):
            base(T); dr.rotation_euler.z=0; glow.hide_render=True; lg.data.energy=0; man.pose(at=(5,0,0))
            for i,(e,fc) in enumerate(gs):
                on=i==who; lk=0 if on else sat(1)*( -1 if who<i else 1)
                e.rotation_euler=(0,.05*math.sin(T*5) if on else .02*math.sin(T*1.5+i),CH[i][2]); fc(.62 if not on else .7,(lk*.8,-.3 if on else 0),-.3,.25+.6*abs(math.sin(T*11))*on,.35)
            x,y,w=CH[who]; z=V((math.sin(w),-math.cos(w),0)); cam(c,V((x,y,.98))+z*(1.35-.05*t)+V((.12,0,.12)),(x,y,.9),36)
        return f
    def wide(t,T):
        base(T); dr.rotation_euler.z=0; glow.hide_render=True; lg.data.energy=0; man.pose(at=(5,0,0))
        for i,(e,fc) in enumerate(gs): e.rotation_euler=(0,.02*math.sin(T*1.5+i),CH[i][2]); fc(.6,(0,-.5),-.4,.2,.35)
        cam(c,(.1*t,-5.1+.18*t,1.55),(0,-1,1.0),32)
    def door(t,T):
        base(T); u=ramp(t,.15,.6); dr.rotation_euler.z=1.7*u; glow.hide_render=False; lg.data.energy=110*u
        w=ramp(t,.6,2.0); p=V((2.2,-.35,0)).lerp(V((-.75,-2.35,0)),w); st=math.sin(t*11)*.17*(0<w<1); 
        g0=gs[0][0]; got=t>2.2; 
        man.pose(at=p,yaw=-1.15 if w<1 else mix(-1.15,-2.2,ramp(t,2.0,2.3)),fL=(.1,st,.075+.06*max(0,st*4*-1)),fR=(-.1,-st,.075+.06*max(0,st*4)),hR=('w',V((-1.33,-1.62,1.15))) if t>2.0 else (-.27,-.05+st,.8),hL=(.27,-.05-st,.8),lean=.1); man.face(1,(0,0),.2,smile=True)
        for i,(e,fc) in enumerate(gs): e.rotation_euler=(0,0,CH[i][2]); fc(1.35,(.9 if t<1.2 else (.9-1.8*ramp(t,1.2,2)),.2),1,.4+.9*(i==0)*(t>2.1),0)
        cam(c,(-.5,-4.9,1.6),(.45-.5*w,-1,1.05),32)
    # игра
    def solo(t,T):
        base(T); glow.hide_render=False; lg.data.energy=110; dr.rotation_euler.z=1.7; b=T*136/60; st=math.sin(b*2*math.pi)
        e,fc=gs[0]; man.pose(at=(0,-2.0,0),yaw=.0,lean=-.1+.06*abs(math.sin(math.pi*b)),side=.06*math.sin(math.pi*b),twist=.1*math.sin(math.pi*b/2),fL=(.22,-.12,.075),fR=(-.22,.1,.075),hpitch=.05+.15*abs(math.sin(math.pi*b)))
        # гитара у живота
        Tt=man.T@Matrix.Translation((-.17,-.19,.14))@Matrix.Rotation(math.pi/2-.25,4,'Y'); e.rotation_mode='QUATERNION'; e.matrix_world=Tt@Matrix.Translation((0,0,-.22))
        L=e.matrix_world@V((0,-.03,.6)); Rr=e.matrix_world@V((-.03+.04*st,-.09,.2)); W=man.T.to_3x3()
        man.pose(at=(0,-2.0,0),yaw=.0,lean=-.1+.06*abs(math.sin(math.pi*b)),side=.06*math.sin(math.pi*b),twist=.1*math.sin(math.pi*b/2),fL=(.22,-.12,.075),fR=(-.22,.1,.075),hpitch=.05+.15*abs(math.sin(math.pi*b)),hL=('w',L),hR=('w',Rr),eL=(.5,.1,-1),eR=(-1,.35,-.2),handL=frame(W@V((-.1,-.6,.8)),W@V((0,-1,-.6)),V()).to_3x3(),handR=frame(W@V((.9,-.1,-.4)),W@V((0,-1,0)),V()).to_3x3())
        man.face(.9,(.2,-.2),.3,smile=True); fc(1.3,(0,.1),1,1.5,0)
        for i,(e2,f2) in enumerate(gs[1:]): e2.rotation_euler=(0,0,CH[i+1][2]); f2(1.6,((-.9,-.5,-.9)[i] if i else .5,0),1.6,2.2,0)
        cam(c,(.35-.1*t,-4.35+.15*t,1.35),(0,-1.6,1.12),34)
    def corner(t,T):
        solo(T,T); man.pose(at=(5,0,0)); b=1 if (.55<t<.75 or .95<t<1.25 or t>1.6) else 0; gc.set(head=.4+24*b,red=.4+16*b,plat=.05+.1*ramp(t,1.6,2.0),strg=[.7*b]*6); hd[0].data.energy=70*b
        gs[3][0].location=(1.62,-1.5,.475)
        gs[3][1](1.5,(1,-.2),1.5,1.4 if t<1.3 else .5,0); gs[2][1](1.4,(1,-.2),1.3,1.,0); cam(c,(1.75-.05*t,-3.3+.12*t,.98),(2.2,-1.1,.62),34)
    return [(0,1.6,(A,),wide),(1.6,4.4,(A,),talk(0,0,0)),(4.4,6.6,(A,),talk(2,0,0)),(6.6,9.2,(A,),door),(9.2,11.9,(A,),solo),(11.9,14.6,(A,),corner)]
SUB=[(1.8,4.2,'— Меня купили в январе. А в феврале забыли.'),(4.6,6.4,'— А на мне сушили бельё.'),(9.9,11.7,'— Где он научился?!')]
SLOGAN='Вернёт отношения |с твоей гитарой!'
