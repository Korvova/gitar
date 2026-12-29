import glob,re,sys,json,difflib,numpy as np,soundfile as sf
from faster_whisper import WhisperModel
T=[l.strip() for l in open(sys.argv[1],encoding='utf-8') if l.strip()]; a,b=int(sys.argv[2]),int(sys.argv[3])
W=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=3); nm=lambda s:re.sub('[^а-я0-9 ]','',s.lower().replace('ё','е').replace('-',' ')).strip()
for i in range(a,b+1):
    R=[]
    for p in sorted(glob.glob(f'golos/vse/{i:02d}_*.wav')):
        x,s=sf.read(p); sg,_=W.transcribe(p,language='ru',beam_size=1); sg=list(sg); t=' '.join(q.text for q in sg); lp=np.mean([q.avg_logprob for q in sg]) if sg else -9
        R.append((round(difflib.SequenceMatcher(None,nm(t).replace(' ',''),nm(T[i-1]).replace(' ','')).ratio()+.15*lp,3),p[-6:-4],round(len(x)/s,2),t.strip()))
    md=np.median([r[2] for r in R]); R.sort(key=lambda r:-(r[0]-.1*abs(r[2]-md)/md)); print(i,T[i-1]); [print('   ',*r) for r in R[:4]]; json.dump(R,open(f'golos/v{i:02d}.json','w',encoding='utf-8'),ensure_ascii=False)
