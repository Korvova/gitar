from lib import *
def build(c):
    # та же комната, у каждого возраста свой цвет; за окном меняется время года
    A=coll('komnata'); wl=[mat(q,.9) for q in('6a6f7a','8a7a5a','4f7f7a')]; room(5.2,4.6,2.7,wl[0],mat('5a3f2c',.6)); wm=bpy.data.materials.new('st'); wm.use_nodes=True; wb=wm.node_tree.nodes['Principled BSDF']; wb.inputs['Roughness'].default_value=.9
    for o in A.objects:
        if o.data.materials and o.data.materials[0]==wl[0]: o.data.materials[0]=wm
    box((2.8,2.0,.02),mat('7a3a34',.95),(0,-1.7,.01)); wn=bpy.data.materials.new('ok'); wn.use_nodes=True; we=wn.node_tree.nodes['Principled BSDF']; we.inputs['Emission Strength'].default_value=1.3
    box((1.1,.05,1.25),mat('e8e0d0',.5),(-1.25,-.02,1.65)); box((.98,.06,1.13),wn,(-1.25,-.02,1.65)); box((.04,.07,1.15),mat('e8e0d0',.5),(-1.25,-.03,1.65)); box((1.0,.07,.04),mat('e8e0d0',.5),(-1.25,-.03,1.65))
    # часы, стрелки пойдут назад
    ch=bpy.data.objects.new('ch',None); A.objects.link(ch); ch.location=(.42,-.05,1.83); k=cyl(.27,.05,mat('4a2e1c',.4),parent=ch); k.rotation_quaternion=Quaternion((1,0,0),math.pi/2); k=cyl(.235,.055,mat('f3ecdc',.6),parent=ch); k.rotation_quaternion=Quaternion((1,0,0),math.pi/2); hn=[]
    for i in range(12): a=i*math.pi/6; box((.012,.01,.035),mat('2a2a2a',.6),(.2*math.sin(a),-.06,.2*math.cos(a)),rot=0,parent=ch).rotation_quaternion=Quaternion((0,1,0),a)
    for l,w in((.13,.02),(.19,.012)): o=box((w,.008,l),mat('1a1a1a',.5),(0,0,0),parent=ch); o.data.transform(Matrix.Translation((0,-.066,l/2-.02))); hn.append(o)
    def stul(x,y,rot,col):
        e=bpy.data.objects.new('st',None); CUR[0].objects.link(e); e.location=(x,y,0); e.rotation_euler=(0,0,rot); m=mat(col,.6); box((.46,.44,.05),m,(0,0,.43),.02,parent=e); box((.46,.04,.5),m,(0,.22,.74),.02,parent=e); [box((.04,.04,.42),m,(a,b,.21),parent=e) for a in(-.2,.2) for b in(-.19,.19)]; return e
    stul(-.55,-1.35,.5,'6a4630'); stul(.72,-1.5,-.62,'6a4630'); cyl(.02,1.4,mat('8a6a3a',.4),(-1.95,-.6,0)); cyl(.22,.28,mat('ffd9a0',.6,3),(-1.95,-.6,1.35),.14); light('POINT',(-1.95,-.75,1.5),(0,0,0),45,2,(1,.75,.45))
    key=light('AREA',(-1.4,-4.3,2.5),(0,-1.3,1),100,1.6,(1,.9,.78)); fil=light('AREA',(2.3,-3.9,2.1),(0,-1.3,1),45,1.5,(.75,.85,1))
    G=Guitar(); hc=[]
    for i,d in enumerate((dict(skin='dfae8c',top='6a5a4a',bottom='3a3a42',shoes='4a3426',hair='dcdcdc',old=True,beard='e6e6e6'),dict(skin='dba482',top='7a4a3a',bottom='33384a',shoes='3a2a20',hair='8d8a86',style='messy',beard='8d8a86'),dict(skin='dba482',top='3f6a8a',bottom='33384a',shoes='3a2a20',hair='4a2f1e',style='messy',beard='4a2f1e'),dict(skin='e2ae88',top='f3efe4',bottom='3a4a6a',shoes='c8402e',hair='5a3520',style='messy'))):
        k_=coll('h%d'%i); m=Man(h=.98,**d); hc.append((k_,m))
        if i==0:
            for x in(-1,1): ball(.05,mat('dcdcdc',.8),(x*.103,.045,.137),(.6,1,1.3),parent=m.head)
    Old=coll('ona'); ona=Man(skin='e0b394',top='c8553d',skirt='5a3a4a',shoes='5a3a2a',hair='e2e0dc',style='bun',fem=True,old=True,h=.92); br=ball(.018,mat('ffd27a',.2,metal=1),(0,-.11,.44),parent=ona.P['torso'])
    # лето, фонарики, им по семнадцать
    L=coll('leto'); box((60,60,.02),mat('3f6a3a',.95),(0,10,-.01)); cyl(2.4,.05,mat('a8794e',.7),(0,-.9,0),n=48); lam=[]
    for s in(0,1):
        P=[(-3.4+6.8*i/16,1.2-1.1*s,3.1+.25*s-.7*math.sin(math.pi*i/16)) for i in range(17)]; tube(P,.007,mat('2a2a2a',.8),n=5); [ball(.07,mat(('ffd27a','ff8a5a','8ad0ff')[i%3],.5,7),(x,y,z-.07),n=12) for i,(x,y,z) in enumerate(P[1:-1])]
    r=random.Random(7)
    for i in range(12): x=-7+1.25*i+r.uniform(-.3,.3); y=r.uniform(4,6.5); cyl(.12,1.4,mat('4a3424',.9),(x,y,0),n=10); [ball(r.uniform(.6,.95),mat('2f5a3a',.95),(x+r.uniform(-.5,.5),y+r.uniform(-.4,.4),1.8+r.uniform(0,1.1)),n=14) for _ in range(4)]
    for i in range(70): a=r.uniform(-1,1); e=r.uniform(.15,.9); ball(r.uniform(.03,.06),mat('ffffff',.5,8),(36*math.sin(a),36*math.cos(a),5+22*e),n=6)
    sv=[(ball(.014,mat('e8ff8a',.5,14),n=6),r.uniform(-2.6,2.6),r.uniform(-1.8,2),r.random()) for _ in range(26)]
    light('AREA',(-2.2,-4.6,3),(0,-.8,1),170,1.8,(1,.84,.62)); light('AREA',(2.6,-3.6,2.4),(0,-.8,1),70,1.5,(.6,.7,1)); light('AREA',(0,1.6,3),(0,-.6,1.2),130,1.5,(1,.65,.4)); box((.5,.42,.46),mat('8a5f3c',.8),(-.6,-.75,.28),.03)
    dev=Man(skin='e8b797',top='c8553d',skirt='e8604a',bottom='e8b797',shoes='f3efe4',hair='b5532a',style='long',fem=True,h=.94); G2=Guitar(); m17=Man(h=.98,skin='e2ae88',top='f3efe4',bottom='3a4a6a',shoes='c8402e',hair='5a3520',style='messy')
    CW=[(.17,.19,.24),(.30,.22,.11),(.09,.24,.22),(.36,.16,.07)]; CO=[(.35,.45,.62),(.85,.45,.18),(.45,.75,.42),(1,.72,.4)]; TT=[0,3.6,4.85,6.1,7.35]
    def igr(m,g,t,T,at=(-.55,-1.35,0),yaw=.4,**k):
        b=T*1.2; kw=dict(pelvis=(0,-.02,.54),off=(-.1,-.24,.25),tilt=.36,strum=math.sin(b*2*math.pi),plat=.06+.12*(.5+.5*math.sin(T*1.6)),nod=.35*abs(math.sin(math.pi*b)),fL=(.15,-.45,.075),fR=(-.15,-.45,.075),side=.04*math.sin(math.pi*b),hyaw=.12); kw.update(k); play(m,g,T,at=at,yaw=yaw,**kw); g.set(plat=g.plat,head=12,red=12,strg=[.35+.6*max(0,math.sin(T*12+q)) for q in range(6)],lit=[max(0,math.sin(T*10+q)) for q in range(4)])
    def chas(a):
        hn[1].rotation_quaternion=Quaternion((0,1,0),a); hn[0].rotation_quaternion=Quaternion((0,1,0),a/12+1.1)
    def dom(t,T):
        i=max(k for k in range(4) if T>=TT[k]); k_,m=hc[i]; show(A,k_); f=math.exp(-(T-TT[i])*6) if i else 0; world(CO[i],.35+1.4*f); wb.inputs['Base Color'].default_value=(*CW[i],1); we.inputs['Emission Color'].default_value=(*CO[i],1); key.data.energy=100+500*f
        chas(2.0-max(0,T-2.6)**2*3.2); igr(m,G,t,T,hpitch=.2 if i==0 else .1); m.face(.09 if (T<2.9 or i in(1,2)) else 1.1,(.1,-.2),.3+.3*i,(1,.3),smile=True); u=ramp(T,0,7.35); cam(c,(.95-1.0*u,-4.3+1.0*u,1.45),(-.05-.3*u,-1.2,1.15+.05*u),38+4*u)
    def leto(t,T):
        """ему семнадцать, и она танцует"""
        world((.07,.09,.22),.9); f=math.exp(-t*5); b=T*1.2
        for o,x,y,p in sv: o.location=(x+.2*math.sin(T*1.3+p*9),y,.5+1.4*p+.15*math.sin(T*2+p*20)); s=.4+.8*max(0,math.sin(T*3+p*12)); o.scale=(s,s,s)
        igr(m17,G2,t,T,at=(-.6,-.75,0),yaw=.3,hyaw=.45,hpitch=.05,nod=abs(math.sin(math.pi*b))); m17.face(1.05,(.7,.1),.7,smile=True); a=t*2.2; z=abs(math.sin(math.pi*b)); s=math.sin(math.pi*b)
        dev.pose(at=(.75+.12*math.sin(a),-.7+.1*math.cos(a),.05*z),yaw=-.3-a*1.42,hL=(.42,-.08,1.35+.18*s),hR=(-.42,-.08,1.35-.18*s),eL=(.4,.2,-1),eR=(-.4,.2,-1),fL=(.11,-.06,.075+.12*max(0,s)),fR=(-.11,.06,.075+.12*max(0,-s)),side=.09*s); dev.face(1,(0,0),.8,smile=True); q=1.18+.1*z; dev.sk.matrix_world=dev.sk.matrix_world@Matrix.Diagonal((q,q,.97,1)); cam(c,(.2-.1*t,-5.2+.18*t,1.5),(.1,-.7,1.12),38)
    def snova(t,T):
        """последний аккорд: он старый, а она напротив"""
        k_,m=hc[0]; show(A,k_,Old); f=math.exp(-t*4); world(CO[0],.4+1.2*f); wb.inputs['Base Color'].default_value=(*[mix(a,b_,.35) for a,b_ in zip(CW[0],CW[3])],1); we.inputs['Emission Color'].default_value=(1,.62,.35,1); key.data.energy=200+300*f; chas(2.0+t*.1)
        u=ramp(t,.9,1.6); v=ramp(t,1.7,2.5); igr(m,G,t,T,strum=.8-1.6*ramp(t,.05,.25),nod=0,side=0,plat=.1,hyaw=.1+.75*u,hpitch=.2-.16*u); G.set(plat=.1,head=10,red=10,strg=[max(0,1-t*.45)]*6); m.face(.09 if t<.85 else 1.05,(.5*u,.1),.6,smile=True)
        ona.pose(at=(.72,-1.5,0),yaw=-.62,pelvis=(0,-.02,.55),hL=(.1,-.32,.72+.22*v),hR=(-.1+.0*v,-.32,.72+.22*v),fL=(.1,-.42,.075),fR=(-.1,-.42,.075),hyaw=-.35,hpitch=.03,hroll=.12*v); ona.face(1.0 if not 2.3<t<2.42 else .1,(-.3,.1),.6,smile=True); cam(c,(.0+.03*t,-4.75+.3*ramp(t,0,3.6),1.42),(.04,-1.3,1.08),40)
    return [(0,7.35,(A,),dom),(7.35,10.35,(L,),leto),(10.35,12.1,'ins',('e2ae88','f3efe4','left',42.437)),(12.1,15.7,(A,),snova)]
SUB=[(.5,2.6,'Он помнил эту мелодию.')]
SLOGAN='Вернись туда |за три минуты.'
