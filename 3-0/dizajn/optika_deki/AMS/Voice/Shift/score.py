import csv
from pathlib import Path
p=Path(__file__).parent
bars=[
 (1,[(5,0),(3,2),(2,1),(1,0),(1,3),(2,1),(3,2),(1,0)]),
 (5,[(4,0),(3,7),(2,6),(1,5),(1,8),(1,5),(2,6),(1,0)]),
 (8,[(5,0),(3,9),(2,10),(1,8),(1,10),(2,10),(3,9),(1,0)]),
 (5,[(6,0),(3,7),(2,5),(1,7),(1,8),(1,7),(2,5),(6,0)]),
 (1,[(5,0),(3,2),(2,1),(1,0),(3,2)])]
f=9
with (p/'notes.csv').open('w',newline='') as out:
 w=csv.writer(out);w.writerow(['frame','sec','duration','note','string','fret','left','right','position'])
 for pos,bar in bars:
  for n,l in bar:
   m=[0,64,59,55,50,45,40][n]+l
   name='C C# D D# E F F# G G# A A# B'.split()[m%12]+str(m//12-1)
   finger=l-pos+1 if l else 0
   assert 0<=finger<=4
   dur=19 if f==189 else 5
   w.writerow([f,(f-1)/16,dur/16,name,n,l,finger,'-amippp'[n],pos]);f+=dur
