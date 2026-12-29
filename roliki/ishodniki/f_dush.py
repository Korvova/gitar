from lib import *
def build(c):
    A=coll('vannaya'); tile=mat('a9d3d6',.25); W=[]
    wall=bpy.data.objects.new('wall',None); A.objects.link(wall); wall.location=(0,0,0)
    v=[];f=[]
    for i in range(16):
        for j in range(11):
            x=-2+.25*i;z=.25*j;g=.006;b=len(v); v+=[(x+g,0,z+g),(x+.25-g,0,z+g),(x+.25-g,0,z+.25-g),(x+g,0,z+.25-g)]; f.append((b,b+1,b+2,b+3))
    obj(mesh(v,f),tile,(0,-.012,0),False,parent=wall); box((4,.08,2.75),mat('e8eeee',.8),(0,.035,1.375),parent=wall)
    box((4,3.4,.06),mat('d9d2c2',.4),(0,-1.7,-.03))
    # ванна
    ow=[(.1,.05),(.36,.06),(.4,.3),(.44,.56),(.41,.56),(.36,.3),(.3,.12),(.01,.1)]; tb=obj(rev(ow,40,1.9,.9,cap=False),mat('f4f4f1',.15),(0,-.72,0))
    pipe=tube([(-.62,-.06,.6),(-.62,-.06,2.15),(-.6,-.12,2.24),(-.45,-.4,2.26),(-.4,-.45,2.2)],.014,mat('c8ccd0',.15,metal=1)); hd=cyl(.09,.03,mat('c8ccd0',.15,metal=1),(-.4,-.45,2.16)); 
    cr=tube([(-1.1,-1.25,2.2),(1.3,-1.25,2.2)],.012,mat('c8ccd0',.2,metal=1)); 
    cu=[(x/30*.62+.72,-1.25+.035*math.sin(x*1.35),0) for x in range(31)]; cv=[(x,y,z) for z in(.35,2.18) for x,y,_ in cu]; curt=obj(mesh(cv,[(i,i+1,31+i+1,31+i) for i in range(30)]),mat('f0b44a',.7)); curt.modifiers.new('s','SOLIDIFY').thickness=.006
    r=random.Random(6)
    for x,y in((-.75,-.7),(.75,-.72),(.5,-.95),(-.45,-1.0),(.2,-1.05),(-.1,-1.02),(-.6,-.45),(.55,-.45)):
        for k in range(9): ball(r.uniform(.05,.1),mat('fbfdff',.35),(x*.92+r.uniform(-.13,.13),y+r.uniform(-.06,.06),.56+r.uniform(-.02,.1)),n=12)
    dr=[tube([(0,0,0),(0,0,-.09)],.0022,mat('cfeaff',.1,.3),n=5) for _ in range(60)]; dp=[(r.uniform(-.13,.13),r.uniform(-.13,.13),r.random()) for _ in dr]
    L1=light('AREA',(-.9,-3.2,2.5),(0,-.7,1.1),95,1.5,(1,.95,.88)); L2=light('AREA',(1.6,-2.2,2.4),(0,-.6,1),45,1.2,(.8,.92,1))
    duck=[ball(.055,mat('f7c92c',.3),(.6,-1.03,.7),(1.25,1,.9)),ball(.035,mat('f7c92c',.3),(.55,-1.05,.765)),ball(.014,mat('e8702a',.3),(.51,-1.07,.76),(1.4,1,.5))]
    S=coll('stadion'); ST=Stage(n=300); S.objects.link(ST.key) if ST.key.name not in S.objects else 0
    for o in S.objects:
        if o is not ST.key: o.location.z-=1.02
    M=coll('geroj'); man=Man(skin='dea47e',top='f2efe6',bottom='f2efe6',shoes='dea47e',hair='3b2718',style=None,sleeve=1)
    cap=ball(.158,mat('ef7fa0',.35),(0,.02,.165),(.95,.97,.85),n=26,parent=man.head); tube([(.143*math.cos(a*.3142),.02-.138*math.sin(a*.3142),.155+.004*(a%2)) for a in range(20)],.013,mat('ef7fa0',.4),closed=True,parent=man.head)
    belt=tube([(.152*math.cos(a*.3142),.104*math.sin(a*.3142),.06) for a in range(20)],.017,mat('e2dccb',.9),closed=True,parent=man.P['torso']); sk=man.sk=obj(rev([(.13,.08),(.165,-.05),(.2,-.35),(.215,-.48)],28,1,.8),mat('f2efe6',.9))
    lap=[tube([(x*.09,-.055,.5),(x*.05,-.11,.38),(-x*.015,-.115,.2),(-x*.03,-.1,.08)],.018,mat('e2dccb',.9),parent=man.P['torso']) for x in(-1,1)]
    br=[cyl(.013,.44,mat('c78f52',.6),n=12),ball(.075,mat('8ecf6a',.95),s=(1,1,1.1),n=14)]
    G=Guitar(); fl=light('AREA',(0,-3,3),(0,-.7,1.4),0,2)
    def sing(t,T):
        world((.6,.7,.75),.45); b=T*136/60; wall.rotation_euler=(0,0,0); G.at(Matrix.Translation((0,0,-9))); e=math.sin(b*math.pi)
        for o,(x,y,p) in zip(dr,dp): o.location=(-.4+x,-.5+y,2.15-((p+T*1.9)%1)*1.55)
        T0=dict(at=(.05,-.72,.12),side=.09*e,lean=-.08,hroll=.1*e,hpitch=-.22+.12*abs(e),hyaw=.1)
        man.pose(**T0); X=man.T; a=X@V((-.17,-.21,.12)); d=(X.to_3x3()@V((.93,-.08,.36))).normalized(); br[0].matrix_world=frame(d,V((0,0,1)),a); br[1].matrix_world=Matrix.Translation(a-d*.03); br[1].hide_render=br[0].hide_render=False
        man.pose(hL=('w',a+d*.42),hR=('w',a+d*.03+V((0,-.06,.06*math.sin(b*2*math.pi)))),eL=(.5,.1,-1),eR=(-1,.35,-.2),**T0); man.face(.07 if (t%2.2)>.7 else 1,(0,0),1,(1.1,.5+1.0*abs(math.sin(b*math.pi*.5))))
        cam(c,(-.25+.08*t,-3.35+.1*t,1.55),(.02,-.6,1.28),38)
    def grab(t,T):
        world((.6,.7,.75),.45); u=ramp(t,.2,.55); wall.rotation_euler=(0,0,0)
        for o,(x,y,p) in zip(dr,dp): o.location=(-.4+x,-.5+y,2.15-((p+T*1.9)%1)*1.55)
        for o in br: o.hide_render=True
        play(man,G,t,at=(.05,-.72,.12),strum=.9 if t<.9 else .9-1.8*ramp(t,.9,1.0),plat=.08); G.set(plat=.08,head=1+20*ramp(t,.55,.65),red=12*ramp(t,.55,.65),strg=[ramp(t,.93,1.)*1.]*6); man.face(1.2,(0,-.3 if t<.8 else 0),.8,smile=True); cam(c,(-.1,-3.0,1.5),(.02,-.6,1.3),38)
    def fall(t,T):
        u=ramp(t,.05,.75)**2; wall.rotation_euler=(-u*math.pi/2*.985,0,0); world((.12,.15,.25),.4+.6*(1-u)); wall.location=(0,.0,.0); L1.data.energy=95*(1-.75*u); L2.data.energy=45*(1-.8*u); b=T*136/60; st=math.sin(b*2*math.pi)
        for o in dr: o.location.z=-5
        for o in br: o.hide_render=True
        play(man,G,t,at=(.05,-.72,.12),strum=st*ramp(t,.6,.9),plat=.08+.12*ramp(t,.9,1.2)*(.5+.5*math.sin(t*3)),nod=abs(math.sin(math.pi*b)),hyaw=.15); G.set(plat=G.plat,head=20,red=16,strg=[.4+.6*max(0,math.sin(T*15+k)) for k in range(6)],lit=[max(0,math.sin(T*14+k)) for k in range(4)]); man.face(1.1,(0,0),.8,smile=True)
        cam(c,(-.1,-3.0-1.0*ramp(t,.4,2.4),1.5+.5*ramp(t,.4,2.4)),(.02,.2,1.35),34)
    # обратный вид: герой со спины, впереди стадион
    Z=coll('obratno'); CR=Crowd(-12,12,-30,-5.5,z=-1.2,n=420,seed=9,dz=0); box((60,40,.02),mat('0c0d14',.9),(0,-22,-1.2)); r2=random.Random(1)
    tr=[box((40,.6,1.2),mat('191b2b',.9),(0,-33-1.4*k,-.4+1.3*k)) for k in range(7)]; stars=[ball(.05,mat('ffffff',.5,14),(r2.uniform(-15,15),-31-1.4*k,.9+1.3*k+r2.uniform(0,.5)),n=6) for k in range(7) for _ in range(16)]; sr=[r2.random() for _ in stars]
    fs=[]; 
    for x in(-9,-3,3,9): fs.append(light('SPOT',(x,-27,9),(x*.1,-1,1),2200,2,(.55,.75,1),.35))
    fs.append(light('AREA',(0,-4,7),(0,-9,0),2600,9,(.45,.55,1)))
    for x in(-12,-7,7,12): box((1.6,.2,.9),mat('fff6e0',.5,9),(x,-36,8.0))
    def back(t,T):
        world((.05,.07,.16),.8); b=T*136/60; st=math.sin(b*2*math.pi); CR.bob(T,a=.16)
        for o in br: o.hide_render=True
        for o in dr: o.location.z=-5
        for o,p in zip(stars,sr): o.hide_render=((p*9+T*2.3)%1)>.35
        wall.rotation_euler=(-math.pi/2,0,0); up=ramp(t,1.5,1.8)
        play(man,G,t,at=(.05,-.72,.12),strum=st,plat=.12,nod=abs(math.sin(math.pi*b)),side=.06*math.sin(math.pi*b),fL=(.22,-.1,.075),fR=(-.22,.05,.075)); G.set(plat=.12,head=26,red=20)
        cam(c,(.75-.12*t,1.75+.25*t,1.95),(0,-3.2,1.15),30)
    return [(0,4.4,(A,M),sing),(4.4,5.7,(A,M),grab),(5.7,8.4,(A,M,S),fall),(8.4,10.165,'ins',('dea47e','f2efe6','left',42.437)),(10.165,13.2,(Z,M),back)]
SUB=[(1.6,3.8,'Каждый из нас так делал.')]
SLOGAN='Научись |играть!'
