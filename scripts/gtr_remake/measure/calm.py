"""our own calm frames, before the light is matched: brightness of the 8 bands (for the light table)"""
import os; os.environ['GTR_PLAIN']='1'
import sys, json, cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor
import os; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; S=HERE+'../../../assets/gtr_remake/measured/'; sys.path.insert(0,HERE+'..')
def one(f):
    import night, fx; night.grain=lambda x,k,s:x; x=np.clip(night.render(f),0,1); g=cv2.cvtColor(cv2.resize(x,(540,960),interpolation=cv2.INTER_AREA).astype(np.float32),cv2.COLOR_BGR2GRAY); q=[round(float(t),4) for t in fx.crisp(g)]; x=x*255; return f,dict(q=q,b=[round(float(t),1) for t in cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA).mean(2).reshape(8,60,270).mean((1,2))])
if __name__=='__main__':
    F=[575,576,613,612,623,622,632,633,643,642,658,657,678,679,739,740,780,781,787,788,797,796,807,806,823,822,844,843,867,866]
    with ProcessPoolExecutor(5) as ex: json.dump({f:b for f,b in ex.map(one,F)},open(S+'calm_our.json','w'))
