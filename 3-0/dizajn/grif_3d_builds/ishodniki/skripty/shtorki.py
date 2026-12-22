# 22.12: чтобы не было видно нутра: шторки между досками и боковины с глухой наружной стенкой
import os; os.chdir(os.path.dirname(os.path.abspath(__file__))+"/conv")
s_=open("../dekab.py",encoding="utf-8").read(); exec(s_[s_.index("from build123d"):s_.index("XF=5.75")])
def I(n): return import_step(n+".step")
osn=I("osn7")+kub(-8.7,1.65,45.9,46.9,.5,16.7); out("osn8",osn.clean())
Z0,ZS,Z1=16.1,16.78,17.2
def sht(i):
    p=kub(-24.3,24.3,2.75,7.8,Z0,Z1)
    for a,b,c,d in((1.3,4.2,6.8,9),(-11.5,-8.2,6.2,9)): p-=kub(a,b,c,d,0,30)
    p-=kub(-8.75,1.7,3.84,4.96,0,ZS); p-=kub(-4.8,-2.2,2,4,0,ZS)          # стенка держателя кнопки
    for a,b in((14.5,25),(-25,-14.5)): p-=kub(a,b,2.9,6.15,0,ZS)
    for a,b in((21.2,25),(-25,-21.2)): p-=kub(a,b,7.58,9,0,30)     # концы досок качаются рядом
    if i==3: p-=kub(-24.5,-16.3,2,8,0,ZS)
    for a,b in((-8.4,-5.2),(-1.8,1.4)):
        for c,d in((3.0,3.84),(4.96,5.7)): p+=kub(a,b,c,d,14.05,Z0+.3)
    return p.clean()
out("shtorka_1",sht(0)); out("shtorka_4",sht(3))
H9=.9
for n,sg,scr in(("bok5l",-1,((-5.6,6.5),(8.75,4),(22.4,6.5),(36.75,4))),("bok5p",1,((5.25,4),(19.6,6.5),(33.25,4),(47.6,6.5)))):
    b=I(n); x=lambda a,c: sorted((sg*a,sg*c))
    a,c=x(26,26+H9); sk=kub(a,c,-6.4,48.4,1,20.8); sk=chamfer([e for e in sk.edges() if abs(abs(e.center().X)-26-H9)<.01],.5)
    a,c=x(24,26.15)
    for i in range(4):
        y=14*i; sk-=kub(a,c,y-3.1,y+3.1,6.3,17.9); sk-=cx(1.85,y-4.6,17.75,a,c); 
        a2,c2=x(25,26.1); sk-=kub(a2,c2,y+2.3,y+7.3,16.9,22)
    r=b+sk
    for y,z in scr: r-=cx(2.05,y,z,sg*25.94,sg*28); r-=cx(1.25,y,z,sg*24,sg*28)
    out(n.replace("5","6"),r.clean())
