import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H=2160,3840
im=cv2.imread("/home/claude/b3d/cover4k_raw.png").astype(np.float32)
hi=np.clip(im-200,0,255); bl=cv2.GaussianBlur(hi,(0,0),28)+cv2.GaussianBlur(hi,(0,0),8); im=im+.9*bl
lum=im.mean(2,keepdims=True)/255; im=(im-14)*1.18
im=im*(1-.25*(1-lum))+np.array([18,8,-6])*(1-lum)
hsv=cv2.cvtColor(np.clip(im,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV).astype(np.float32); hsv[...,1]*=1.22
im=cv2.cvtColor(np.clip(hsv,0,255).astype(np.uint8),cv2.COLOR_HSV2BGR).astype(np.float32)
rng=np.random.default_rng(7); rain=np.zeros((H,W),np.float32)
for _ in range(650):
    z=rng.uniform(.15,1)**1.5; x=rng.uniform(-200,W); y=rng.uniform(-300,H); L=50+240*z; dx=L*.12
    cv2.line(rain,(int(x),int(y)),(int(x+dx),int(y+L)),float(.2+.8*z),max(1,int(1+3*z)),cv2.LINE_AA)
rain=cv2.GaussianBlur(rain,(0,0),1.4); im=im+rain[...,None]*np.array([190,200,205])*.38
yy,xx=np.mgrid[0:H,0:W]; r=np.sqrt(((xx-W/2)/(W*.62))**2+((yy-H*.42)/(H*.62))**2); v=np.clip(1.15-.75*r**2,.25,1)
y=np.linspace(0,1,H)[:,None]; v=v*np.clip(1-1.5*np.maximum(0,(y-.6)/.4)**1.2,.15,1)*np.clip(.5+y/.2,0,1)
im=np.clip(im*v[...,None],0,255).astype(np.uint8)
pil=Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)); d=ImageDraw.Draw(pil)
DV="/home/claude/horror-short-media/fonts/HindDeva-Bold.ttf"; LT="/home/claude/horror-short-media/fonts/HindLatin-Bold.ttf"
def runs(t):
    out=[]
    for ch in t:
        dev='\u0900'<=ch<='\u097F' or (ch==' ' and out and out[-1][0])
        if out and out[-1][0]==dev: out[-1][1]+=ch
        else: out.append([dev,ch])
    return out
def mtext(y,t,s,fill,stroke,draw=True,maxw=None):
    while True:
        fd=ImageFont.truetype(DV,s,layout_engine=ImageFont.Layout.RAQM); fl=ImageFont.truetype(LT,s,layout_engine=ImageFont.Layout.RAQM)
        rs=[(fd if dv else fl,txt) for dv,txt in runs(t)]; w=sum(d.textlength(txt,font=f) for f,txt in rs)
        if not maxw or w<=maxw: break
        s-=6
    x=(W-w)/2
    if draw:
        for f,txt in rs: d.text((x,y),txt,font=f,fill=fill,stroke_width=stroke,stroke_fill=(0,0,0)); x+=d.textlength(txt,font=f)
    return w
w=mtext(0,"भाग 1",140,"white",0,draw=False); x=(W-w)/2
d.rounded_rectangle((x-74,2290,x+w+74,2290+206),42,fill=(200,14,20)); mtext(2286,"भाग 1",140,"white",0)
mtext(2570,"अकेली हो ना?",400,(255,214,40),24,maxw=1960)
mtext(3060,"पिज़्ज़ा डिलीवरी वाला…",144,(255,255,255),12)
pil.save("/mnt/user-data/outputs/pizza_reel_cover_part1_4k.jpg",quality=95)
pil.resize((360,640)).save("c4s.jpg")
