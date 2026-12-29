from lib import *
def build(c):
    A=coll('f'); G=Guitar(); box((30,30,.02),mat('030304',.45),(0,0,-.34)); light('AREA',(-2.0,-2.2,2.2),(0,0,0),70,.7,(.8,.9,1)); light('AREA',(2.4,-.6,1.2),(0,0,0),70,.5,(1,.75,.5)); light('AREA',(0,1.2,1.9),(0,0,.0),26,.6,(.6,.75,1))
    def go(t,T):
        world((.02,.022,.03),.6); a=-.5+.16*t; R=Matrix(((0,-1,0),(0,0,-1),(1,0,0))).to_4x4()
        G.at(Matrix.Translation((0,0,.0))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(-.12,4,'Y')@R@Matrix.Translation((0,-.45,0)))
        e=1 if (.35<t<.5 or t>.62) else .05; G.set(head=24*e,red=16*e,plat=.05+.17*ramp(t,1.0,1.5)-.12*ramp(t,2.3,2.7),strg=[ramp(t,.7+.07*k,.8+.07*k)*(.5+.5*math.sin(t*9+k)) for k in range(6)],lit=[max(0,math.sin(t*9+k)) for k in range(4)])
        cam(c,(0,-1.75+.04*t,.32),(0,0,-.13),40)
    return [(0,4.2,(A,),go)]
SUB=[];SLOGAN=''
