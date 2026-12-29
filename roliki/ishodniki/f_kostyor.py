from lib import *
from temp import beat as BT
HERO=dict(skin='dba482',top='f0ead8',bottom='2b2d3a',hair='3a2418',style='messy',shoes='3a2a20')
def build(c):
    """то, что у него в голове: ночь, костёр, табор"""
    A=coll('noch'); box((80,80,.02),mat('2f3d2a',.95),(0,10,-.01)); cyl(2.6,.012,mat('5a4a34',.95),(0,0,0))
    r=random.Random(5)
    for i in range(130): 
        a=r.uniform(-1.25,1.25); e=r.uniform(.1,.95); ball(r.uniform(.03,.07),mat('ffffff',.5,9),(38*math.sin(a),38*math.cos(a),4+26*e),n=6)
    ball(1.9,mat('fff3cf',.6,2.6),(-11,34,16.5))
    for i in range(18):
        x=-17+2*i+r.uniform(-.6,.6); y=r.uniform(8,14); h=r.uniform(4,7); cyl(1.2,h,mat('1c3326',.95),(x,y,.3),.02,n=9)
    # кибитки
    for wx,wy,rot,c1,c2 in((-3.5,3.6,.35,'9a2f2f','e0a83a'),(3.7,3.9,-.4,'2f6a5a','d9553a')):
        e=bpy.data.objects.new('kib',None); A.objects.link(e); e.location=(wx,wy,0); e.rotation_euler=(0,0,rot)
        box((2.3,1.3,1.0),mat(c1,.6),(0,0,1.25),.04,parent=e); box((2.4,1.36,.09),mat(c2,.5),(0,0,.76),parent=e); box((2.4,1.36,.09),mat(c2,.5),(0,0,1.74),parent=e)
        ro=cyl(.74,2.5,mat('e8dcc0',.8),(-1.25,0,1.72),n=28,parent=e); ro.rotation_quaternion=Quaternion((0,1,0),math.pi/2)
        for x in(-.6,.6): box((.46,.04,.52),mat('ffcf7a',.5,2.2),(x,-.66,1.27),parent=e); box((.54,.03,.06),mat(c2,.5),(x,-.67,.98),parent=e)
        for x in(-.75,.75):
            for y in(-.68,.68): tube([(x+.42*math.cos(a*.314),y,.44+.42*math.sin(a*.314)) for a in range(20)],.04,mat(c2,.5),closed=True,parent=e); [box((.8,.03,.035),mat(c2,.5),(x,y,.44),parent=e) for _ in(0,)]
    # гирлянда
    lam=[]
    for i in range(15): u=i/14; lam.append(ball(.055,mat(('ffd27a','ff8a5a','ffe9b0')[i%3],.5,7),(-3+6*u,2.6,3.0-.65*math.sin(math.pi*u)),n=10))
    tube([(-3+6*i/14,2.6,3.05-.65*math.sin(math.pi*i/14)) for i in range(15)],.008,mat('1a1a1a',.8))
    # костёр
    for i in range(7): a=i*.9; o=limb(.55,.05,.045,mat('4a2e1c',.9)); o.matrix_world=frame(V((math.cos(a),math.sin(a),.75)),V((0,0,1)),V((-.32*math.cos(a),-.32*math.sin(a)-.55,.05)))
    for i in range(12): a=i*.5236; ball(.11,mat('6a655e',.9),(.5*math.cos(a),-.55+.5*math.sin(a),.04),(1,1,.7),n=10)
    fl=[obj(rev([(.02,0),(.17*k,.12),(.13*k,.34),(.05*k,.6),(.003,.85)],14),mat(cc,.5,e_)) for k,cc,e_ in((1.25,'f02a00',1.1),(.95,'ff4a00',1.2),(.6,'ffa800',1.5),(.8,'f53800',1.1),(.7,'ff6000',1.2))]; fp=[(0,0),(.07,.03),(0,-.05),(-.13,.02),(.13,-.02)]
    fire=light('POINT',(0,-.6,.75),(0,0,0),230,3,(1,.58,.26)); light('AREA',(-3,-6,4),(0,.5,1),330,3,(.6,.7,1)); fr=light('AREA',(.4,-2.6,.8),(0,.8,1.2),55,1.2,(1,.66,.38)); spk=[(ball(.011,mat('ffb04a',.5,14),n=6),r.uniform(-.3,.3),r.uniform(-.3,.3),r.random()) for _ in range(34)]
    lg=limb(1.3,.17,.17,mat('5a3a24',.9)); lg.matrix_world=frame(V((1,0,0)),V((0,0,1)),V((-.65,.95,.2)))
    man=Man(**HERO); G=Guitar(); vest=[box((.11,.02,.36),mat('8e2a2a',.7),(x*.095,-.115,.28),.02,parent=man.P['torso']) for x in(-1,1)]
    D=[]
    for i,(sk_,tp,skr,h,st,fm) in enumerate((('c98f66','d8432f','d8432f','1c1210','long',True),('b9835c','2f7a6a','e0a83a','1c1210','braid',True),('c98f66','6a3a8a','6a3a8a','2a1812','curls',True),('b9835c','e8dcc0',None,'1c1210','messy',False),('c98f66','c9862e',None,'1c1210','curls',False))):
        D.append(Man(skin=sk_,top=tp,bottom='24242e',skirt=skr,hair=h,style=st,fem=fm,h=.95 if fm else 1.02,shoes='2a1a14'))
    def go(t,T,w):
        world((.045,.065,.16),.8); b=BT(T); fk=1+.18*math.sin(T*17)+.12*math.sin(T*29+1); fire.data.energy=230*fk
        for i,(o,(x,y)) in enumerate(zip(fl,fp)): q=1+.22*math.sin(T*(11+i*2.3)+i); o.location=(x,-.55+y,.1); o.scale=(1.1-.1*q,1.1-.1*q,q*(.62 if i<3 else .48)); o.rotation_quaternion=Quaternion((0,1,0),.1*math.sin(T*7+i))
        for o,x,y,p in spk: u=(p+T*.55)%1; o.location=(x+.18*math.sin(T*2+p*9),-.55+y,.6+2.4*u); o.scale=(1-u,)*3
        st=math.sin(b*2*math.pi); nod=abs(math.sin(math.pi*b))
        play(man,G,T,at=(0,.75,0),pelvis=(0,.1,.47),off=(-.1,-.24,.25),tilt=.36,strum=st,plat=.05+.13*(.5+.5*math.sin(b*.8)),nod=nod,fL=(.17,-.42,.075+.05*max(0,math.sin(math.pi*b))),fR=(-.17,-.42,.075),hroll=.08*math.sin(b*math.pi/2),hyaw=.1)
        G.set(plat=G.plat,head=14,red=14,strg=[.4+.6*max(0,math.sin(b*7+k)) for k in range(6)],lit=[max(0,math.sin(b*6+k)) for k in range(4)]); man.face(.09 if math.sin(T*.9)>-.2 else .95,(0,0),.8,smile=True)
        for i,m in enumerate(D):
            a0=(-1.95,1.95,-1.05,1.05,-2.75)[i]; y=(.55,.6,1.9,1.95,1.5)[i]; k=.35+.65*sat(T/5); s=math.sin(math.pi*b+i); z=abs(math.sin(math.pi*b+i*.7)); sp=(b*.9+i*1.3) if m.sk else .35*s
            m.pose(at=(a0+.12*s*k,y,.10*z*k),yaw=sp if m.sk else (-.25 if a0>0 else .25)+.35*s,side=.07*s,hL=(.34+.1*s,-.12,1.62+.12*z) if m.sk or z>.0 else None,hR=(-.36,-.14,1.15+.45*(1-z)) if m.sk else (-.3,-.2,1.25+.35*z),eL=(1,.2,-.3),eR=(-1,.2,-.3),fL=(.12,-.02,.075+.16*max(0,s)*k),fR=(-.12,.02,.075+.16*max(0,-s)*k),hpitch=-.08); m.face(.95,(0,0),.8,smile=True)
            if m.sk: q=1+.32*k*(.6+.4*z); m.sk.matrix_world=m.sk.matrix_world@Matrix.Diagonal((q,q,1-.07*k,1))
        if w==0: cam(c,(-.75+.12*t,-3.0+.12*t,1.75),(.03,.6,1.0),38)
        else: cam(c,(.9*math.cos(t*.35)-.2,-5.2,2.05),(0,.8,1.12),34)
    return [(0,3.2,(A,),lambda t,T:go(t,T,0)),(3.2,14.6,(A,),lambda t,T:go(t,T,1))]
SUB=[];SLOGAN=''
