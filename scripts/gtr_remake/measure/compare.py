import subprocess, numpy as np, cv2, json, re, sys
import os; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; OUT=HERE+'../../../output/gtr_remake/'; REF=OUT+'reference/ref.mp4'; S=HERE+'../../../assets/gtr_remake/measured/'; R=OUT; F=R+(sys.argv[1] if len(sys.argv)>1 else 'R34_reel_rebuilt_sound.mp4')
def dec(p,w=180,h=320): b=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f'scale={w}:{h}:flags=area','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout; return np.frombuffer(b,np.uint8).reshape(-1,h,w,3)
a,b=dec(REF),dec(F); np.savez_compressed(OUT+'reference/compare.npz',a=a,b=b)
j=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',F],capture_output=True,text=True).stdout)
for s in j['streams']: print({k:s.get(k) for k in ('codec_name','profile','width','height','pix_fmt','r_frame_rate','nb_frames','duration','sample_rate','channels','bit_rate','color_space')})
print('size MB',round(int(j['format']['size'])/1e6,1),'| frames ref',len(a),'ours',len(b))
g=lambda v: v.astype(np.float32).mean(3); A,B=g(a),g(b); da,db=[np.abs(np.diff(x,axis=0)).mean((1,2)) for x in (A,B)]
print('black frames (mean<3): ref',int((A.mean((1,2))<3).sum()),'ours',int((B.mean((1,2))<3).sum()))
def runs(d,t=.12):
    o=[];n=0
    for i,v in enumerate(d): 
        if v<t: n+=1
        else:
            if n>=4: o.append((i-n,n))
            n=0
    return o
print('frozen runs of 4+ frames: ref',runs(da),'ours',runs(db))
def cuts(d,k=3.2): 
    m=np.array([np.median(np.r_[d[max(0,i-6):i],d[i+1:i+7]]) for i in range(len(d))]); return [i+1 for i in range(len(d)) if d[i]>9 and d[i]>k*(m[i]+1)]
ca,cb=cuts(da),cuts(db); print('jumps ref',ca); print('jumps ours',cb)
print('frame-change curve correlation: whole %.2f  first half %.2f  second half %.2f'%tuple(np.corrcoef(np.log1p(da[s]),np.log1p(db[s]))[0,1] for s in (slice(0,867),slice(0,484),slice(485,867))))
print('brightness curve correlation %.2f, mean ref %.0f ours %.0f'%(np.corrcoef(A.mean((1,2)),B.mean((1,2)))[0,1],A.mean(),B.mean()))
if any(s['codec_type']=='audio' for s in j['streams']): t=subprocess.run(['ffmpeg','-hide_banner','-i',F,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary:')[-1]; print('audio',re.findall(r'(?:I|LRA|Peak):\s+\S+ \w+',t))
