"""assets/gtr_remake/ui/N17_plate.png : the N17 background with no ring, taken from the clip itself (15th percentile over time), faint residue filled."""
import cv2, numpy as np
A='assets/gtr_remake/'; c=cv2.VideoCapture(A+'clips/N17.mp4'); F=[]
while True:
    o,x=c.read()
    if not o: break
    F.append(x)
F=np.stack(F[::3]); L=F.astype(np.float32).mean(3); k=int(len(F)*.12); idx=np.argsort(L,axis=0)[max(0,k-2):k+3]; p=np.take_along_axis(F,idx[...,None],0).mean(0).astype(np.float32); h,w=p.shape[:2]
Y,X=np.mgrid[0:h,0:w]; X=(X+.5)/w; Y=(Y+.5)/h; e=np.hypot((X-.47)/.424,(Y-.475)/.308); band=((e>.60)&(e<1.10)).astype(np.uint8)
car=np.zeros((h,w),np.uint8); cv2.fillPoly(car,[np.int32([(x*w,y*h) for x,y in [(.36,.63),(.365,.45),(.38,.41),(.385,.355),(.47,.355),(.50,.37),(.53,.35),(.60,.29),(.72,.285),(1,.285),(1,.65),(.36,.65)]])],1); refl=((np.abs(X-.505)<.055)&(Y>.62)&(Y<.71)).astype(np.uint8)
m=band*(1-car)*(1-refl); q=4; sm=cv2.resize(p,(w//q,h//q),interpolation=cv2.INTER_AREA).astype(np.uint8); mm=(cv2.resize(m,(w//q,h//q),interpolation=cv2.INTER_NEAREST)>0).astype(np.uint8)*255
f=cv2.inpaint(sm,mm,6,cv2.INPAINT_TELEA).astype(np.float32); f=cv2.GaussianBlur(f,(0,0),3.5); f=cv2.resize(f,(w,h),interpolation=cv2.INTER_CUBIC)
r=np.random.default_rng(2); f+=cv2.GaussianBlur(r.normal(0,1,(h,w,1)).astype(np.float32),(0,0),1.2)[...,None]*4
v=cv2.GaussianBlur(m.astype(np.float32),(0,0),7)[...,None]; tex=p-cv2.GaussianBlur(p,(0,0),14); lake=np.clip((Y-.64)/.03,0,1)[...,None]; out=p*(1-v)+(f+tex*.55*lake)*v
cv2.imwrite(A+'ui/N17_plate.png',np.clip(out,0,255).astype(np.uint8))
