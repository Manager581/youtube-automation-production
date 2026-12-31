"""drift of the street shots and the bob of the typing hands, as numbers: original's motion minus what our clip already does -> day.json (mkpath.py puts it in camera_path.json)"""
import json, numpy as np
import os; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; S=HERE+'../../../assets/gtr_remake/measured/'; L=lambda w,r,a: np.array(json.load(open(f'{S}dr_{w}_{r}_{a}.json')),float)
W,H=1080,1920
def mat(dx,dy,rot,z): r=np.radians(rot); c,s=np.cos(r)*z,np.sin(r)*z; X,Y=W/2,H/2; return np.array([[c,-s,X+dx*W-c*X+s*Y],[s,c,Y+dy*H-s*X-c*Y],[0,0,1]])
def par(M): z=np.hypot(M[0,0],M[1,0]); q=M@[W/2,H/2,1]; return [(q[0]-W/2)/W,(q[1]-H/2)/H,np.degrees(np.arctan2(M[1,0],M[0,0])),z]
def sm(a,n): k=np.hanning(n+2)[1:-1]; k/=k.sum(); p=np.pad(a,((n//2,n//2),(0,0)),'edge'); return np.stack([np.convolve(p[:,i],k,'valid') for i in range(a.shape[1])],1)
out={'street':{}}
for key,a,b in (('a',0,36),('b',37,101)):
    R,O=(L(w,'all',a)[:,1:5] for w in('ref','our')); C=np.array([par(mat(*r)@np.linalg.inv(mat(*o))) for r,o in zip(R,O)]); C=sm(C,5)
    while len(C)<b-a+1: C=np.vstack([C,C[-1]])
    # smallest extra zoom and the shift that keep the picture inside the frame all the way (the shots already have 4.5 and 10 percent to spare)
    spare={'a':1.045,'b':1.10}[key]; best=None
    for z in np.arange(1.0,1.30,.005):
        for sx in sorted(np.linspace(-.12,.12,49),key=abs):
            for sy in sorted(np.linspace(-.12,.12,49),key=abs) if key=='b' else (0.,-.006,-.004):
                B=mat(sx,sy,0,z*spare/1.004); ok=True
                for i,c in list(enumerate(C))[::4]:
                    I=np.linalg.inv(mat(*c)@B@mat(0,np.interp(a+i,[37,50,60,70,80,101],[-.012,0,.016,.030,.037,.040]) if key=='b' else .004,0,1)); q=(I@np.array([[0,W,0,W],[0,0,H,H],[1,1,1,1.]]))[:2]
                    if q[0].min()<0 or q[0].max()>W or q[1].min()<0 or q[1].max()>H: ok=False; break
                if ok: best=(z,sx,sy); break
            if best: break
        if best: break
    print(key,'extra zoom, shift:',best,'last:',np.round(C[-1],4)); out['street'][key]=dict(first=a,base=[round(float(v),4) for v in best],path=np.round(C,5).tolist())
ty={}
for h,r in (('L','lhand'),('R','rhand')):
    ty[h]={}
    for a,b in ((180,213),(318,355)):
        R,O=(L(w,r,a)[:,1:4]*[W,H,1] for w in('ref','our')); D=R-O; D[0]=D[1]; n=len(D); base=np.stack([np.convolve(np.pad(D[:,i],8,'reflect'),np.ones(17)/17,'valid') for i in range(3)],1); d=np.clip(D-base,[-34,-32,-2.2],[34,32,2.2]); d=sm(d,3); e=np.clip(np.minimum(np.arange(n),np.arange(n)[::-1])/3.,0,1)[:,None]; d=d*e
        for i in range(n): ty[h][str(a+i)]=[round(float(d[i,0]/W),5),round(float(d[i,1]/H),5),round(float(d[i,2]),3)]
        print(h,a,'size of the bob (px, px, degrees):',np.round(d.std(0),1),'largest',np.round(np.abs(d).max(0),1))
out['typing']=ty; json.dump(out,open(S+'day.json','w'))
