"""drift.py WHO VIDEO A B REGION: frame-to-frame motion (similarity, RANSAC) of the background or the panel, accumulated from frame A. -> dr_<who>_<region>_<A>.json"""
import sys, json, cv2, numpy as np
import os; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; OUT=HERE+'../../../output/gtr_remake/'; REF=OUT+'reference/ref.mp4'; S=HERE+'../../../assets/gtr_remake/measured/'; who,vid,a,b,reg=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; cv2.setNumThreads(2)
c=cv2.VideoCapture(vid); F=[]; i=0
while True:
    ok,x=c.read()
    if not ok or i>b: break
    if i>=a: F.append(cv2.resize(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),(540,960),interpolation=cv2.INTER_AREA))
    i+=1
h,w=960,540; m=np.zeros((h,w),np.uint8); P=(slice(int(.285*h),int(.64*h)),slice(int(.12*w),int(.93*w)))
if reg=='all': m[:]=255
elif reg=='top': m[:int(.50*h)]=255
elif reg=='panel': m[P]=255
elif reg in('lhand','rhand'): m[int(.70*h):int(.93*h),(slice(int(.04*w),int(.46*w)) if reg[0]=='l' else slice(int(.54*w),int(.96*w)))]=255
elif reg=='room': m[:]=255; m[int(.26*h):int(.66*h),int(.09*w):int(.95*w)]=0
cl=cv2.createCLAHE(3.,(8,8)); G=[cl.apply(x) if reg in('room','lhand','rhand') else x for x in F]; T=np.eye(3); out=[[a,0,0,0,1,0]]
for k in range(len(G)-1):
    p=cv2.goodFeaturesToTrack(G[k],900,.004,7,mask=m); M=None; n=0
    if p is not None and len(p)>12:
        q,st,_=cv2.calcOpticalFlowPyrLK(G[k],G[k+1],p,None,winSize=(21,21),maxLevel=3); r,s2,_=cv2.calcOpticalFlowPyrLK(G[k+1],G[k],q,None,winSize=(21,21),maxLevel=3); ok=(st.ravel()==1)&(s2.ravel()==1)&(np.linalg.norm((r-p).reshape(-1,2),axis=1)<.4); p,q=p[ok],q[ok]
        if len(p)>10: M,inl=cv2.estimateAffinePartial2D(p,q,method=cv2.RANSAC,ransacReprojThreshold=.6,maxIters=4000); n=int(inl.sum()) if inl is not None else 0
    if M is None: M=np.eye(3)[:2]
    T=np.vstack([M,[0,0,1]])@T; ctr=T@np.array([w/2,h/2,1]); z=np.hypot(T[0,0],T[1,0]); out.append([a+k+1,round((ctr[0]-w/2)/w,5),round((ctr[1]-h/2)/h,5),round(float(np.degrees(np.arctan2(T[1,0],T[0,0]))),3),round(float(z),5),n])
json.dump(out,open(f'{S}dr_{who}_{reg}_{a}.json','w'))
