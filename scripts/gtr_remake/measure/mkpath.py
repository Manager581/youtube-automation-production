"""collects the measured rides (numbers only) into assets/gtr_remake/camera_path.json; frames too blurred to track are continued from the frames before them, wild values are held back."""
import json, numpy as np
import os; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; S=HERE+'../../../assets/gtr_remake/measured/'; src=open(HERE+'cam3.py').read(); exec(src[src.index('FR=['):src.index('key=int')]); KEYS=(564,608,617,627,637,648,668,697,730,776,783,792,801,813,833,853); out={}
for k in KEYS:
    d=json.load(open(S+f'c4_ref_{k}.json')); a,b,c=d['first'],d['last'],d['calm']; F=range(a,b+1); car=np.array([d['car'][str(f)][0] for f in F]); env=np.array([d['env'][str(f)][0] for f in F]) if d['env'] else None; kn=np.array(d['knots']); n=len(kn); i=lambda f:f-a
    if k==564:
        for f,s in ((585,2.42),(586,2.72),(587,4.1)): car[i(f)]=[[0,.043*(s-1)],[s-1,0],[0,s-1],[0,0],[0,0]]
        for f,w in ((564,.60),(565,.64),(566,.70)): g=np.clip((kn-.50)/.14,0,1); env[i(f)][n:,0]=(w-1)*g; env[i(f)][n:,1]=0
    if k==853:      # the sky climbs evenly
        for f,q in zip(range(853,867),(.36,.28,.235,.205,.180,.160,.135,.104,.077,.056,.041,.029,.018,.009)): up=np.clip((.52-kn)/.05,0,1); env[i(f)][:n,1]=env[i(f)][:n,1]*(1-up)-q*up; env[i(f)][:n,0]*=(1-up); env[i(f)][n:,0]*=(1-up)
    if k==564: car[i(564)]=car[i(565)]; car[i(564)][0]+=(-.095,.06)
    if k==648: car[i(648)]=[[-.045,.083],[-.20,0],[0,.226],[0,-4.07],[0,0]]
    if k==801: car[i(801)]=[[-.095,.0125],[.5,0],[0,.5],[0,0],[0,0]]
    if k==783: car[i(783)]=[[-.01,0],[.25,0],[0,.25],[0,0],[0,0]]
    if k==608: q=car[i(615)]; car[i(616)]=[[-.255,.012],[-.04,q[1,1]*1.7],[0,-.02],[0,0],[0,0]]; env[i(616)]=env[i(615)]*2.1
    if k in (648,668,853):      # the climbing camera: roof, mirrors, lamps, plate and bumper each move by their own amount
        t={int(r[0]):r for r in np.load(S+f'tw_ref_{k}.npy')}; R=np.array([.335,.395,.475,.54,.60])-.5; Q=np.c_[np.ones(5),R,R**2]
        for f in F:
            r=t[f][3:8].copy()
            if np.isnan(r).any(): r=t[f+1][3:8].copy()
            r[0]*=.86; q=np.linalg.lstsq(Q,r,rcond=None)[0]; car[i(f)][:,1]=[q[0],0,q[1],q[2],0]; car[i(f)][3:,0]=0
    if k==617:
        car[:,1,1]=.17*np.tanh(car[:,1,1]/.17); car[i(617)]=car[i(618)]; car[i(617)][0,0]=.27; env[i(617)]=env[i(618)]
    if k==637: car[i(637)]=car[i(638)]+(car[i(638)]-car[i(639)])*1.15
    if env is not None:
        up=kn<.47; lo=np.where(up,-.44,-.16); hi=np.where(up,.17,.62); soft=lambda v,l,h:np.where(v<l*.7,l*.7+(l*.3)*np.tanh((v-l*.7)/(l*.3)),np.where(v>h*.7,h*.7+(h*.3)*np.tanh((v-h*.7)/(h*.3)),v))
        env[:,:n,1]=soft(env[:,:n,1],lo[None],hi[None]); env[:,n:,0]=np.clip(env[:,n:,0],-.45,.6); env[:,n:,1]=np.clip(env[:,n:,1],-.35,.35); env[:,:n,0]=np.clip(env[:,:n,0],-.42,.42)
    if env is not None:      # where the ice slides up, its lower edge stays put: nothing from outside the picture is needed
        low=np.clip((kn-.70)/.30,0,1); low=low*low*(3-2*low); y=env[:,:n,1]; env[:,:n,1]=np.where((y<0)&(kn>.47),y*(1-.96*low),y)
    out[str(k)]=dict(first=a,last=b,calm=c,span=[round(min(p[1] for p in T[k][3]),3),round(max(p[1] for p in T[k][3]),3)],car=np.round(car,4).tolist(),env=np.round(env,4).tolist() if env is not None else None)
LV=json.load(open(S+'lv_ref.json')); OC=json.load(open(S+'calm_our.json')); light={}; fl={}; soft={}
for a,b,c in ((564,587,575),(608,616,613),(617,626,623),(627,636,632),(637,647,643),(648,667,658),(668,689,678),(728,748,739),(776,782,780),(783,791,787),(792,800,797),(801,812,807),(813,832,823),(833,852,844),(853,867,867)):
    rc=np.array(LV[str(c)]['b']); oc=np.array(OC[str(c)]['b']); oq=np.array(OC[str(c)]['q']); rq=np.array([LV[str(c)]['gx'],LV[str(c)]['gy']]); m=np.mean(rc)
    for f in range(a,b+1):
        r=np.array(LV[str(f)]['b']); light[str(f)]=np.round(oc*np.clip((r+3)/(rc+3),.4,3.2),1).tolist(); w=float(np.clip((np.mean(r)/m-1.08)/.35,0,1)); n=f-a if a!=728 else f-730; cap=[7.,5.,2.6,1.8][n] if 0<=n<4 else 3. if f==b else 1.4; soft[str(f)]=np.round(oq*np.array([LV[str(f)]['gx'],LV[str(f)]['gy']])/rq,4).tolist()+[cap if a!=728 or f>=728 else 5.]
        if w>.08 and f<a+6 and a in (564,608,648,728,813,853): fl[str(f)]=[[[round(v) for v in q] for q in LV[str(f)]['q']],round(w,2)]
note="How the camera of each shot rides, frame by frame, measured from tracked points: how far car and scenery stand from where they were in the calmest frame of the shot. Fractions of the frame. car: x and y offset as [1, x, y, y*y, x*y] around the middle. env: per height (knots) the offset, then its change across the width. flash: nine brightness levels per colour (B, G, R) of a flash frame and how much of a flash it is. light: brightness of eight bands from top to bottom, relative to the calm frame, on the scale of our own picture. soft: fine detail left across and down, on the same terms, and the most blur (pixels) that may be added to get there. street: hand-held drift of the two daylight shots (shift x, shift y, degrees clockwise, zoom) per frame, on top of what the clips do. typing: how far each typing hand bobs."
json.dump(dict(note=note,knots=kn.tolist(),shots=out,**{"flash":fl,"light":light,"soft":soft,**json.load(open(S+"day.json"))}),open(HERE+'../../../assets/gtr_remake/camera_path.json','w'),separators=(',',':'))
