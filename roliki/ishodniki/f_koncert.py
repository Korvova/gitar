from lib import *
B8=1.5      # такт 6/8
def build(c):
    # зал: герой в толпе, сцена далеко за спиной зрителей (камера смотрит на лица)
    A=coll('zal'); box((60,60,.02),mat('0a0b12',.7),(0,0,-.01)); cr=Crowd(-9,9,.9,9,n=260,seed=12,col=('1b1c2b','23233a','2a1f33')); 
    for x in(-6,-3.5,-1,1.5,4,6.5):
        box((.9,.1,.45),mat('fff1d0',.5,5),(x,11.5,4.3+.25*math.sin(x)))
    light('AREA',(0,9,6),(0,2,1),1500,8,(.35,.45,1)); light('AREA',(-3,-5,3.4),(0,0,1.2),190,2,(.6,.7,1)); col=light('AREA',(3,-4,3),(0,0,1.2),110,1.5,(1,.45,.4))
    sp=light('SPOT',(.3,-3.0,7.5),(0,0,1.0),0,1,(1,.95,.82),.32,.25)
    bm=bpy.data.materials.new('luch'); bm.use_nodes=True; nt=bm.node_tree; nt.nodes.clear(); o_=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); e.inputs[0].default_value=(1,.93,.75,1); mx.inputs[0].default_value=.0
    nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o_.inputs[0]); bm.surface_render_method='BLENDED'
    beam=obj(rev([(.05,0),(1.25,8)],36,cap=False),bm); beam.visible_shadow=False; beam.matrix_world=frame(V((-.3,3.0,-7.5)),V((1,0,0)),V((.3,-3.0,7.5)))
    # соседи
    NB=[]; sp_=[(-1.0,.35,'d9a07c','394b6b','2a1d15','messy',False),(1.02,.3,'c98f66','6b3a3a','1d1512','curls',True),(-1.85,-.1,'e2b08e','4a5a3a','8a5a34','long',True),(1.9,-.1,'e0ac84','5a4a7a','3a2a20','messy',False),(-.5,1.0,'e2ae88','7a4a2a','b5532a','braid',True),(.55,1.05,'c98f66','2f5a5a','1b1512','messy',False)]
    for x,y,sk,tp,h,st,fm in sp_: NB.append((Man(skin=sk,top=tp,bottom='22242e',hair=h,style=st,fem=fm,h=.97+.03*math.sin(x*9)),x,y))
    M=coll('geroj'); man=Man(skin='dba482',top='e0dccf',bottom='2b3a55',hair='4a2f1e',style='messy',shoes='c8402e'); ball(.055,mat('e8552e',.6),(0,-.118,.36),(1,.25,1),parent=man.P['torso'])
    G=Guitar()
    beat=lambda T: abs(math.sin(math.pi*T/.75))
    def neigh(t,T,mode):
        b=T/.75
        for i,(m,x,y) in enumerate(NB):
            z=abs(math.sin(math.pi*(b+i*.31)))
            if mode==0:   # качаются с поднятой рукой
                s=math.sin(math.pi*b*.5+i); m.pose(at=(x,y,0),side=.05*s,hR=(-.3+.1*s,-.12,1.62+.08*z),hL=(.26,-.06,.8),eR=(-1,.2,-.3),hpitch=-.05,pelvis=(0,0,.93-.02*z)); m.face(1,(0,.3),.5,(1,.4+.5*z))
            elif mode==1: # расступились и смотрят
                yaw=-math.atan2(-x,1.0)*.0; u=ramp(t,.15,.6); m.pose(at=(x*(1+.12*u),y+.05*u,0),hyaw=(1.0 if x<0 else -1.0)*u,hL=(.25,-.1,.85),hR=(-.25,-.1,.85),lean=.02); m.face(1+.5*u,((.5 if x<0 else -.5)*u,0),1.3*u,(.8,.3+1.0*u))
            else:         # несут на руках
                px=x*.62; py=(-.42 if i%2 else .42)*(1 if i<4 else 1.0)+(-.0); py=[-.22,-.22,.62,.62,.2,.2][i]; px=[-.5,.5,-.55,.55,-.75,.75][i]; q=.26 if px<0 else -.26
                m.pose(at=(px*1.0,py,0),yaw=0,pelvis=(0,0,.93-.03*z),hL=(.13+q,-.04,1.80+.03*z),hR=(-.13+q,-.04,1.80+.03*z),eL=(1,.1,-.2),eR=(-1,.1,-.2),hpitch=-.25,fL=(.11,.14*math.sin(T*7+i),.09),fR=(-.11,-.14*math.sin(T*7+i),.09)); m.face(1.05,(0,.5),.8,(1.2,.5+.6*z))
    def beamon(v): le.inputs[1].default_value=1.3*v; beam.hide_render=v<=0; sp.data.energy=4200*v
    def vozduh(t,T):
        """играет на воздухе в толпе"""
        man.tip=0; world((.05,.06,.14),.8); neigh(t,T,0); cr.bob(T,80,.07); beamon(0); G.at(Matrix.Translation((0,0,-9))); s=math.sin(T*2*math.pi/.75)
        man.pose(at=(0,-.25,0),lean=-.06+.05*beat(T),side=.05*math.sin(T*4),hL=(.50,-.26,1.47+.03*math.sin(T*5)),hR=(-.13+.02*s,-.30,1.20+.06*s),eL=(.7,.1,-1),eR=(-1,.25,-.1),hpitch=-.08+.14*beat(T),hroll=.1*math.sin(T*4)); man.face(.08,(0,0),.7,smile=True)
        cam(c,(-.35+.14*t,-3.7+.22*t,1.62),(0,0,1.32),38)
    def luch(t,T):
        man.tip=0; k=0 if t<.12 else 1; world((.05,.06,.14),.8 if not k else .45); neigh(t,T,1); cr.bob(T,80,.02); beamon(k)
        if t<.12: G.at(Matrix.Translation((0,0,-9))); man.pose(at=(0,-.25,0),hL=(.50,-.26,1.47),hR=(-.13,-.30,1.20),eL=(.7,.1,-1),eR=(-1,.25,-.1)); man.face(.08,(0,0),.7,smile=True)
        else:
            play(man,G,t,at=(0,-.25,0),strum=.8-1.6*ramp(t,.95,1.1),plat=.05,hpitch=.32 if t<.8 else .05,hyaw=.2 if t<.8 else 0); G.set(plat=.05,head=4+18*ramp(t,.3,.4),red=14,strg=[ramp(t,1.0,1.1)]*6,lit=[ramp(t,1.0,1.1)]*4); man.face(1.45 if t<.95 else 1.05,(.3,-.5) if t<.8 else (0,0),1.2,(.8,.7),smile=t>.95)
        cam(c,(0,-4.1+.25*t,1.75),(0,0,1.38),36)
    def nesut(t,T):
        """плывёт над толпой на руках"""
        world((.06,.07,.16),.9); neigh(t,T,2); cr.bob(T,80,.12); beamon(.75); beam.hide_render=True; man.tip=-1.12; s=math.sin(T*2*math.pi/.75)
        play(man,G,T,at=(0,-.64,1.56+.03*math.sin(T*4)),strum=s,plat=.06+.12*(.5+.5*math.sin(t*2.5)),fL=(.16,-.12-.05*math.sin(T*8),.12),fR=(-.16,-.2+.05*math.sin(T*8),.16),hpitch=.55,hyaw=.05)
        G.set(plat=G.plat,head=22,red=20,strg=[.4+.6*max(0,math.sin(T*12+k)) for k in range(6)],lit=[max(0,math.sin(T*11+k)) for k in range(4)]); man.face(1.1,(0,0),.9,smile=True)
        cam(c,(1.7-.3*t,-3.4+.1*t,3.0),(0,.1,1.75),38)
    S=coll('scena'); ST=Stage(hue=((1,.45,.12),(1,.12,.1),(1,.7,.25)),n=320)
    lm=ST.beam[2].data.materials[0].copy(); beam.data.materials[0]=lm; le=[n for n in lm.node_tree.nodes if n.type=='EMISSION'][0]; le.inputs[0].default_value=(1,.93,.75,1)
    sun=[]                  # солнце из ламп за спиной
    sm_=mat('ff9a3a',.5,5); d=cyl(1.35,.03,sm_,(0,3.6,2.6),n=64); d.rotation_quaternion=Quaternion((1,0,0),math.pi/2); rays=[]
    for i in range(16):
        a=i*math.pi/8; r=box((.62,.03,.11),mat('ffb85a',.5,5),(1.85*math.cos(a),3.6,2.6+1.85*math.sin(a))); r.rotation_quaternion=Quaternion((0,1,0),-a); rays.append((r,a))
    def scena(t,T):
        man.tip=0; world((.05,.03,.03),.6); b=T/.75; st=math.sin(b*2*math.pi); ST.go(T,math.exp(-(b%2)*3)*.5); up=ramp(t,0,2.6)
        d.location.z=1.2+1.6*up; q=1+.1*math.exp(-(b%1)*4)
        for r,a in rays: r.location=(1.85*q*math.cos(a+t*.25),3.6,d.location.z+1.85*q*math.sin(a+t*.25)); r.rotation_quaternion=Quaternion((0,1,0),-(a+t*.25))
        play(man,G,t,at=(0,0,1),strum=st,plat=.05+.16*(.5+.5*math.sin(t*2.2)),nod=beat(T),side=.06*math.sin(math.pi*b),twist=.12*math.sin(math.pi*b/2),fL=(.22,-.12,.075),fR=(-.22,.08,.075)); G.set(plat=G.plat,strg=[.4+.6*max(0,math.sin(T*12+k)) for k in range(6)],lit=[max(0,math.sin(T*11+k)) for k in range(4)],head=20,red=20); man.face(.08 if 1.2<t<2.2 else 1,(.1,0),.8,smile=True)
        cam(c,(-.7+.3*t,-3.2-.95*t,1.75+.17*t),(0,0,1.95+.03*t),32)
    return [(0,3.0,(A,M),vozduh),(3.0,4.5,(A,M),luch),(4.5,7.5,(A,M),nesut),(7.5,9.0,'ins6',('dba482','e0dccf')),(9.0,13.5,(S,M),scena)]
SUB=[(.5,2.5,'Он знал каждую ноту.')]
SLOGAN='Сыграй |её сам!'
