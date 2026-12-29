from lib import *
def build(c):
    A=coll('vagon'); w=mat('8f979c',.6); box((9,2.6,.06),mat('4a4d50',.7),(0,-1.2,-.03)); box((9,.06,2.5),w,(0,.03,1.25)); box((9,2.6,.05),mat('c9ccce',.8),(0,-1.2,2.45))
    for i in range(-2,3): box((1.25,.03,.85),mat('0b0f1c',.12),(i*1.6,-.01,1.6),.0); box((1.33,.02,.93),mat('5a6166',.4),(i*1.6,.0,1.6))
    box((8.4,.5,.1),mat('3b6a74',.8),(0,-.3,.43),.04); box((8.4,.1,.5),mat('3b6a74',.8),(0,-.07,.75),.04); box((8.4,.4,.36),mat('55595d',.7),(0,-.28,.2))
    for x in(-1.5,1.5): cyl(.018,2.45,mat('d9b04a',.25,metal=1),(x,-.75,0),n=14)
    city=[(box((.5,.01,.03),mat('ffd890',.5,6),(0,-.028,0)),i) for i in range(9)]
    light('AREA',(0,-1.2,2.38),(0,-1.2,0),70,2.2,(1,.95,.85)); light('AREA',(-1.2,-3.4,1.8),(0,-.4,1),38,1.4,(.75,.85,1))
    kw=dict(skin='d9a07c',top='3f4a3a',bottom='28303f',hair='2a2019',style='messy',shoes='d8d8d4'); YY=[Man(**dict(kw,h=.9+.02*0,top=t)) for t in('b5523c','3a6a8a','3f4a3a')]
    pads=[]
    for m in YY:
        K=m.k; g=[tube([(.13*K*math.cos(a*.262),.01*K,(.135+.175*math.sin(a*.262))*K) for a in range(13)],.01*K,mat('1a1b1f',.4),parent=m.head)]+[ball(.045*K,mat('e8552e',.5),(x*.135*K,.01*K,.115*K),(.5,1,1.15),parent=m.head) for x in(-1,1)]; pads.append(g)
    PH=[box((.08,.014,.155),mat('111318',.2),bev=.006),box((.07,.016,.14),mat('ff8a5a',.4,1.6))]
    C1=coll('m0');C2=coll('m1');C3=coll('m2')
    for m,k,g in zip(YY,(C1,C2,C3),pads):
        for o in [*m.P.values(),m.head,*m.head.children_recursive,*[y for x in m.P.values() for y in x.children_recursive]]:
            for q in list(o.users_collection): q.objects.unlink(o)
            k.objects.link(o)
    # три места: вагон утром, улица, комната
    U=coll('ulica'); box((14,8,.05),mat('55585c',.8),(0,-2,-.025)); box((14,.1,5),mat('8a5a45',.9),(0,.6,2.5))
    for i in range(-3,4): box((.9,.04,1.3),mat('ffd9a0' if i%2 else '27303c',.4,1.2 if i%2 else 0),(i*1.7,.54,1.9)); box((1.0,.06,.08),mat('d8cdb8',.7),(i*1.7,.53,1.2))
    r=random.Random(3); dr=[(tube([(0,0,0),(.01,0,-.2)],.0025,mat('cfe4ff',.2,.8),n=4),r.uniform(-3,3),r.uniform(-3.5,.3),r.random()) for _ in range(130)]
    umb=[obj(rev([(.75,0),(.68,.12),(.45,.25),(.15,.33),(.005,.35)],10,cap=False),mat('e8b23a',.6),smooth=False),cyl(.01,.95,mat('222428',.4),n=10)]; light('AREA',(-2,-4,3.2),(0,-1,1),150,1.5,(.75,.85,1)); light('AREA',(2.4,-.5,2.6),(0,-1,1),60,1,(1,.75,.45))
    R_=coll('komnata'); room(4.6,4.6,2.6,mat('3e5866',.9),mat('7a573b',.6)); box((2.0,.95,.4),mat('d8d2c2',.9),(-.75,-.55,.22),.08); box((2.0,.12,.9),mat('6a4a34',.6),(-.75,-.05,.5),.03); box((.6,.4,.16),mat('f1ede2',.9),(-1.45,-.5,.5),.07)
    for x,z,cc in((.75,1.7,'e8552e'),(1.35,1.6,'e8b23a')): box((.46,.02,.62),mat(cc,.8),(x,-.01,z)); cyl(.13,.02,mat('1a1b1f',.6),(x,-.02,z)).rotation_quaternion=Quaternion((1,0,0),math.pi/2)
    box((.9,.35,.5),mat('8a6a4a',.6),(1.35,-.22,.25),.02); cyl(.13,.02,mat('2a2c30',.4),(1.2,-.22,.5)); cyl(.012,.35,mat('c9a24a',.3,metal=1),(1.2,-.22,.5)); cyl(.17,.2,mat('ffd9a0',.6,4),(1.2,-.22,.82),.1); kl=light('POINT',(1.2,-.45,.95),(0,0,0),38,2,(1,.75,.45)); light('AREA',(-1.8,-3.6,2.3),(0,-1,1),70,1.5,(.8,.88,1)); key=light('AREA',(.8,-3.4,1.9),(0,-1,1.2),0,1.2,(1,.8,.6))
    G=Guitar(); 
    def nodk(T): return abs(math.sin(math.pi*T*136/60))
    def v1(t,T):
        world((.35,.4,.45),.4); m=YY[0]; b=nodk(T); m.pose(at=(.1,-.33,0),pelvis=(0,0,.6),hR=(-.05,-.36,.98),hL=(.17,-.38,.68),fL=(.12,-.5,.075),fR=(-.12,-.5,.075),hpitch=.12+.12*b,hroll=.05*math.sin(T*3)); m.face(.55,(0,-.4),.1,smile=True)
        q=m.P['haR'].matrix_world.translation+V((.03,-.03,.05)); 
        for o in PH: o.matrix_world=Matrix.Translation(q)@Matrix.Rotation(-.5,4,'X')
        for o,i in city: o.location.x=((i*1.07-T*7)%9.6)-4.8; o.location.z=1.35+.13*(i%4)
        cam(c,(.35-.05*t,-2.9+.1*t+.004*math.sin(T*22),1.25),(.12,-.3,1.02),38)
    def v2(t,T):
        world((.25,.3,.4),.6); m=YY[1]; p=V((-.7+.62*t,-1.2,0)); s=math.sin(T*7.1); st=.16*s; m.pose(at=p,yaw=.9,fL=(.1,st,.075+.05*max(0,-s)),fR=(-.1,-st,.075+.05*max(0,s)),hR=(-.17,-.27,1.18),hL=(.27,-.05-st,.8),hpitch=.05+.13*nodk(T)); m.face(.12,(0,0),.5,smile=True); h=m.P['haR'].matrix_world.translation; umb[1].matrix_world=Matrix.Translation(h-V((0,0,.12))); umb[0].matrix_world=Matrix.Translation(h+V((0,0,.6)))
        for o,x,y,f in dr: o.location=(x,y,3.0-((f+T*2.1)%1)*3.0)
        cam(c,(-.1+.5*t,-4.1,1.35),(-.35+.5*t,-1.1,1.25),38)
    def v3(t,T):
        """снимает наушники, а музыка не стихает"""
        world((.25,.3,.38),.45); m=YY[2]; u=ramp(t,.9,1.6); pose=dict(at=(0,-1.2,0),pelvis=(0,.25,.58),fL=(.13,-.5,.075),fR=(-.13,-.5,.075)); G.at(Matrix.Translation((0,0,-9)))
        play(m,G,T,at=(0,-1.2,0),pelvis=(0,.25,.6),off=(-.1,-.24,.24),tilt=.36,strum=math.sin(T*136/30*math.pi),plat=.1+.05*math.sin(T*2.2),nod=nodk(T),fL=(.13,-.45,.075),fR=(-.13,-.45,.075)); G.set(plat=G.plat,head=14,red=12,strg=[.4+.6*max(0,math.sin(T*15+k)) for k in range(6)],lit=[max(0,math.sin(T*14+k)) for k in range(4)])
    def lico(t,T):
        world((.25,.3,.38),.45); m=YY[2]; G.at(Matrix.Translation((0,0,-9))); u=ramp(t,.9,1.35); d=ramp(t,1.35,1.9); K=m.k
        T0=dict(at=(0,-1.0,0),hpitch=.05+.1*nodk(T)*(t<.8),hyaw=.1*u); m.pose(**T0); a=m.head.matrix_world
        for x,s in((1,'L'),(-1,'R')): pass
        off=V((0,-.02,.0+.22*u)) if t<1.35 else V((0,-.02-.25*d,.22-.75*d)); hL=a@(V((.17*K,-.02,.1*K))+off); hR=a@(V((-.17*K,-.02,.1*K))+off); up=t>.55; e=ramp(t,.35,.85)
        rl=m.W3((.22,-.12,.85)); rr=m.W3((-.22,-.12,.85)); m.pose(hL=('w',rl.lerp(hL,e)),hR=('w',rr.lerp(hR,e)),eL=(1,.1,-.5),eR=(-1,.1,-.5),**T0)
        for o in pads[2]: o.location=o['b'] if 'b' in o else o.location
        for o,b0 in pd0: o.location=b0+off*(1 if up else 0)*(1 if t>=.85 else 0)
        m.face(.12 if t<1.3 else 1.3,(0,-.3 if t>1.9 else 0),.4+1.0*(t>1.4),(.7,.5) if t>1.4 else (1,.3),smile=t<1.4); cam(c,(.1,-2.75+.06*t,1.62),(0,-1.0,1.5),42)
    pd0=[(o,o.location.copy()) for o in pads[2]]
    def igraet(t,T):
        for o,b0 in pd0: o.location=(0,0,-9)
        v3(t,T); m=YY[2]; m.face(1.1 if t<1.4 else .1,(.2,-.4),.9,smile=True); key.data.energy=60; z=t; cam(c,(.55-.12*z,-3.4-.1*z,1.35),(.08,-1.05,1.0),36)
    def ryadom(t,T):
        igraet(t+2,T)
    return [(0,2.206,(A,C1),v1),(2.206,4.41,(U,C2),v2),(4.41,7.06,(R_,C3),lico),(7.06,8.825,'ins',('d9a07c','3f4a3a','left',42.437)),(8.825,12.8,(R_,C3),igraet)]
SUB=[(.5,2.6,'Он слушал её тысячу раз.')]
SLOGAN='Сыграй то, что |так любишь слушать!'
