# mux.py <L> <out.mp4> : voiceover + scene videos -> MP4 with captions and chapters, plus .srt, .vtt and .chapters.txt
# Captions and chapters come from captions.py (rules and sources: references/learning-design.md, section 5).
import json,numpy as np,soundfile as sf,subprocess,sys,os
from captions import beat_cues,close_gaps,srt,vtt,chapters,ffmetadata,youtube_chapters,MAX_CHARS
L,OUT=sys.argv[1],sys.argv[2]; BASE=OUT[:-4]; CH=int(os.environ.get('CAPTION_CHARS',MAX_CHARS))
beats=json.load(open(f'{L}/beats.json')); SC=list(dict.fromkeys(r[0] for r in beats)); TXT={r[1]:r[2] for r in beats}
parts=[]; cues=[]; starts=[]; t0=0
for s in SC:
    info=json.load(open(f'{L}/timing/{s}.json')); n=int(np.ceil(info['dur']*30))/30; starts.append((s,t0))
    sr=24000; buf=np.zeros(int(round(n*sr)),dtype=np.float32)
    for b,v in info['beats'].items():
        a,_=sf.read(f'{L}/audio/{b}.wav',dtype='float32'); i=int(v['s']*sr); buf[i:i+len(a)]+=a[:len(buf)-i]
        cues+=beat_cues(TXT[b],t0+v['s'],v['d'],CH)
    parts.append(buf); t0+=n
sf.write(f'{L}/vo.wav',np.concatenate(parts),24000)
cues=close_gaps(cues)
open(BASE+'.srt','w',encoding='utf-8').write(srt(cues)); open(BASE+'.vtt','w',encoding='utf-8').write(vtt(cues))
titles=json.load(open(f'{L}/chapters.json')) if os.path.exists(f'{L}/chapters.json') else {}   # written by extract.js
chs=chapters(starts,t0,titles); open(f'{L}/chapters.ffmeta','w',encoding='utf-8').write(ffmetadata(chs))
yt,warn=youtube_chapters(chs); open(BASE+'.chapters.txt','w',encoding='utf-8').write(yt); [print(w) for w in warn]
open(f'{L}/list.txt','w').write(''.join(f"file 'parts/{s}.mp4'\n" for s in SC))
subprocess.run(f'ffmpeg -y -v error -f concat -safe 0 -i {L}/list.txt -c copy {L}/video_only.mp4',shell=True,check=True)
subprocess.run(['ffmpeg','-y','-v','error','-i',f'{L}/video_only.mp4','-i',f'{L}/vo.wav','-i',BASE+'.srt','-i',f'{L}/chapters.ffmeta','-map','0:v','-map','1:a','-map','2','-map_chapters','3','-c:v','copy','-c:a','aac','-b:a','160k','-af','loudnorm=I=-16:TP=-1.5','-c:s','mov_text','-metadata:s:s:0','language=eng','-shortest',OUT],check=True)
print('OK',OUT,len(cues),'captions',len(chs),'chapters')
