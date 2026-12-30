"""Phrase and line timings for an ElevenLabs narration. Speech segments come from silence detection; script phrases
(split at … — । ! ?) are matched to runs of segments in order by dynamic programming on expected length.
python3 align.py r1   (reads el/r1.mp3 + scripts.json; writes timing.json and r1/voice.wav)"""
import sys, json, re, subprocess, os
R=sys.argv[1]; src=f"el/{R}.mp3"; os.makedirs(R,exist_ok=True)
subprocess.run(["ffmpeg","-v","error","-y","-i",src,"-ac","1","-ar","48000",f"{R}/voice.wav"],check=True)
dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",src],capture_output=True,text=True).stdout)
log=subprocess.run(["ffmpeg","-hide_banner","-i",src,"-af","silencedetect=n=-38dB:d=0.15","-f","null","-"],capture_output=True,text=True).stderr
ss=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",log)]; se=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",log)]
sp=[]; t=0
for a,b in zip(ss,se+[dur]*(len(ss)-len(se))):
    if a>t+.2: sp.append((t,a))
    elif sp and a>t: sp[-1]=(sp[-1][0],a)
    t=b
if t<dur-.06: sp.append((t,dur))
lines=json.load(open("scripts.json"))[R]
ph=[]  # (line index, text)
for li,l in enumerate(lines):
    for p in re.findall(r"[^…—।!?]+[…—।!?]*",l):
        if re.sub(r"[\s'…—।!?,]","",p): ph.append([li,p.strip()])
cl=lambda s:len(re.sub(r"[\s'…—।!?,]","",s))
while len(ph)>len(sp):   # merge the shortest phrase into a neighbour in the same line
    i=min((i for i in range(len(ph)-1) if ph[i][0]==ph[i+1][0]),key=lambda i:cl(ph[i][1])+cl(ph[i+1][1]))
    ph[i]=[ph[i][0],ph[i][1]+" "+ph[i+1][1]]; del ph[i+1]
n,P=len(sp),len(ph); k=sum(b-a for a,b in sp)/sum(cl(p[1]) for p in ph)
INF=1e18; D=[[INF]*(n+1) for _ in range(P+1)]; B=[[None]*(n+1) for _ in range(P+1)]; D[0][0]=0
for p in range(1,P+1):
    for q in range(max(0,p-3),p):            # phrases q..p-1 spoken in one run of segments
        e=k*sum(cl(ph[x][1]) for x in range(q,p))
        for j in range(1,n+1):
            for i in range(max(0,j-4),j):    # segments i..j-1
                if D[q][i]>=INF: continue
                d=sum(sp[x][1]-sp[x][0] for x in range(i,j))
                c=D[q][i]+(d-e)**2/(e+.3)+.35*(p-q-1)+.25*(j-i-1)+(4 if d<.35 else 0)
                if c<D[p][j]: D[p][j]=c; B[p][j]=(q,i)
p,j=P,n; grp=[None]*P
while p>0:
    q,i=B[p][j]; segs=sp[i:j]; tot=sum(cl(ph[x][1]) for x in range(q,p)); spt=sum(b-a for a,b in segs)
    def at(f):
        need=f*spt
        for a_,b_ in segs:
            if need<=b_-a_+1e-9: return a_+need
            need-=b_-a_
        return segs[-1][1]
    c=0
    for x in range(q,p):
        t0=at(c/tot); c+=cl(ph[x][1]); grp[x]=(t0,at(c/tot))
    p,j=q,i
phr=[[round(a,3),round(b,3),ph[q][0],ph[q][1]] for q,(a,b) in enumerate(grp)]
out=[[min(x[0] for x in phr if x[2]==li),max(x[1] for x in phr if x[2]==li)] for li in range(len(lines))]
tj=json.load(open("timing.json")); tj[R]={"lines":out,"phr":phr,"end":round(out[-1][1]+.25,3)}; json.dump(tj,open("timing.json","w"),ensure_ascii=False,indent=1)
print(R,len(sp),"segs",P,"phrases"); [print(" ",x) for x in phr]
