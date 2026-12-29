from lib import *
def build(c):
    A=coll('lift'); met=mat('9a9da2',.3,metal=1); wd=mat('7a5a3e',.5)
    box((2.2,1.9,.05),mat('5c4f45',.5),(0,-.95,-.025)); box((2.2,.05,2.5),wd,(0,.025,1.25)); box((2.2,1.9,.05),mat('d8d4c8',.7),(0,-.95,2.5))
    for x in(-1,1): box((.05,1.9,2.5),wd,(x*1.12,-.95,1.25)); box((.04,1.7,.05),met,(x*1.06,-.95,1.0),.01)
    box((2.0,.04,.05),met,(0,-.05,1.0),.01); box((1.5,.02,1.1),mat('b9c4c9',.08,metal=1),(0,-.005,1.75))
    for x in(-.55,.55): box((.5,.5,.02),mat('fff1d6',.5,5),(x,-.95,2.47))
    l1=light('AREA',(0,-.95,2.42),(0,-.95,0),42,1.2,(1,.92,.78)); l2=light('AREA',(0,-3.6,1.8),(0,-.6,1.2),34,1.5,(1,.95,.88))
    pan=box((.2,.03,.7),met,(.92,-.05,1.35),.01); bt=[cyl(.022,.012,mat('ffcf7a',.4,2 if i==3 else .1),(.92,-.07,1.15+.08*i)) for i in range(5)]
    for b in bt: b.rotation_quaternion=Quaternion((1,0,0),math.pi/2)
    man=Man(skin='dba482',top='47546b',bottom='2e3542',hair='33271f',style='messy'); 
    tie=[tube([(0,-.115,.49),(0,-.128,.38),(0,-.13,.24)],[.014,.024,.03],mat('a83a34',.6),parent=man.P['torso'])]
    bs=Man(skin='c98f66',top='6b625a',bottom='4a443e',hair='b5b5b5',beard='b5b5b5',old=True); wo=Man(skin='e2b08e',top='8a4a62',skirt='3d3a46',bottom='6a5a4a',hair='5a3420',style='long',fem=True,h=.95)
    ph=box((.075,.012,.15),mat('111318',.2),(0,0,0),.006); ph2=box((.066,.013,.135),mat('9fd0ff',.4,1.5),(0,0,0)); bag=box((.36,.1,.27),mat('4a3022',.6),(0,0,0),.02)
    G=Guitar()
    # вид наружу: двери и сцена
    def others(t,T,m):
        bo=abs(math.sin(math.pi*T*136/60)) if m else 0
        bs.pose(at=(-.68,-.42,0),yaw=.15,hyaw=(.75 if m else .0),hpitch=.02-.12*bo,hL=(.25,-.05,.8),hR=(-.25,-.08,.8)); bs.face(1.5 if m else .5,(.6 if m else 0,.1 if m else .5),1.4 if m else -.2,(.8,1.2 if m else .15))
        h=wo.W3((0,-.3,1.12)) if hasattr(wo,'W') else V((.68,-.8,1.1)); wo.pose(at=(.68,-.45,0),yaw=-.15,hyaw=(-.75 if m else 0),hpitch=(.35 if not m else -.05),hR=(-.06,-.28,1.08),hL=(.24,-.05,.8)); wo.face(1.4 if m else .6,(-.6 if m else 0,.1 if m else -.6),1.2 if m else 0,(.7,.9 if m else .15))
        q=wo.P['haR'].matrix_world.translation+V((0,-.03,.06)); ph.matrix_world=ph2.matrix_world=Matrix.Translation(q)@Matrix.Rotation(-.5,4,'X'); bag.matrix_world=Matrix.Translation(bs.P['haR'].matrix_world.translation+V((0,0,-.2)))
    def skuka(t,T):
        world((.3,.28,.25),.3); others(t,T,0); G.at(Matrix.Translation((0,0,-9))); s=.6*math.sin(t*.8)
        G.at(Matrix.Translation((.02,-.72,.02))@Matrix.Rotation(-.16,4,'X')@Matrix(((1,0,0),(0,0,-1),(0,1,0))).to_4x4()@Matrix.Rotation(math.pi,4,'Z')@Matrix.Translation((0,-.885,0))); G.set(head=1.5,red=1.5,plat=.05)
        man.pose(at=(0,-.5,0),hL=(.27,-.05,.8),hR=(-.12,-.2,.9),hpitch=.05+.2*ramp(t,1.6,2.6),hyaw=0); man.face(.55 if not 1.0<t<1.13 else .1,(0,.4 if t<1.5 else -.6),-.2,(.8,.15)); cam(c,(0,-3.7+.12*t,1.45),(0,-.6,1.3),38)
    def akkord(t,T):
        others(t,T,t>.45); u=ramp(t,.35,.42); fl=math.exp(-max(0,t-.4)*5)*u; world((.3,.28,.25),.3+.4*fl); l1.data.energy=42*(1-.55*u); play(man,G,T,at=(0,-.6,0),strum=.9-1.8*u if t<.9 else math.sin(T*136/30*math.pi),plat=.08+.1*ramp(t,.9,1.3),nod=u*abs(math.sin(math.pi*T*136/60)),hyaw=.05); G.set(plat=G.plat,head=2+24*u,red=2+16*u,strg=[u]*6,lit=[u]*4); man.face(1.2,(0,-.1),.8,smile=t>.5); l2.data.energy=34+90*fl; cam(c,(.04*fl*math.sin(t*80),-3.35+.1*t,1.45),(0,-.6,1.3),38)
    # обратная сторона: из лифта на сцену
    B=coll('dveri'); D=[box((1.12,.06,2.5),met,(0,0,0)) for _ in(0,1)]
    for x in(-1,1): box((.5,.3,2.9),mat('3b3d42',.4),(x*1.36,-2.15,1.3))
    box((3.2,.3,.5),mat('3b3d42',.4),(0,-2.15,2.62)); [box((6,.3,6),mat('24262b',.6),(x*4.6,-2.15,1.3)) for x in(-1,1)]; box((14,.3,3),mat('24262b',.6),(0,-2.15,4.3)); box((2.2,2.1,.05),mat('5c4f45',.5),(0,-1.05,-.025)); text('ЭТАЖ  7',.14,mat('ffb14a',.5,4),(0,-1.98,2.58),(math.pi/2,0,math.pi)); 
    CR=Crowd(-11,11,-28,-7,z=-1.1,n=380,seed=4); box((60,40,.02),mat('0c0d14',.9),(0,-24,-1.1)); box((9,3.6,1.05),mat('16161c',.4),(0,-4.0,-.56))
    sp=[light('SPOT',(x,-24,8),(x*.1,-2,1),6000,2,h,.5) for x,h in((-8,(.3,.6,1)),(-3,(1,.25,.45)),(3,(1,.7,.25)),(8,(.3,.6,1)))]+[light('AREA',(0,-5,7),(0,-11,0),2600,9,(.45,.55,1)),light('AREA',(0,-3.4,3.2),(0,-1,1),60,1.4,(.6,.75,1)),light('AREA',(-.8,.6,2.2),(0,-1.4,1.1),30,1.2,(1,.85,.65))]
    for x in(-9,-4.5,0,4.5,9): box((1.4,.2,.8),mat('fff6e0',.5,9),(x,-31,4.4))
    def dveri(t,T):
        world((.05,.06,.14),.7); u=ramp(t,.25,1.0); CR.bob(T,a=.16); b=T*136/60
        for i,o in enumerate(D): o.location=((-1 if i==0 else 1)*(.555+1.05*u),-2.1-.08,1.25)
        man.pose(at=(0,0,0)); play(man,G,T,at=(0,-1.15-.0*t,0),strum=math.sin(b*2*math.pi),plat=.12,nod=abs(math.sin(math.pi*b)),side=.05*math.sin(math.pi*b)); G.set(plat=.12,head=26,red=20); cam(c,(.55-.08*t,1.35,1.8),(0,-2.3,1.3),28)
    C=coll('scena'); ST=Stage(); 
    for x in(-1,1): 
        box((.9,.12,2.5),met,(x*1.6,1.9,2.25)); box((.2,.2,2.8),mat('3b3d42',.4),(x*2.1,1.9,2.4))
    box((4.4,.2,.35),mat('3b3d42',.4),(0,1.9,3.7)); box((2.3,.05,2.5),mat('c79a62',.6,.8),(0,2.0,2.25))
    def scena(t,T):
        world((.03,.04,.09),.5); b=T*136/60; st=math.sin(b*2*math.pi); ST.go(T,math.exp(-((b)%2)*3)*.6)
        play(man,G,T,at=(0,-.1,1),strum=st,plat=.05+.16*(.5+.5*math.sin(t*2.2)),nod=abs(math.sin(math.pi*b)),side=.06*math.sin(math.pi*b),twist=.12*math.sin(math.pi*b/2),fL=(.22,-.12,.075),fR=(-.22,.08,.075)); G.set(plat=G.plat,strg=[.4+.6*max(0,math.sin(T*15+k)) for k in range(6)],lit=[max(0,math.sin(T*14+k)) for k in range(4)],head=18,red=20); man.face(.95,(.2,0),.5,smile=True)
        for m,x,ph_ in((bs,-1.15,0),(wo,1.15,.5)):
            z=abs(math.sin(math.pi*(b+ph_))); m.pose(at=(x,.75,1),yaw=0,pelvis=(0,0,.93-.03*z),hL=(.3,-.15,1.55+.18*z),hR=(-.3,-.15,1.55+.18*(1-z)),eL=(1,.2,-.4),eR=(-1,.2,-.4),hpitch=.2*z); m.face(1,(0,0),.8,(1.2,.9))
        z=t; cam(c,(-.9+.35*z,-3.7-.75*z,2.0+.2*z),(.05,0,1.95),32)
    M=coll('m'); 
    def mv(o):
        for k in list(o.users_collection): k.objects.unlink(o)
        M.objects.link(o)
    for m in(man,):
        for o in [*m.P.values(),m.head,*m.head.children_recursive,*[y for x in m.P.values() for y in x.children_recursive]]: mv(o)
    for o in G.o.values(): mv(o)
    N=coll('n')
    for m in(bs,wo):
        for o in [*m.P.values(),m.head,*m.head.children_recursive,*[y for x in m.P.values() for y in x.children_recursive]]+([m.sk] if m.sk else []):
            for k in list(o.users_collection): k.objects.unlink(o)
            N.objects.link(o)
    return [(0,4.0,(A,M,N),skuka),(4.0,6.2,(A,M,N),akkord),(6.2,8.8,(B,M),dveri),(8.8,10.565,'ins',('dba482','47546b','left',42.437)),(10.565,13.6,(C,M,N),scena)]
SUB=[(.4,3.2,'Девять утра. Опять этот лифт.')]
SLOGAN='Твоя песня. |Твои руки.'
