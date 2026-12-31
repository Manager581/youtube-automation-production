# the whole film beside the original: pairs (original above, ours below), 12 per line, 3 lines a sheet
import subprocess, sys, numpy as np, cv2
import os; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; OUT=HERE+'../../../output/gtr_remake/'; REF=OUT+'reference/ref.mp4'; S=HERE+'../../../assets/gtr_remake/measured/'; F=sys.argv[1]; tag=sys.argv[2]; fr=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else None; W,H=160,284
def dec(p): b=subprocess.run(['ffmpeg','-v','error','-threads','2','-i',p,'-vf',f'scale={W}:{H}:flags=area','-pix_fmt','bgr24','-f','rawvideo','-'],capture_output=True).stdout; return np.frombuffer(b,np.uint8).reshape(-1,H,W,3)
import concurrent.futures as c
with c.ThreadPoolExecutor(2) as x: a,b=x.map(dec,(REF,F))
if fr is None:
    fr=list(range(0,484,7))+list(range(485,868,4))
n=36
for k in range(0,len(fr),n):
    q=fr[k:k+n]; L=[]
    for i in range(0,len(q),12):
        z=q[i:i+12]
        for v in (a,b):
            r=[]
            for f in z: y=v[f].copy(); cv2.putText(y,str(f),(4,16),0,.48,(0,255,255),1,cv2.LINE_AA); r.append(y)
            r+= [np.zeros((H,W,3),np.uint8)]*(12-len(r)); L.append(np.hstack(r))
        L.append(np.full((8,W*12,3),(0,200,255),np.uint8))
    cv2.imwrite(f'{OUT}reference/{tag}{k//n}.jpg',np.vstack(L),[1,90])
print(len(fr),'frames',(len(fr)+n-1)//n,'sheets')
