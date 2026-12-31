"""cam3.py SHOT: car, sky and ice of one shot tracked apart against its calm frame, each fitted with a smooth curve; blurred end frames are continued from the speed before them.
Saves numbers only: for each frame and layer, x' and y' as polynomials of (x, y) [1, x, y, y*y, x*y], centred on (.5, .5)."""
import cv2, numpy as np, sys, json
import os; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; OUT=HERE+'../../../output/gtr_remake/'; REF=OUT+'reference/ref.mp4'; S=HERE+'../../../assets/gtr_remake/measured/'; W,H=540,960
FR=[(.34,.335),(.66,.335),(.74,.40),(.83,.46),(.83,.60),(.17,.60),(.17,.46),(.26,.40)]; RE=[(.32,.32),(.68,.32),(.76,.38),(.83,.46),(.84,.61),(.16,.61),(.17,.46),(.24,.38)]
T={564:(564,587,575,[(.22,.27),(.80,.27),(.92,.34),(1,.36),(1,.67),(0,.67),(0,.36),(.10,.34)],.62),608:(608,616,613,[(0,0),(.18,.03),(.45,.2),(.62,.28),(.72,.5),(.70,.78),(.62,.90),(.5,1),(0,1)],.28),617:(617,626,623,[(0,.1),(.35,.07),(.62,.08),(.72,.14),(.84,.17),(.88,.3),(.85,.45),(.68,.5),(.65,.62),(.5,.67),(0,.66)],.56),
627:(627,636,632,[(.36,.2),(1,.17),(1,.62),(.15,.65),(.15,.42),(.2,.35),(.28,.3)],.56),637:(637,647,643,[(.25,.3),(.5,.27),(1,.15),(1,1),(.62,1),(.35,.65),(.28,.45)],.25),648:(648,667,658,FR,.46),668:(668,689,678,RE,.45),697:(697,715,707,[(0,0),(1,0),(1,1),(0,1)],.99),730:(730,749,739,FR,.46),776:(776,782,780,[(0,.1),(1,0),(1,.62),(.8,.68),(.2,.68),(0,.6)],.66),
783:(783,791,787,[(.05,.35),(.3,.23),(1,.17),(1,.55),(.8,.58),(.65,.6),(.3,.6),(.05,.55)],.52),792:(792,800,797,[(.2,.15),(.55,.12),(.7,.35),(.8,.5),(.9,.7),(.9,.85),(.65,.9),(.35,.88),(.28,.6),(.2,.4)],0.),801:(801,812,807,[(.13,.51),(.13,.44),(.35,.38),(.7,.37),(.95,.42),(.97,.5)],.48),813:(813,832,823,[(0,.36),(.3,.3),(.45,.29),(1,.3),(1,.7),(0,.68)],.62),833:(833,852,844,[(0,.42),(.2,.35),(.5,.33),(.8,.35),(.97,.42),(.95,.6),(.8,.72),(.5,.75),(0,.62)],.50),853:(853,867,867,FR,.46)}
key=int(sys.argv[1]); a,b,c,poly,hz=T[key]; who=sys.argv[2] if len(sys.argv)>2 else 'ref'; vid=REF if who=='ref' else OUT+'R34_reel_rebuilt_sound.mp4' if who=='our' else who
v=cv2.VideoCapture(vid); v.set(1,a); G={}
for f in range(a,b+1):
    ok,x=v.read(); g=cv2.cvtColor(cv2.resize(x,(W,H),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32); m=cv2.GaussianBlur(g,(0,0),24); d=np.sqrt(cv2.GaussianBlur((g-m)**2,(0,0),24)+12); G[f]=np.clip((g-m)/d*40+128,0,255).astype(np.uint8)
M=np.zeros((H,W),np.uint8); cv2.fillPoly(M,[np.int32(np.array(poly)*[W,H])],255); car=cv2.erode(M,np.ones((7,7),np.uint8)) if key!=697 else M; E=255-cv2.dilate(M,np.ones((23,23),np.uint8)); Y=np.arange(H)[:,None]/H; sky=(E*(Y<hz-.02)).astype(np.uint8); ice=(E*(Y>hz+.02)).astype(np.uint8)
if key==637: car[int(.33*H):int(.62*H),int(.30*W):int(.68*W)]=0; 
if key==801: car[int(.40*H):int(.52*H),int(.40*W):int(.60*W)]=0
def pts(m,st=45,n=8):
    P=[]
    for y in range(0,H,st):
        for x in range(0,W,st):
            q=cv2.goodFeaturesToTrack(G[c][y:y+st,x:x+st],n,.03,5,mask=m[y:y+st,x:x+st])
            if q is not None: P+=[(px+x,py+y) for px,py in q[:,0]]
    return np.float32(P).reshape(-1,2)
B=lambda p,k:np.c_[np.ones(len(p)),p[:,0]-.5,p[:,1]-.5,(p[:,1]-.5)**2,(p[:,0]-.5)*(p[:,1]-.5)][:,:k]
wh=np.array([W,H],float)
def rob(P,Q,k,s=.004):
    A=B(P,k); d=Q-P; w=np.ones(len(P)); reg=np.diag([0,0,0,2e-3,2e-3][:k])*len(P)
    for _ in range(12): z=np.linalg.solve(A.T@(A*w[:,None])+reg+1e-9*np.eye(k),A.T@(d*w[:,None])); r=np.hypot(*((A@z-d)*[W/H,1]).T); w=1/(1+(r/s)**2)
    o=np.zeros((5,2)); o[:k]=z; return o,float((w>.3).mean())
lk=dict(winSize=(35,35),maxLevel=4,criteria=(3,40,.01),flags=cv2.OPTFLOW_USE_INITIAL_FLOW); lk0=dict(winSize=(35,35),maxLevel=4,criteria=(3,40,.01))
def layer(m,k,name,need=30):
    P0=pts(m); R={c:(np.zeros((5,2)),len(P0),1.)}
    if len(P0)<need: return None
    for dr in (1,-1):
        cur=P0.copy(); ok=np.ones(len(P0),bool); f=c; Z1=Z0=np.zeros((5,2)); live=True
        while a<=f+dr<=b:
            g=f+dr; sp=Z1-Z0; pred=Z1+sp*1.25
            if live:
                gs=(cur+(B(P0/wh,5)@(sp*1.15))*wh).astype(np.float32); nx,s,_=cv2.calcOpticalFlowPyrLK(G[f],G[g],cur[:,None],gs[:,None].copy(),**lk); bk,s2,_=cv2.calcOpticalFlowPyrLK(G[g],G[f],nx,cur[:,None].copy(),**lk); e=np.hypot(*(bk[:,0]-cur).T); ok=ok&(s[:,0]>0)&(s2[:,0]>0)&(e<1.5)&(nx[:,0,1]>1)&(nx[:,0,1]<H-2)&(nx[:,0,0]>1)&(nx[:,0,0]<W-2); cur=nx[:,0]
            if live and ok.sum()>=need: z,q=rob(P0[ok]/wh,cur[ok]/wh,k if ok.sum()>70 else 3)
            else: live=False; z,q=pred,-1.
            R[g]=(z,int(ok.sum()),q); Z0,Z1=Z1,z; f=g
    return R
L={'car':layer(car,5,'car'),'sky':layer(sky,3,'sky'),'ice':layer(ice,5,'ice')}; out={}
probe={'car':np.array([(np.array(poly)[:,0].mean(),y) for y in (max(.1,min(p[1] for p in poly)+.02),np.mean([p[1] for p in poly]),min(.95,max(p[1] for p in poly)-.02))]),'sky':np.array([(.5,.1),(.5,.25)]),'ice':np.array([(.5,.68),(.5,.8),(.5,.92)])}
print(key,'calm',c,'points',{k:(v[c][1] if v else 0) for k,v in L.items()}); hd='frame |'
for f in range(a,b+1):
    s=f'{f} |'
    for n in ('car','sky','ice'):
        if L[n] is None: continue
        z,m,q=L[n][f]; p=probe[n]; d=B(p,5)@z; J=1+z[1,0]+z[4,0]*(p[len(p)//2,1]-.5); s+=f' {n} w{J:5.2f} lean{z[1,1]*H/W*57.3:+5.0f} x{d[len(p)//2,0]*1000:+5.0f} y'+'/'.join(f'{t*1000:+4.0f}' for t in d[:,1])+f' [{m}{"" if q>=0 else "*"}] |'
    print(s)
json.dump({'first':a,'last':b,'calm':c,'layers':{n:{str(f):[np.round(L[n][f][0],5).tolist(),L[n][f][1],round(L[n][f][2],2)] for f in range(a,b+1)} for n in L if L[n]}},open(S+f'c3_{who if who in ("ref","our") else "new"}_{key}.json','w'))
