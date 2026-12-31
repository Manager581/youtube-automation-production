"""Reel 03: 800 cream blocks = this video's file size, 1 yellow block = the code that made it. Blocks are to scale by count."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../kit"))
import bl; from bl import *
END = 690; OUT, JOBS = start(END, exposure=.1); sc = bl.sc; world("#6A5BE8", .4); N_ = 800; S = .2; G = S*1.06; rs = np.random.RandomState(8)
FONT = {"C":"01110 10001 10000 10000 10000 10001 01110","O":"01110 10001 10001 10001 10001 10001 01110","D":"11110 10001 10001 10001 10001 10001 11110","E":"11111 10000 10000 11110 10000 10000 11111","?":"01110 10001 00001 00110 00100 00000 00100"}
def cells(ch): return [(x, 6-y) for y, r in enumerate(FONT[ch].split()) for x, v in enumerate(r) if v == "1"]
def floor_scatter(n, r0, r1, seed, ymin=-9):   # blocks lying around the stage: jittered grid, so it can never run out of tries
    q = np.random.RandomState(seed); g = .3; k = int(r1/g)+1; c = np.array([(x*g, y*g*.95+.6) for x in range(-k, k+1) for y in range(-k, k+1)]); r = np.hypot(c[:,0], (c[:,1]-.6)/.95); c = c[(r > r0) & (r < r1) & (c[:,1] > ymin) & ~((np.abs(c[:,0]) < 1.4) & (c[:,1] < .7))]
    assert len(c) >= n, (len(c), n); c = c[np.argsort((np.hypot(c[:,0], c[:,1]-.6)+q.uniform(0, 1.8, len(c))))[:n]]; return np.c_[c+q.uniform(-.03, .03, c.shape), np.full(n, S/2), q.uniform(0, 1.57, n)]
def fill(pts, seed, r0=1.9, r1=6.4):   # shape first, leftovers rest on the floor
    p = np.array(pts, float)[:N_]; p = np.c_[p, np.zeros(len(p))] if p.shape[1] == 3 else p; q = np.r_[p, floor_scatter(N_-len(p), r0, r1, seed, 1.5)] if len(p) < N_ else p; return q
cube = np.array([((i%10-4.5)*G, (i//10%10-4.5)*G, S/2+(i//100)*G, 0) for i in range(N_)])
burst = floor_scatter(N_, 1.0, 6.4, 2)
wall = np.array([((i%20-9.5)*G, 1.6, S/2+(i//20)*G, 0) for i in range(N_)])
def letters(rows, s, y0, z0, depth):
    pts = []
    for r, w in enumerate(rows):
        for i, ch in enumerate(w):
            for cx, cz in cells(ch): pts += [((cx-2+(i-(len(w)-1)/2)*6)*s, y0+d*s, z0+(len(rows)-1-r)*8*s+cz*s+s/2, 0) for d in range(depth)]
    return pts
code = fill(letters(["CO","DE"], G, .5, 0, 5), 4); play = []
for cz in range(17):
    for cx in range(max(0, 9-abs(cz-8))*1+0):
        play += [((cx-3.2)*G*1.1, .4+d*G, S/2+cz*G*.98, 0) for d in range(5)]
play = fill(play, 5)
q = []   # question mark: each pixel is a 2x2x3 clump
for cx, cz in cells("?"): q += [((cx-2)*2*G+(a-.5)*G, .4+d*G, (cz*2+b)*G+S/2, 0) for a in (0,1) for b in (0,1) for d in (0,1,2)]
ques = fill(q, 6, r1=7.8)
STATES = [(None, cube, -20, 26, 34), (cube, burst, 96, 6, 34), (burst, wall, 176, 40, 34), (wall, code, 280, 34, 38), (code, play, 412, 34, 38), (play, ques, 548, 30, 38)]
F = np.arange(-1, END+1); X = np.zeros((N_, len(F), 7)); X[..., 3] = 1
def quat(ax, an): return np.concatenate([np.cos(an/2)[..., None], ax*np.sin(an/2)[..., None]], -1)
prev = None
for k, (A, Bp, t0, spread, dur) in enumerate(STATES):
    if k: j = np.lexsort((prev[:,2], prev[:,0])); i2 = np.lexsort((Bp[:,2], Bp[:,0])); T = np.empty_like(Bp); T[j] = Bp[i2]; Bp = T   # short, uncrossed paths
    else: A = Bp+np.array([0,0,7.5,0]); prev = A
    if k == 0: dl = (np.arange(N_)//100)*4.2+rs.uniform(0, 3, N_)
    elif k == 1: dl = rs.uniform(0, spread, N_)
    else: dl = (Bp[:,2]-Bp[:,2].min())/max(np.ptp(Bp[:,2]), .1)*spread*.8+rs.uniform(0, spread*.2, N_)
    u = np.clip((F[None]-t0-dl[:,None])/dur, 0, 1); ax = rs.normal(size=(N_,3)); ax /= np.linalg.norm(ax, axis=1)[:,None]; turns = rs.choice([1,2], N_)*(k > 0)
    if k == 0: e = np.minimum(1, (u*1.25)**2); hop = np.where(u*1.25 > 1, .035*np.sin(np.pi*np.clip((u*1.25-1)/.25, 0, 1)), 0)
    elif k == 1: e = 1-(1-u)**1.7; hop = (2.6*rs.uniform(.4,1.3,N_))[:,None]*4*u*(1-u)*.8
    else: e = u*u*(3-2*u); hop = (rs.uniform(.25,1.0,N_))[:,None]*4*u*(1-u)
    P = prev[:,None,:3]*(1-e[...,None])+Bp[:,None,:3]*e[...,None]; P[...,2] += hop; yaw = prev[:,None,3]*(1-e)+Bp[:,None,3]*e; spin = quat(ax[:,None,:], 2*np.pi*turns[:,None]*e); yq = quat(np.array([0,0,1.])[None,None], yaw)
    a, b = yq, spin; Q = np.stack([a[...,0]*b[...,0]-(a[...,1:]*b[...,1:]).sum(-1), *[a[...,0]*b[...,i]+a[...,i]*b[...,0]+a[...,1+i%3]*b[...,1+(i+1)%3]-a[...,1+(i+1)%3]*b[...,1+i%3] for i in (1,2,3)]], -1)
    act = (F >= t0) if k else np.ones(len(F), bool); X[:, act, :3] = P[:, act]; X[:, act, 3:] = Q[:, act]; prev = Bp
BEAT = 60/128*30; bt = (F-96)/BEAT; idle = np.clip((F-606)/14, 0, 1)   # the ending dances on the music's beat (first beat at 3.2 s = frame 96)
mark = (np.abs(prev[:,0]) < 1.3) & (prev[:,1] < 1.2); ph = bt[None]-prev[:,2][:,None]*.22; X[..., 2] += np.where(mark, .16, .05)[:,None]*idle[None]*np.abs(np.sin(np.pi*(ph+np.where(mark, 0, rs.uniform(0, 1, N_))[:,None])))**1.5
def curves(objs, data):   # one action, one slot per block, keys written in bulk
    ac = bpy.data.actions.new("blocks"); st = ac.layers.new("L").strips.new(type="KEYFRAME")
    for o, d in zip(objs, data):
        sl = ac.slots.new(id_type="OBJECT", name=o.name); bag = st.channelbag(sl, ensure=True)
        for path, idx, col in [("location", i, i) for i in range(3)]+[("rotation_quaternion", i, 3+i) for i in range(4)]:
            v = d[:, col]; keep = np.r_[True, (np.abs(v[1:-1]-v[:-2]) > 1e-6) | (np.abs(v[2:]-v[1:-1]) > 1e-6), True]; fc = bag.fcurves.new(path, index=idx); kk = np.c_[F[keep], v[keep]].astype(np.float32); fc.keyframe_points.add(len(kk)); fc.keyframe_points.foreach_set("co", kk.ravel()); fc.keyframe_points.foreach_set("interpolation", np.ones(len(kk), np.int32)); fc.update()
        ad = o.animation_data_create(); ad.action = ac; ad.action_slot = sl
CREAM, YEL = flat("cream","#FFF1D6",.32,0,.3), flat("yellow","#FFB400",.28,0,.6,.9); base = box((S,S,S), CREAM, bevel=.018); obs = [base]
for i in range(N_-1): o = bpy.data.objects.new(f"b{i}", base.data); sc.collection.objects.link(o); m = o.modifiers.new("b","BEVEL"); m.width = .018; m.segments = 3; obs.append(o)
for o in obs: o.rotation_mode = "QUATERNION"
t_ = time.time(); curves(obs, X); print(f'STAGE curves {time.time()-t_:.1f}s', flush=True)
# the one yellow block: hidden inside the stack, revealed by the burst
Y = box((S*1.02,)*3, YEL, bevel=.018); KEY = [(-1,(0,-1.2,9)),(1,(0,-1.2,9)),(22,(0,-1.35,.102)),(176,(0,-1.35,.102)),(280,(0,-1.35,.102)),(300,(0,-1.35,1.0)),(330,(1.42,-.1,.102)),(412,(1.42,-.1,.102)),(440,(0,-.9,2.3)),(470,(0,-.75,1.75)),(545,(0,-.75,1.75)),(590,(0,-.8,.3)),(689,(0,-.8,.3))]
for f in range(-1, END+1):
    i = max(j for j, k in enumerate(KEY) if k[0] <= f); a = KEY[i]; b = KEY[min(i+1, len(KEY)-1)]; u = ease((f-a[0])/max(1, b[0]-a[0])) if a is not b else 0; Y.location = Vector(a[1]).lerp(Vector(b[1]), u)
    if 96 < f < 132: Y.location.z += .55*math.sin(math.pi*(f-96)/36)
    if f > 592: Y.location.z += .42*min(1,(f-592)/10)*abs(math.sin(math.pi*(f-96)/BEAT))
    Y.rotation_euler = (0, 0, .5+f*.02*(1 if f > 440 else .3)); Y.keyframe_insert("location", frame=f); Y.keyframe_insert("rotation_euler", frame=f)
m, N, p, o = material("stage"); p.inputs["Base Color"].default_value = lin("#4A3AD8"); p.inputs["Roughness"].default_value = .55
def cyc(bm):   # curved studio backdrop
    prof = [(-14,0),(4,0)]+[(4+3*math.sin(a), 3-3*math.cos(a)) for a in np.linspace(.1,1.57,14)]+[(7,34)]; r = [[bm.verts.new((x,y,z)) for y, z in prof] for x in (-26,26)]
    for i in range(len(prof)-1): bm.faces.new((r[0][i], r[1][i], r[1][i+1], r[0][i+1]))
mesh("cyc", cyc, m, smooth=True)
area((-3.6,-4.2,6),(0,0,1),2.4,760,"#FFE6C2"); area((4.4,-1.5,4),(0,0,1),1.6,200,"#FFC7A8"); area((0,3.4,6.2),(0,.4,.8),3,300,"#9FC4FF"); area((0,-5.5,1.2),(0,0,1),2,60)
shot("stack",0,96,lambda u,f:((-2.2+.9*u,-7.6+.8*u,3.0-.3*u),(0,0,1.45),0,37)); shot("burst",96,180,lambda u,f:((-.6+.5*u,-5.4+1.4*ease(u*1.4),1.7-.7*u),(0,-.6*ease(u*1.4),.95-.35*ease(u*1.4)),0,33))
shot("wall",180,285,lambda u,f:((1.6-2.4*u,-11.2+.8*u,2.6),(0,.4,4.6),0,33)); shot("code",285,416,lambda u,f:((-1.3+1.9*u,-7.2,2.0),(0,0,2.1),0,36)); shot("play",416,552,lambda u,f:((1.6-2.2*u,-7.0,1.7),(.1,0,2.2),0,34)); shot("ask",552,690,lambda u,f:((-1.2+1.6*u,-7.6,2.0),(0,0,2.25),0,35))
render(OUT, JOBS)
