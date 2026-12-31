"""Reel 2: the same hammer swing eight times, one more trick each time."""
import sys, os; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "../kit"), os.path.dirname(os.path.abspath(__file__))]
import bl; from extra import *; from run import *
OUT, JOBS = start(END, exposure=.1); sc = bl.sc; world("#5A4A9A", .5); R = random.Random(6); F = np.arange(END+1); C = [cyc(int(f)) for f in F]
# ---- set ----
m, N, p, o = material("floor"); P = N.n("ShaderNodeNewGeometry").outputs["Position"]; n = N.noise(P, 1.4, 8, .62); n2 = N.noise(P, 14, 5, .7); s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], P); N.put(p.inputs["Base Color"], N.mix(N.rng(s.outputs[1], 2, 11), N.mix(n, lin("#4B3E86"), lin("#6A59B4")), lin("#7B63D6"))); N.put(p.inputs["Roughness"], N.rng(n, .3, .7, .35, .7)); N.put(p.inputs["Normal"], N.bump(n2, .12, .02)); FL = m
def sweep(bm):   # floor that curves up into the backdrop
    pr = [(-12,0)]+[(4+4*math.sin(a),4-4*math.cos(a)) for a in np.linspace(0,math.pi/2,16)]+[(8,40)]; a = [[bm.verts.new((x,y,z)) for y, z in pr] for x in (-70,70)]; [bm.faces.new((a[0][i],a[1][i],a[1][i+1],a[0][i+1])) for i in range(len(pr)-1)]
mesh("sweep", sweep, FL, smooth=True)
STEEL, EDGE, WOOD, BAND, GRIP = flat("steel","#8E96A3",.28,1), flat("edge","#D9DEE6",.18,1), None, flat("band","#FF7A1F",.35,0,.7), flat("grip","#1B1B22",.7)
m, N, p, o = material("wood"); mp = N.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.6,9,9); N.put(mp.inputs[0], N.n("ShaderNodeTexCoord").outputs["Object"]); n = N.noise(mp.outputs[0], 3, 7, .6); N.put(p.inputs["Base Color"], N.mix(n, lin("#7A4520"), lin("#D08A4A"))); p.inputs["Roughness"].default_value = .42; p.inputs["Coat Weight"].default_value = .4; WOOD = m
H0, BX = .95, .25; PV = null("pivot", None, (BX-L, 0, H0+.42)); 
loft([(-.42,.085,.1,0),(-.36,.1,.12,0),(.3,.07,.09,0),(1.4,.062,.082,0),(L+.36,.075,.1,0)], WOOD, axis="x", parent=PV, pw=2.4); loft([(-.3,.105,.125,0),(.55,.082,.102,0)], GRIP, axis="x", parent=PV, pw=2.4); [cyl(.13,.05,BAND,loc=(x,0,0),rot=(0,math.pi/2,0),parent=PV,smooth=True) for x in (.6,1.98)]
HD = null("head", PV, (L,0,0)); box((.62,.62,.5), STEEL, loc=(0,0,0), parent=HD, bevel=.05)
for q in (-1,1): cyl(.37 if q < 0 else .3,.34,STEEL,r2=.37 if q > 0 else .3,loc=(0,0,q*.42-(0)),parent=HD,seg=8,bevel=.02) if False else None
for q in (-1,1): box((.74,.74,.2), EDGE, loc=(0,0,q*.32), parent=HD, bevel=.035); box((.66,.66,.06), BAND, loc=(0,0,q*.19), parent=HD, bevel=.01)
def ang_(f): lv, k, sp = C[f]; HOOKING[0] = f < HOOK; return (0, -math.radians(angle(lv,k,sp)), 0)
bake(PV,"rotation_euler",[ang_(int(f)) for f in F])
# ---- the stone ----
m, N, p, o = material("stone"); P = N.n("ShaderNodeTexCoord").outputs["Object"]; g_ = N.n("ShaderNodeNewGeometry"); n = N.noise(P, 5, 9, .65); n2 = N.noise(P, 24, 5, .7); N.put(p.inputs["Base Color"], N.mix(n, lin("#8C7F78"), lin("#D9CFC4"))); p.inputs["Roughness"].default_value = .92; N.put(p.inputs["Normal"], N.bump(N.m("ADD", n, N.m("MULTIPLY", n2, .5)), .45, .04)); STN = m
SZ = (1.0,1.0,H0); solid = box(SZ, STN, loc=(BX,0,H0/2), bevel=.02); isl = np.array([1 if (lv < 4 or k < HIT+stop(lv)) and not (lv >= 4 and k >= HIT and after(lv,k,sp) > 0) else 0 for lv, k, sp in C]); bake(solid,"scale",isl[:,None]*np.ones((1,3)))
segs = [(HOOK+i*CY, i, 1.0) for i in range(NCY)]+[(0,7,1.0),(OUT_-18,7,.22)]
def on_time(fn):
    """evaluate fn(t since contact) on every frame of every cycle whose level reaches lo"""
    return [fn(after(lv,k,sp)) if lv >= 0 else None for lv, k, sp in C]
for vs, fs, c in shatter(SZ, 62, 9):
    me = bpy.data.meshes.new("pc"); me.from_pydata(vs, [], fs); me.materials.append(STN); o = link(bpy.data.objects.new("pc", me)); r = Vector((c.x,c.y,0)); d = (r.normalized() if r.length > .01 else Vector((1,0,0)))+Vector((R.gauss(0,.35),R.gauss(0,.35),0)); top = (c.z+H0/2)/H0; sp_ = R.uniform(1.4,3.6)*(.6+.8*top); v0 = Vector((d.x*sp_,d.y*sp_,R.uniform(1.0,4.6)*(.45+.9*top))); w = [R.gauss(0,6) for _ in range(3)]; rad = min(.5*(max(abs(q) for v in vs for q in v)), .16)
    # step the piece once at 120 Hz, then sample it for each cycle
    pos, vel, rot, sv = Vector((BX+c.x,c.y,c.z+H0/2)), v0.copy(), Vector((0,0,0)), []; w = Vector(w)
    for i in range(420):
        sv.append((*pos, *rot)); vel.z -= 15/120; pos += vel/120; rot += w/120
        if pos.z < rad: pos.z = rad; vel.z = -vel.z*.32 if vel.z < -.5 else 0; vel.x *= .72 if vel.z else .95; vel.y *= .72 if vel.z else .95; w *= .6 if vel.z else .88
    sv = np.array(sv); T_ = np.array([after(lv,k,sp) if lv >= 4 else -1 for lv, k, sp in C]); ix = np.clip(T_*4, 0, 419); lo = np.floor(ix).astype(int); hi = np.minimum(lo+1,419); fr = (ix-lo)[:,None]; q = sv[lo]*(1-fr)+sv[hi]*fr; vis = (T_ > 0).astype(float)
    bake(o,"location",q[:,:3]); bake(o,"rotation_euler",q[:,3:]); bake(o,"scale",vis[:,None]*np.ones((1,3)))
# ---- sparks, dust, flash, ground ring ----
SPK = flat("spark","#FFB347",.5,0,0,34); DST = dust("dust","#CFC2E8",.3); SPH = ball((1,1,1), DST, loc=(0,0,-90)).data
T6 = np.array([after(lv,k,sp) if lv >= 6 else -1 for lv, k, sp in C]); T4 = np.array([after(lv,k,sp) if lv >= 4 else -1 for lv, k, sp in C]); HF = np.array([1.0 if lv >= 3 and 0 <= k-HIT < stop(lv) else 0 for lv, k, sp in C])
for i in range(54):
    a = R.uniform(0,6.283); el = R.uniform(-.05,.8); v = R.uniform(.16,.42); d = np.array([math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)]); o = box((.03,R.uniform(.2,.5),.03), SPK); o.visible_shadow = False; t = np.maximum(T6,0); lf = R.uniform(8,20); bake(o,"location",np.array([BX,0,H0])+d*(.35+v*t*np.exp(-t/22))[:,None]-np.array([0,0,1])*(.004*t*t)[:,None]); o.rotation_euler = Vector(d).to_track_quat("Y","Z").to_euler(); bake(o,"scale",((T6 > 0)*np.clip(1-t/lf,0,1))[:,None]*np.ones((1,3)))
for i in range(46):
    a = 6.283*i/46+R.uniform(-.1,.1); v = R.uniform(1.4,3.0); r0 = R.uniform(.35,.6); o = link(bpy.data.objects.new("puff", SPH)); o.visible_shadow = False; t = np.maximum(T6,0); rr = r0+v*(1-np.exp(-t/9)); bake(o,"location",np.stack([BX+rr*math.cos(a), rr*math.sin(a), .12+.014*t*R.uniform(.5,1.6)],1)); bake(o,"scale",((T6 > 0)*(.18+R.uniform(.4,.85)*(1-np.exp(-t/12))))[:,None]*np.ones((1,3))); bake(o,"color",np.stack([t*0+1,t*0+1,t*0+1,R.uniform(.5,.85)*np.clip(1-t/32,0,1)**1.3],1))
fl = link(bpy.data.objects.new("flash", bpy.data.lights.new("flash","POINT"))); fl.location = (BX,-.9,H0+.1); fl.data.color = lin("#FFC98A")[:3]; fl.data.shadow_soft_size = .4; bake(fl.data,"energy",np.where(T6 > 0, 900*np.exp(-np.maximum(T6,0)/4), 0)+np.array([500.0 if lv >= 6 and 0 <= k-HIT < stop(lv) else 0 for lv,k,sp in C]))
CR = flat("crack","#1A1433",.9)
def cracks(bm):
    q = random.Random(4)
    for i in range(17):
        a = 6.283*i/17+q.uniform(-.12,.12); r = .3; w = .05; L_ = q.uniform(.9,2.1); pts = []
        while r < L_: pts.append((r*math.cos(a), r*math.sin(a), w*(1-r/L_)+.004, a)); r += q.uniform(.12,.28); a += q.gauss(0,.09)
        for (x0,y0,w0,a0),(x1,y1,w1,a1) in zip(pts, pts[1:]): n0, n1 = (-math.sin(a0),math.cos(a0)), (-math.sin(a1),math.cos(a1)); bm.faces.new([bm.verts.new(v) for v in ((x0-n0[0]*w0,y0-n0[1]*w0,0),(x0+n0[0]*w0,y0+n0[1]*w0,0),(x1+n1[0]*w1,y1+n1[1]*w1,0),(x1-n1[0]*w1,y1-n1[1]*w1,0))])
ck = mesh("cracks", cracks, CR, loc=(BX,0,.004)); bake(ck,"scale",((T4 > 0)*np.clip(T4/3,0.01,1))[:,None]*np.ones((1,3)))
area((-3.4,-4.2,5.2),(0,0,.9),1.6,620,"#FFE3C2"); area((4.4,1.4,3.6),(0,0,1),1.2,420,"#6FB6FF",3); area((-4.6,2.2,2.6),(-.5,0,1.2),1.0,300,"#FF6FB0",2.6); area((0,3,7),(0,7,3),4,380,"#9A86FF")
# ---- cameras ----
def sh(f): lv, k, sp = C[max(0,min(f,END))]; s_ = shake(lv,k,sp); t = f*1.0; return .17*s_*math.sin(t*2.9), .2*s_*math.sin(t*3.7+1), 1.6*s_*math.sin(t*2.3)
def cam(u, f): a, b, r = sh(f); lv, k, _ = C[min(f,END)]; pu = .35*ease(k/HIT) if lv >= 0 else 0; return (1.25+a,-8.0+pu,1.9+b),(-.86+a*.6,0,1.95+b*.6),r,36
def hook(u, f): a, b, r = sh(f); return (1.5-.2*u+a,-5.1+.25*u,.62+b),(-.85+a*.6,0,1.95+b),r-3,25
def slow(u, f): a, b, r = sh(f); return (1.9-1.5*u+a*.5,-5.2+.5*u,1.0+b*.5),(-.05,0,1.05+b*.4),r*.5,30
shot("hook",0,HOOK,hook)
for i in range(NCY): shot(f"c{i}",HOOK+i*CY,HOOK+(i+1)*CY,cam)
shot("split",SPLIT,OUT_,cam); shot("slow",OUT_,END,slow); CUTS = {0, OUT_, *[HOOK+i*CY for i in range(NCY+1)]}
def pre(f): sc.render.use_motion_blur = f not in CUTS and f+1 not in CUTS
render(OUT, JOBS, pre)
