from lib import *
class Cat:
    def __init__(s,c='d9883d',c2='f3e3c8'):
        a=mat(c,.75); w=mat(c2,.8); s.P={}; P=s.P; s.h=bpy.data.objects.new('ch',None); CUR[0].objects.link(s.h); s.h.rotation_mode='QUATERNION'; H=s.h
        P['b']=obj(rev([(.02,-.19),(.075,-.16),(.095,-.08),(.085,.03),(.088,.1),(.06,.16),(.02,.18)],22,1,1.08),a)
        for i in range(4): t=tube([(.0965*math.cos(q)*(1-.04*i),.104*math.sin(q)*(1-.04*i),-.11+.055*i) for q in [math.pi*(.12+.76*j/12) for j in range(13)]],.008,mat('9c5522',.8),parent=P['b'])
        ball(.075,a,(0,0,0),(1.08,.92,.95),parent=H); ball(.036,w,(0,-.058,-.022),(1.15,.75,.8),parent=H); ball(.009,mat('c9665e',.4),(0,-.085,-.008),(1.2,.7,.8),parent=H)
        for x in(-1,1):
            e=obj(rev([(.034,0),(.02,.035),(.002,.07)],12,1,.5),a,(x*.045,.0,.045),parent=H); e.rotation_quaternion=Quaternion((0,1,0),x*.25)
            for k in(-1,0,1): tube([(x*.03,-.075,-.022),(x*.11,-.085,-.02+.018*k)],.0011,mat('f5f0e4',.5),n=5,parent=H)
        s.e=[ball(.019,mat('b7d34a',.2),(x*.03,-.06,.018),(1,.5,1.1),parent=H) for x in(-1,1)]; s.p=[ball(.012,mat('0c0c0c',.1),(x*.031,-.068,.018),(.55,.4,1.25),parent=H) for x in(-1,1)]
        s.gl=bpy.data.objects.new('gl',None); CUR[0].objects.link(s.gl); s.gl.parent=H
        for x in(-1,1): box((.046,.008,.032),mat('08080a',.1),(x*.03,-.079,.02),.008,parent=s.gl)
        box((.02,.006,.006),mat('08080a',.1),(0,-.08,.028),parent=s.gl)
        for n in 'abcd': P['u'+n]=limb(.09,.03,.02,a); P['l'+n]=limb(.085,.02,.016,a); P['f'+n]=ball(.022,w,s=(.9,1.25,.7))
        s.tail=[ball(.021-.0006*i,a if i<11 else w,n=10) for i in range(14)]
    def pose(s,M,t,feet,hy=0,hp=0,gl=False,eye=1,tail=None):
        """M: тело, ось X вперёд; feet: 4 мировые точки (перед л/п, зад л/п)"""
        s.P['b'].matrix_world=M@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Rotation(math.pi/2,4,'Z')
        s.h.matrix_world=M@Matrix.Translation((.215,0,.085))@Matrix.Rotation(math.pi/2+hy,4,'Z')@Matrix.Rotation(hp,4,'X')
        for n,f,x,y in zip('abcd',feet,(.12,.12,-.12,-.12),(.05,-.05,.05,-.05)):
            a=M@V((x,y,-.02)); m,q=ik(a,V(f)+V((0,0,.014)),.09,.085,M.to_3x3()@V((1 if n in 'cd' else -1,0,0))); s.P['u'+n].matrix_world=frame(m-a,V((0,1,0)),a); s.P['l'+n].matrix_world=frame(q-m,V((0,1,0)),m); s.P['f'+n].matrix_world=Matrix.Translation(q)@Matrix.Rotation(M.to_euler().z+math.pi/2,4,'Z')
        tail=tail or (lambda u:V((-.17-.12*u,.05*math.sin(t*4+u*3),.02+.28*u)))
        for i,b in enumerate(s.tail): b.matrix_world=Matrix.Translation(M@tail(i/13))
        for o in s.gl.children: o.hide_render=not gl
        for e,p in zip(s.e,s.p): e.scale=p.scale=(1,1,max(.08,eye)); 
def build(c):
    A=coll('kuh'); room(4.6,5,2.7,mat('9fb0a8',.9),mat('8a6a4c',.6))
    box((2.6,.55,.9),mat('e6e0d2',.6),(-.6,-.3,.45),.02); box((2.7,.62,.05),mat('5c4636',.4),(-.6,-.31,.925),.01); box((2.6,.35,.6),mat('e6e0d2',.6),(-.6,-.18,2.),.02)
    box((.7,.6,1.95),mat('d7dadd',.3),(1.3,-.33,.98),.04); cyl(.012,.5,mat('8d9296',.3,metal=1),(1.03,-.66,1.05))
    box((1.7,.95,.05),mat('b98a56',.5),(0,-1.75,.75),.015)
    for x in(-.75,.75):
        for y in(-2.1,-1.4): cyl(.03,.73,mat('b98a56',.5),(x,y,0),n=12)
    cyl(.05,.1,mat('d1493c',.4),(-.55,-1.45,.775),.055); 
    light('AREA',(-1.8,-3.6,2.5),(0,-1.7,.8),110,1.6,(1,.9,.76)); light('AREA',(2.2,-3,2.2),(0,-1.6,1),45,1.4,(.75,.86,1)); light('POINT',(0,-1.3,2.5),(0,0,0),45,2,(1,.88,.7))
    G=Guitar(); G0=Matrix.Translation((.45,-1.8,.82))@Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Translation((0,-.45,0)); G.at(G0)
    # гитара лежит на столе струнами вверх: деко слева? y(+) -> -x
    cat=Cat(); man=Man(skin='dba482',top='8a4a3c',bottom='5a6a86',hair='2c2320',style='messy')
    sw=box((.12,.12,.022),mat('d9a75c',.8),bev=.008); sw2=box((.115,.115,.012),mat('b84a3c',.7)); sw3=box((.12,.12,.02),mat('d9a75c',.8),bev=.008)
    hd=light('SPOT',(0,0,0),(1,0,0),0,.5,(.7,.87,1),1.2,.7)
    def sand(p,q=0):
        for o,z in((sw,0),(sw2,.018),(sw3,.034)): o.matrix_world=Matrix.Translation(V(p)+V((0,0,z)))@Matrix.Rotation(q,4,'X')
    def neck(y,x=0,z=.026): return G.p(x,y,z)
    def walk(T,x0,v,G_on,gl=False):
        """кот идёт по грифу от головки к деке; платформа едет под передними лапами"""
        y=x0+v*T; ph=T*7
        fr=y+.12; pl=min(.34,max(.03,fr-.02)); cars=(.017*math.sin(T*13),.017*math.sin(T*11+1),.017*math.sin(T*12+2),.017*math.sin(T*14+3))
        hit=[max(0,math.sin(T*14+k*1.6)) for k in range(4)]
        G.set(plat=pl,cars=cars,lit=hit if G_on else (0,)*4,strg=[.25+.75*max(0,math.sin(T*15+k)) for k in range(6)] if G_on else (0,)*6,head=14 if G_on else .3,red=10 if G_on else .3)
        C=G.p(0,y,.0); M=Matrix.Translation(C+V((0,0,.2+.006*math.sin(ph*2))))@Matrix.Rotation(math.pi,4,'Z')
        ft=[]
        for i,(dy,dx,p) in enumerate(((.12,-.016,0),(.12,.016,math.pi),(-.12,-.016,math.pi),(-.12,.016,0))):
            sw_=math.sin(ph+p); yy=y+dy+.035*math.cos(ph+p)*(-1); zz=.027+.035*max(0,sw_); ft.append(G.p(dx,yy,zz if i<2 else max(zz,.003)))
        return M,ft
    # направление: +y гитары -> мир -x (после поворота на 90)
    def s1(t,T):
        world((.4,.42,.45),.4); M,ft=walk(t,-.06,.07,False); man.pose(at=(-1.2,-.95,0),yaw=2.9,hL=(.12,-.3,1.05),hR=(-.12,-.3,1.05),hpitch=.2); man.face(); sand((-.95,-.62,.96))
        cat.pose(M,t,ft,hy=.35*math.sin(t*1.5),hp=.15); hd.data.energy=0; cam(c,(.35,-3.75+.1*t,1.45),(.22,-1.6,.93),34)
    def s2(t,T):
        world((.35,.38,.45),.35); on=t>.35; M,ft=walk(t,.09,.075,on); 
        tl=lambda u:V((-.17-.16*u,.06*math.sin(t*9+u*2),.02+.14*u-.05*u*u))
        cat.pose(M,t,ft,hy=-.2+.2*math.sin(t*3),hp=.35,gl=False,eye=1.3); hd.data.energy=0; k=G.p(0,.2+.075*t,.05); cam(c,k+V((-.12,-.95,.42)),k+V((-.03,0,.12)),42)
    def s3(t,T):
        b=T*136/60; world((.2,.15,.35),.4); G.set(plat=.15+.1*math.sin(t*5),cars=[.018*math.sin(t*12+k) for k in range(4)],lit=[max(0,math.sin(t*14+k)) for k in range(4)],strg=[.4+.6*max(0,math.sin(t*15+k)) for k in range(6)],head=20,red=16)
        # кот стоит на деке на задних лапах, передними и хвостом по струнам
        P0=G.p(.0,.50,.045); M=Matrix.Translation(P0+V((0,0,.27+.015*abs(math.sin(math.pi*b)))))@Matrix.Rotation(-math.pi/2+.25*math.sin(math.pi*b/2),4,'Z')@Matrix.Rotation(-1.15,4,'Y')
        st=math.sin(b*2*math.pi); ft=[P0+V((.09+.03*st,-.14,.42+.08*st)),P0+V((-.12,-.13,.44-.09*st)),P0+V((.05,.0,.0)),P0+V((-.05,0,0))]
        sx=G.p(.03*st,.66,.05); Mi=M.inverted(); e=Mi@sx; a=V((-.17,0,0)); mid=Mi@(sx+V((.03,.04,.16)))
        cat.pose(M,t,ft,hy=.2*math.sin(math.pi*b),hp=1.1+.25*abs(math.sin(math.pi*b)),gl=True,tail=lambda u:a*(1-u)**2+mid*2*u*(1-u)+e*u*u)
        man.pose(at=(5,0,0)); hd.location=G.p(0,.5,.1); hd.data.energy=0
        cam(c,(.1+.05*t,-3.15+.12*t,1.42),(.36,-1.8,1.2),42,.04*math.sin(t*3))
    def s4(t,T):
        world((.4,.42,.45),.4); s3(t,T); world((.4,.42,.45),.4); fl=ramp(t,.7,1.15)**2; man.pose(at=(-.95,-1.0,0),yaw=.45,hR=(-.1,-.3,1.38),hL=(.24,-.05,.8),hpitch=.05); man.face(1.6,(.3,-.1),1.6,(.9,1.8)); p=man.P['haR'].matrix_world.translation
        sand(p+V((.02,-.1,-.02-1.25*fl)) ,1.2*fl); cam(c,(-1.0,-2.75+.1*t,1.5),(-.93,-1.0,1.45),46)
    def s5(t,T):
        b=T*136/60; st=math.sin(b*2*math.pi); world((.35,.36,.45),.45); sand((0,0,-3))
        play(man,G,t,at=(-.1,-.98,0),strum=st,plat=.06+.16*(.5+.5*math.sin(t*3)),nod=abs(math.sin(math.pi*b)),side=.05*math.sin(math.pi*b),fL=(.2,-.1,.075),fR=(-.2,.1,.075)); man.face(.95,(0,0),.5,smile=True)
        G.set(plat=G.plat,lit=[max(0,math.sin(t*14+k)) for k in range(4)],strg=[.4+.6*max(0,math.sin(t*15+k)) for k in range(6)],head=16,red=14)
        q=V((.5,-1.85,.775)); M=Matrix.Translation(q+V((0,0,.2)))@Matrix.Rotation(-math.pi/2-.9,4,'Z')@Matrix.Rotation(-.75,4,'Y')
        R=Matrix.Rotation(-.9,3,'Z'); cat.pose(M,t,[q+R@V((.045,-.15,0)),q+R@V((-.045,-.15,0)),q+R@V((.07,.03,0)),q+R@V((-.07,.03,0))],hp=-.6,hy=.3*math.sin(t*1.2),eye=.45)
        cam(c,(.3,-3.9+.1*t,1.5),(.12,-1.2,1.2),36)
    return [(0,2.6,(A,),s1),(2.6,5.4,(A,),s2),(5.4,8.2,(A,),s3),(8.2,10.0,(A,),s4),(10.0,13.0,(A,),s5)]
SUB=[(.2,2.6,'Это кот. Он никогда не учился играть.')]
SLOGAN='Сыграет |каждый.'
