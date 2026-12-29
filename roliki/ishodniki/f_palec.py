from lib import *
def fon(cc): return box((40,.1,20),mat(cc,1),(0,3.2,5)),box((40,30,.1),mat(cc,1),(0,-8,-.05))
def build(c):
    KS=[]
    def planshet():
        e=bpy.data.objects.new('pl',None); CUR[0].objects.link(e); e.rotation_mode='QUATERNION'; box((.36,.02,.27),mat('15161a',.3),(0,0,0),.012,parent=e); box((.33,.03,.24),mat('f4f4f2',.5,.8),(0,0,0),parent=e)
        t=[box((.3,.036,.075),mat(q,.5,1.1),(0,0,0),parent=e) for q in('e8552e','e8b23a','4aa3a0','7a6ad0','d9608a')]; return e,t
    def lenta(t,u):    # лента картинок едет вслед за пальцем
        for i,o in enumerate(t):
            z=((i*.085+u*.17+.2125)%.425)-.2125; o.location.z=z; o.scale=(1,1,max(.01,min(1,(.118-abs(z)+.0375)/.075)) if abs(z)>.08 else 1); o.hide_render=abs(z)>.15
            if .08<abs(z)<=.15: o.location.z=math.copysign(.12-.0375*o.scale[2],z)
    A=coll('malysh'); fon('f2b63c'); light('AREA',(-2,-4,3.2),(0,-.4,.4),210,2.4,(1,.97,.92)); light('AREA',(2.6,-3,2),(0,-.4,.4),70,2,(1,.95,.85)); K1=dict(skin='e8b797',top='f5f3ee',bottom='4a7a9a',shoes='ffffff',hair='8a5a34',style='messy',h=.56); mal=Man(**K1); e1,t1=planshet(); box((.55,.5,.18),mat('e8552e',.8),(0,.02,.09),.05)
    B=coll('ded'); fon('5a9ab0'); light('AREA',(-2,-4,3.4),(0,-.4,1),230,2.4,(1,.97,.92)); light('AREA',(2.6,-3,2.2),(0,-.4,1),80,2,(.9,.95,1)); K2=dict(skin='dfae8c',top='b5523c',bottom='3a3f4a',shoes='4a3426',hair='dcdcdc',old=True,beard='e6e6e6',h=.98); ded=Man(**K2); box((.62,.6,.44),mat('e8d9bd',.8),(0,.05,.22),.05); e2,t2=planshet()
    def ochki(m):
        K=m.k; g=mat('2a2a2e',.3)
        for x in(-1,1): tube([(x*.047*K+.036*K*math.cos(a*.5236),-.142*K,.15*K+.034*K*math.sin(a*.5236)) for a in range(12)],.0035*K,g,closed=True,parent=m.head)
        tube([(-.012*K,-.145*K,.155*K),(.012*K,-.145*K,.155*K)],.003*K,g,parent=m.head)
        for x in(-1,1): ball(.05*K,mat('dcdcdc',.8),(x*.105*K,.045*K,.14*K),(.6,1,1.3),parent=m.head)
    ochki(ded)
    def sw(t):
        """взмахи пальцем: сколько пролистано и где палец"""
        n=int(t/.72); f=t/.72-n; u=sm(f/.45); return n+u, (u if f<.45 else 1-sm((f-.45)/.5)), (0 if f<.45 else math.sin(math.pi*sat((f-.45)/.5)))
    def list_(m,e,tt,t,T,at,pv,pos,rot,fl,fr,camf):
        world((.8,.8,.8),.35); n,y,off=sw(t); M=Matrix.Translation(V(pos))@Matrix.Rotation(rot,4,'X'); e.matrix_world=M; lenta(tt,n); K=m.k
        R=M.to_3x3(); hp=M@V((.03,.05,-.06+.1*y)); q=M@V((-.19,.0,-.06))
        m.pose(at=at,pelvis=pv,hR=('w',q+V((0,.02,-.02))),hL=('w',hp+V((.02,.03+.05*off,.02))),fL=fl,fR=fr,hpitch=.3,eL=(1,.3,-.5),eR=(-1,.3,-.5)); m.face(1.05,(0,-.6),.4+.4*(n%2>1),smile=True); camf(t)
    def s1(t,T): list_(mal,e1,t1,t,T,(0,0,0),(0,0,.42),(0,-.36,.44),-.62+math.pi,(.14,-.5,.06),(-.14,-.5,.06),lambda t:cam(c,(.62-.05*t,-2.15+.05*t,.92),(0,-.12,.45),42))
    def s2(t,T): list_(ded,e2,t2,t,T,(0,0,0),(0,0,.54),(0,-.5,.93),-.62+math.pi,(.14,-.46,.075),(-.14,-.46,.075),lambda t:cam(c,(1.05-.08*t,-3.3+.08*t,1.42),(0,-.2,.82),42))
    C=coll('gitara'); G=Guitar(); box((30,30,.02),mat('050507',.25),(0,0,-.62)); sl=light('AREA',(0,-1,1.4),(0,0,0),0,.35,(.9,.95,1)); sl.data.shape='RECTANGLE'; sl.data.size_y=1.4; rm=light('AREA',(.4,1.6,.7),(0,0,0),50,.8,(1,.42,.25)); ff=light('AREA',(-1,-2,.8),(0,0,0),10,1,(.6,.75,1))
    def krasa(t,T):
        world((.01,.012,.02),.4); u=ramp(t,.2,2.2); e=ramp(t,.35,.42)*(1 if t>.6 else (t<.5)); a=-.35+.22*t
        G.at(Matrix.Rotation(a,4,'Z')@Matrix.Rotation(-.12,4,'Y')@HOLD.to_4x4()@Matrix.Translation((0,-.5,0))); G.set(head=.05+26*e,red=.1+16*e,plat=.06+.14*ramp(t,1.0,2.2),strg=[ramp(t,1.2+.08*i,1.3+.08*i)*.8 for i in range(6)],lit=[ramp(t,1.5,1.6)]*4)
        sl.location=(-1.3+2.6*u,-1.0,.75); sl.rotation_euler=(V((-.35+.7*u,0,0))-sl.location).to_track_quat('-Z','Y').to_euler(); sl.data.energy=75; cam(c,(-.1+.06*t,-1.75+.08*t,.16),(.02,0,-.02),40)
    D=coll('vdvoem'); fon('e6dac4'); light('AREA',(-2,-4.4,3.2),(0,-.4,.9),230,2.4,(1,.97,.92)); light('AREA',(2.6,-3.4,2.2),(0,-.4,.9),90,2,(1,.9,.8)); d2=Man(**K2); ochki(d2); m2=Man(**dict(K1,h=.6)); Ga=Guitar(); Gb=Guitar(); box((.62,.6,.44),mat('e8d9bd',.8),(-.48,.05,.22),.05); box((.5,.5,.26),mat('f2b63c',.8),(.5,.02,.13),.05)
    def oba(t,T):
        world((.8,.8,.8),.35); b=T*136/60; st=math.sin(b*2*math.pi); nd=abs(math.sin(math.pi*b)); v=ramp(t,1.3,1.6)*(1-ramp(t,2.9,3.2)); kw=dict(off=(-.1,-.24,.25),tilt=.36)
        play(d2,Ga,t,at=(-.48,0,0),pelvis=(0,0,.54),strum=st,plat=.06+.12*(.5+.5*math.sin(t*2.2)),nod=nd*(1-v),fL=(.15,-.45,.075+.05*nd),fR=(-.15,-.45,.075),hyaw=.15+.45*v,hpitch=.15-.02*v,**kw); d2.face(1+.45*v,(.9*v,-.5*v),.5+1.0*v,(1,.5),smile=True)
        play(m2,Gb,t,at=(.5,0,0),pelvis=(0,0,.52),strum=st,plat=.06+.12*(.5+.5*math.sin(t*2.2+1)),nod=nd*(1-v),scale=.66,fL=(.15,-.45,.12+.08*nd),fR=(-.15,-.45,.12),hyaw=.1-.6*v,hpitch=.15-.25*v,off=(-.1,-.24,.27),tilt=.36); m2.face(1+.45*v,(-.9*v,.5*v),.5+1.0*v,(1,.5),smile=True)
        for g,q in((Ga,0),(Gb,2)): g.set(plat=g.plat,head=14,red=16,strg=[.4+.6*max(0,math.sin(T*15+k+q)) for k in range(6)],lit=[max(0,math.sin(T*13+k+q)) for k in range(4)])
        cam(c,(.2-.08*t,-3.9-.05*t,1.3),(0,-.1,.76),47)
    return [(0,2.5,(A,),s1),(2.5,5.0,(B,),s2),(5.0,7.75,(C,),krasa),(7.75,9.5,'ins',('dfae8c','b5523c','left',42.437)),(9.5,13.25,(D,),oba)]
SUB=[(.4,2.2,'Его никто не учил.'),(2.9,4.6,'Его тоже.')]
SLOGAN='Гитара, которая |понятна сразу.'
