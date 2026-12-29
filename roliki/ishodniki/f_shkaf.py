from lib import *
def build(c):
    A=coll('komnata'); room(5.6,4.8,2.7,mat('c9b79a',.9),mat('8a6647',.6)); box((3.0,2.0,.02),mat('4a7a86',.95),(-.2,-1.9,.01))
    box((1.2,.05,1.1),mat('6a4a34',.5),(-1.75,-.02,1.65)); box((1.08,.06,.98),mat('9fc4dc',.5,1.0),(-1.75,-.02,1.65)); box((.04,.07,1.0),mat('6a4a34',.5),(-1.75,-.03,1.65))
    wd=mat('efe9dc',.6); w2=mat('d9c9a8',.6)
    # шкаф: корень вращения у правого нижнего угла
    S=bpy.data.objects.new('shk',None); A.objects.link(S); S.rotation_mode='QUATERNION'; W,H,Dp=1.15,2.05,.5; P0=V((.98,-.62,0)); sh=[]
    def d(s,m,p,rot=0):
        o=box(s,m,V(p)-V((W/2,-Dp/2-.03,0)),.004,parent=S); o.rotation_quaternion=Quaternion((0,1,0),rot); sh.append(o); return o
    for x in(0,W): d((.03,Dp,H),wd,(x,0,H/2))
    for z,a in((.05,0),(.75,.05),(1.35,-.07),(H,0)): d((W,Dp,.03),wd,(W/2,0,z),a)
    d((W,.01,H),w2,(W/2,.24,H/2)); dr1=d((.55,.025,1.9),mat('4a7a86',.6),(.3,-.265,1.0),.06); dr2=d((.55,.025,1.9),mat('4a7a86',.6),(.88,-.265,.93),-.09); d((.02,.04,.14),mat('c9a24a',.3,metal=1),(.52,-.29,1.05)); d((.02,.04,.14),mat('c9a24a',.3,metal=1),(.66,-.29,1.0))
    # мусор сборки
    r=random.Random(3)
    for i in range(16): cyl(.008,.05,mat('b9bec4',.3,metal=1),(r.uniform(-1.6,.9),r.uniform(-2.7,-1.0),.03),n=8).rotation_quaternion=Quaternion((r.random(),r.random(),0),1.5)
    box((.7,.45,.28),mat('b98a5a',.9),(-1.75,-1.25,.14),.01); box((.62,.42,.4),mat('c79a68',.9),(-.52,-1.5,.2),.01); box((.62,.42,.4),mat('c79a68',.9),(.25,-1.5,.2),.01)
    lish=bpy.data.objects.new('l',None); A.objects.link(lish); lish.rotation_mode='QUATERNION'; ym=mat('e8552e',.4); box((.22,.05,.06),ym,parent=lish); box((.06,.05,.2),ym,(-.08,0,.1),parent=lish); cyl(.02,.08,mat('b9bec4',.3,metal=1),(.07,0,.02),parent=lish)
    pap=box((.3,.005,.4),mat('f7f5ee',.8)); otv=[cyl(.018,.1,mat('e8b23a',.5),n=12),cyl(.005,.13,mat('b9bec4',.3,metal=1),n=8)]
    key=light('AREA',(-1.8,-4.4,2.5),(0,-1.2,1),130,1.7,(1,.93,.84)); light('AREA',(2.4,-4.0,2.1),(0,-1.2,1),60,1.5,(.8,.88,1)); light('AREA',(-1.75,-.4,1.8),(-.5,-1.6,.8),35,1,(.7,.85,1))
    he=Man(skin='dba482',top='e8b23a',bottom='3a4a66',hair='3a2418',style='messy',h=1.); she=Man(skin='e8b797',top='d9608a',bottom='2f4a5a',hair='8a3f22',style='long',fem=True,h=.95); G=Guitar()
    pu=[ball(r.uniform(.05,.12),mat('e9e2d4',1),n=10) for _ in range(44)]; pd=[(r.uniform(-1,1),r.uniform(-1,1),r.random()) for _ in pu]
    def base(t,T,tilt=0,shake=0):
        world((.5,.5,.52),.4); S.location=P0+V((W/2,0,0)); S.rotation_quaternion=Quaternion((1,0,0),tilt)@Quaternion((0,1,0),shake)
        for o in pu: o.location=(0,0,-9)
        lish.location=pap.location=(0,0,-9); G.at(Matrix.Translation((0,0,-9)))
        for o in otv: o.location=(0,0,-9)
    def otver(m):
        h=m.P['haR'].matrix_world; p=h.translation; otv[0].matrix_world=h@Matrix.Translation((0,0,.03)); otv[1].matrix_world=h@Matrix.Translation((0,0,.13))
    def ssora(t,T):
        """оба правы, шкаф кривой"""
        base(t,T,0,.012*math.sin(t*13)); a=math.sin(t*9); b=math.sin(t*8+1.5); z=1 if (t%1.6)<.8 else 0
        he.pose(at=(-.55,-1.0,0),yaw=.95,hR=(-.2,-.42,1.1+.16*a*z),hL=(.28,-.36,1.12),lean=.05+.08*z,hpitch=.05); he.face(1.1,(.2,0),-.8,(1.2,.3+1.3*abs(math.sin(t*12))*z),.35)
        pap.matrix_world=he.P['haL'].matrix_world@Matrix.Translation((0,0,.12)); otver(he)
        she.pose(at=(.42,-1.02,0),yaw=-.95,hL=(.36,-.34,1.25+.2*b*(1-z)),hR=(-.34,-.36,1.25-.16*b*(1-z)),lean=.05+.08*(1-z),hpitch=.02); she.face(1.15,(-.2,0),-.8,(1.2,.3+1.4*abs(math.sin(t*11))*(1-z)),.35)
        cam(c,(.2+.04*t,-4.9+.14*t,1.5),(.42,-.8,1.1),35)
    def detal(t,T):
        """и тут лишняя деталь"""
        base(t,T); u=ramp(t,.1,.6); v=ramp(t,1.1,1.5); p=V((-.06,-1.62,1.02+.12*u)); lish.location=p; lish.rotation_quaternion=Quaternion((0,0,1),t*.9)@Quaternion((1,0,0),.2)
        he.pose(at=(-.42,-1.12,0),yaw=.45,hL=('w',p+V((-.05,.06,-.12))),hR=(-.24,-.1,.85),hpitch=.12-.1*v,hyaw=-.1+.5*v); he.face(1.35,(.5+.3*v,-.6+.6*v),.6,(.6,.5)); she.pose(at=(.36,-1.1,0),yaw=-.45,hL=(.2,-.2,.95),hR=(-.18,-.22,.95),hpitch=.12-.1*v,hyaw=.1-.5*v); she.face(1.35,(-.5-.3*v,-.6+.6*v),.2,(.8,.25))
        cam(c,(-.05,-3.55+.1*t,1.45),(0,-1.1,1.32),42)
    def vmeste(t,T,k=0):
        """играет её любимую, она оттаивает"""
        b=T*1.35; st=math.sin(b*math.pi*2); nd=abs(math.sin(math.pi*b)); play(he,G,T,at=(-.44,-1.32,0),pelvis=(0,-.1,.52),strum=st,plat=.06+.12*(.5+.5*math.sin(t*1.8)),off=(-.1,-.24,.25),tilt=.36,nod=nd*.4,fL=(.15,-.5,.075+.03*nd),fR=(-.15,-.5,.075),hyaw=.3+.25*k,side=.05*math.sin(math.pi*b)); G.set(plat=G.plat,head=14,red=14,strg=[.4+.6*max(0,math.sin(T*13+k_)) for k_ in range(6)],lit=[max(0,math.sin(T*11+k_)) for k_ in range(4)]); he.face(1 if k<.5 else .1,(.8,.1),.7,smile=True)
    def tayet(t,T):
        base(t,T,0,.02*math.sin(t*5)*ramp(t,1.4,2.6)); u=ramp(t,.4,1.5); vmeste(t,T); she.pose(at=(.62-.27*u,-1.05-.27*u,0),yaw=-.55+.35*u,pelvis=(0,-.1*ramp(t,1.2,2.0),.93-.41*ramp(t,1.2,2.0)),fL=(.13,-.42*ramp(t,1.2,2.0)-.0,.075),fR=(-.13,-.42*ramp(t,1.2,2.0),.075),hL=(.1,-.3,1.05-.28*ramp(t,1.2,2)),hR=(-.1,-.3,1.05-.28*ramp(t,1.2,2)),hroll=.0,hpitch=.05); she.face(1.05,(-.7,-.2),.3+.6*u,(.8,.25),smile=t>.7)
        cam(c,(.1-.03*t,-4.5+.08*t,1.42),(.2,-1.0,1.05),37)
    def padaet(t,T):
        """шкаф падает, никто не замечает"""
        q=sat((t-.45)/.75); a=1.565*q*q; bo=.05*math.exp(-(t-1.2)*6)*abs(math.sin((t-1.2)*18)) if t>1.2 else 0; base(t,T,a-bo if a>0 else 0,.02*math.sin(t*22)*(t<.45)); vmeste(t,T,1)
        she.pose(at=(.24,-1.3,0),yaw=-.05,pelvis=(0,-.1,.52),side=-.17,hroll=-.32,fL=(.13,-.5,.075),fR=(-.13,-.5,.075),hL=(.06,-.36,.62),hR=(-.06,-.36,.62),hpitch=.05,hyaw=-.1); she.face(.09,(0,0),.8,smile=True)
        if t>1.2:
            z=t-1.2; g=1-math.exp(-z*3)
            for o,(x,y,f) in zip(pu,pd): o.location=P0+V((W/2+x*(.75+.55*g),-1.2+y*(1.0+.4*g),.1+f*.8*g)); s=(.5+1.3*g)*max(.01,1-ramp(z,.7,2.2)); o.scale=(s,s,s)
        k=.03*math.exp(-(t-1.2)*7)*math.sin(t*60) if t>1.2 else 0; cam(c,(.3,-5.5-.06*t,1.6+k),(.45,-.9,.95+k),36)
    return [(0,3.5,(A,),ssora),(3.5,5.5,(A,),detal),(5.5,8.25,(A,),tayet),(8.25,10.0,'ins',('dba482','e8b23a','left',42.437)),(10.0,13.75,(A,),padaet)]
SUB=[(.4,2.6,'Собрать шкаф? Да легко!')]
SLOGAN='Получается |с первого раза!'
