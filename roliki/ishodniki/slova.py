import sys,glob; from faster_whisper import WhisperModel
W=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=3)
for p in sys.argv[1:]: s,_=W.transcribe(p,language='ru',beam_size=2); print(p[-28:],'|',' '.join(f'[{q.start:.1f}] {q.text.strip()}' for q in s))
