"""cam4.py SHOT [ref|our|file]: like cam3, but the scenery is one smooth function of height: up/down move, sideways move, widening and lean per row. Car: x', y' polynomials."""
import cv2, numpy as np, sys, json, re
import os; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; OUT=HERE+'../../../output/gtr_remake/'; REF=OUT+'reference/ref.mp4'; S=HERE+'../../../assets/gtr_remake/measured/'; W,H=540,960; src=open(HERE+'cam3.py').read(); exec(src[src.index('FR=['):src.index("key=int")])
key=int(sys.argv[1]); a,b,c,poly,hz=T[key]; who=sys.argv[2] if len(sys.argv)>2 else 'ref'; vid=REF if who=='ref' else OUT+'R34_reel_rebuilt_sound.mp4' if who=='our' else who
v=cv2.VideoCapture(vid); v.set(1,a); G={}
for f in range(a,b+1):
    ok,x=v.read(); g=cv2.cvtColor(cv2.resize(x,(W,H),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32); m=cv2.GaussianBlur(g,(0,0),24); d=np.sqrt(cv2.GaussianBlur((g-m)**2,(0,0),24)+12); G[f]=np.clip((g-m)/d*40+128,0,255).astype(np.uint8)
M=np.zeros((H,W),np.uint8); cv2.fillPoly(M,[np.int32(np.array(poly)*[W,H])],255); car=cv2.erode(M,np.ones((7,7),np.uint8)) if key!=697 else M; E=255-cv2.dilate(M,np.ones((23,23),np.uint8))
if key==637: car[int(.33*H):int(.62*H),int(.30*W):int(.68*W)]=0
if key==801: car[int(.40*H):int(.52*H),int(.40*W):int(.60*W)]=0
def pts(m,st=45,n=8):
    P=[]
    for y in range(0,H,st):
        for x in range(0,W,st):
            q=cv2.goodFeaturesToTrack(G[c][y:y+st,x:x+st],n,.03,5,mask=m[y:y+st,x:x+st])
            if q is not None: P+=[(px+x,py+y) for px,py in q[:,0]]
    return np.float32(P).reshape(-1,2)
wh=np.array([W,H],float); KN=np.array([-.05,.05,.12,.20,.27,.33,.39,.45,.50,.55,.60,.66,.73,.81,.90,1.0]); n=len(KN)
def Bc(p,k=5): return np.c_[np.ones(len(p)),p[:,0]-.5,p[:,1]-.5,(p[:,1]-.5)**2,(p[:,0]-.5)*(p[:,1]-.5)][:,:k]
def rows(y): y=np.clip(y,KN[0],KN[-1]-1e-6); i=np.clip(np.searchsorted(KN,y,side='right')-1,0,n-2); t=(y-KN[i])/(KN[i+1]-KN[i]); A=np.zeros((len(y),n)); r=np.arange(len(y)); A[r,i]=1-t; A[r,i+1]=t; return A
D2=np.zeros((n-2,n))
for i in range(n-2): h0,h1=KN[i+1]-KN[i],KN[i+2]-KN[i+1]; D2[i,i]=1/h0; D2[i,i+1]=-1/h0-1/h1; D2[i,i+2]=1/h1
D1=np.diff(np.eye(n),axis=0)/np.diff(KN)[:,None]; D2/=20; D1/=20; Z_=np.zeros((n,n)); R2=D2.T@D2; R1=D1.T@D1
def Be(p): A=rows(p[:,1]); return np.hstack([A,A*(p[:,0:1]-.5)])
RE_=np.block([[R2*.6,Z_],[Z_,R2*1.5+R1*3+np.eye(n)*2e-4]])      # rows keep their own height, widening and lean change slowly
def solve(A,d,reg,s=.004):
    w=np.ones(len(A))
    for _ in range(12): z=np.linalg.solve(A.T@(A*w[:,None])+reg*len(A)/600+1e-9*np.eye(A.shape[1]),A.T@(d*w[:,None])); r=np.hypot(*((A@z-d)*[W/H,1]).T); w=1/(1+(r/s)**2)
    return z,float((w>.3).mean())
lk=dict(winSize=(35,35),maxLevel=4,criteria=(3,40,.01),flags=cv2.OPTFLOW_USE_INITIAL_FLOW)
def layer(m,kind,need=30):
    P0=pts(m); dim=5 if kind=='car' else 2*n; BB=Bc if kind=='car' else Be; reg=np.diag([0,0,0,1.,1.])*1.2 if kind=='car' else RE_
    if len(P0)<need: return None
    R={c:(np.zeros((dim,2)),len(P0),1.)}; p0=P0/wh
    for dr in (1,-1):
        cur=P0.copy(); ok=np.ones(len(P0),bool); f=c; z2=z1=z0=np.zeros((dim,2)); live=True
        while a<=f+dr<=b:
            g=f+dr; A=BB(p0); v1,v0=z1-z0,z0-z2; r=np.clip(np.sqrt(((A@v1)**2).mean())/max(1e-5,np.sqrt(((A@v0)**2).mean())),1.0,1.6)
            if live:
                gs=(cur+(A@(v1*min(r,1.3)))*wh).astype(np.float32); nx,s,_=cv2.calcOpticalFlowPyrLK(G[f],G[g],cur[:,None],gs[:,None].copy(),**lk); bk,s2,_=cv2.calcOpticalFlowPyrLK(G[g],G[f],nx,cur[:,None].copy(),**lk); e=np.hypot(*(bk[:,0]-cur).T); ok=ok&(s[:,0]>0)&(s2[:,0]>0)&(e<1.5)&(nx[:,0,1]>1)&(nx[:,0,1]<H-2)&(nx[:,0,0]>1)&(nx[:,0,0]<W-2); cur=nx[:,0]
            if live and ok.sum()>=need: z,q=solve(A[ok],cur[ok]/wh-p0[ok],reg)
            else: live=False; z,q=z1+v1*r,-1.
            R[g]=(z,int(ok.sum()),q); z2,z0,z1=z0,z1,z; f=g
    return R
L={'car':layer(car,'car')}
if key!=697: L['env']=layer(E,'env')
cy=[min(p[1] for p in poly)+.02,np.mean([p[1] for p in poly]),max(p[1] for p in poly)-.03]; cx=np.mean([p[0] for p in poly]); ry=[.08,.20,.30,.45,.60,.68,.78,.90]
print(key,'calm',c,{k:v[c][1] for k,v in L.items() if v})
for f in range(a,b+1):
    z,m,q=L['car'][f]; p=np.array([(cx,y) for y in cy]); d=Bc(p)@z; s=f"{f} | car w{1+z[1,0]+z[4,0]*(cy[1]-.5):5.2f} lean{z[1,1]*H/W*57.3:+4.0f} x{d[1,0]*1000:+5.0f} y"+'/'.join(f'{t*1000:+4.0f}' for t in d[:,1])+f" [{m}{'' if q>=0 else '*'}]"
    if L.get('env'): z,m,q=L['env'][f]; A=rows(np.array(ry)); s+=' | scenery up/down '+' '.join(f'{t*1000:+4.0f}' for t in A@z[:n,1])+'  side '+' '.join(f'{t*1000:+4.0f}' for t in (A@z[:n,0])[[1,4,6]])+'  widen '+' '.join(f'{1+t:4.2f}' for t in (A@z[n:,0])[[1,4,6]])+f" [{m}{'' if q>=0 else '*'}]"
    print(s)
json.dump({'first':a,'last':b,'calm':c,'knots':KN.tolist(),'car':{str(f):[np.round(L['car'][f][0],5).tolist(),L['car'][f][1],round(L['car'][f][2],2)] for f in range(a,b+1)},'env':{str(f):[np.round(L['env'][f][0],5).tolist(),L['env'][f][1],round(L['env'][f][2],2)] for f in range(a,b+1)} if L.get('env') else None},open(S+f'c4_{who if who in ("ref","our") else "new"}_{key}.json','w'))
