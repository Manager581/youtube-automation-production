"""measures the original's light, frame by frame (numbers only): 8 bands of brightness, and for flash frames 9 levels per colour; also how soft each frame is, along and across."""
import cv2, numpy as np, json, sys
import os; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; OUT=HERE+'../../../output/gtr_remake/'; REF=OUT+'reference/ref.mp4'; S=HERE+'../../../assets/gtr_remake/measured/'; P=(1,5,15,30,50,70,85,95,99); v=cv2.VideoCapture(sys.argv[1] if len(sys.argv)>1 else REF); a=int(sys.argv[3]) if len(sys.argv)>3 else 0; v.set(1,a); f=a; o={}
while True:
    ok,x=v.read()
    if not ok: break
    s=cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA).astype(np.float32); l=s.mean(2); g=cv2.cvtColor(cv2.resize(x,(540,960),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32); sd=g.std()+1; gx,gy=np.abs(np.diff(g,axis=1)).mean()/sd,np.abs(np.diff(g,axis=0)).mean()/sd
    o[f]=dict(b=[round(float(t),1) for t in l.reshape(8,60,270).mean((1,2))],q=[[round(float(t),1) for t in np.percentile(s[...,c],P)] for c in range(3)],gx=round(float(gx),4),gy=round(float(gy),4)); f+=1
json.dump(o,open(S+(sys.argv[2] if len(sys.argv)>2 else 'lv_ref.json'),'w')); print(len(o))
