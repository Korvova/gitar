import csv
from pathlib import Path
p=Path(__file__).parent
rows=[]
start=9
for note,d in zip("EEFGGFEDCCDEEDD",[8]*12+[12,4,16]):
 string,fret={'C':(2,1),'D':(2,3),'E':(1,0),'F':(1,1),'G':(1,3)}[note]
 rows.append((start,(start-1)/16,d/16,note+'4',string,fret,fret,'a' if string==1 else 'm'))
 start+=d
with (p/'notes.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['frame','sec','duration','note','string','fret','left','right']);w.writerows(rows)
