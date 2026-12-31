"""Two-legged character: key poses in, planted feet and reaching hands out. Faces +Y, limbs hang along -Z.
pose keys: at(frame, ease, x,y,z = hips; yaw; lean,twist,side = chest degrees; hip = pelvis lean; nod,look,tilt = head;
hl,hr = hands (side, forward, height) from the spot under the hips; fl,fr = feet the same way, or None to stay planted; pl,pr = foot pitch; gl,gr = grip 0-1)"""
import bl; from extra import *; from mathutils import Matrix
D = dict(thigh=.44, shin=.44, ankle=.09, torso=.46, neck=.1, uarm=.3, farm=.28, sho=.235, shoz=.4, hipw=.115, waist=.1)
SCAL = ["x","y","z","yaw","lean","twist","side","hip","nod","look","tilt","pl","pr","gl","gr"]
REST = dict(x=0,y=0,z=.93,yaw=0,lean=0,twist=0,side=0,hip=0,nod=0,look=0,tilt=0,pl=0,pr=0,gl=.2,gr=.2,hl=(-.3,.08,.86),hr=(.3,.08,.86),fl=(-.13,0,0),fr=(.13,0,0),sd=(0,.5,.86))
E_ = {"s": lambda u: u*u*(3-2*u), "l": lambda u: u, "in": lambda u: u**2.6, "out": lambda u: 1-(1-u)**2.6, "back": lambda u: 1+2.4*(u-1)**3+1.4*(u-1)**2, "hold": lambda u: 0 if u < 1 else 1}
class Keys:
    """collects poses; anything left out keeps its last value"""
    def __init__(s, **k): s.k = []; s.p = dict(REST); s.wf = {}; s.at(0, "s", **{**REST, **k})
    def at(s, f, e="s", **k):
        p = s.p = {**s.p, **{a: b for a, b in k.items() if b is not None}}; c, n = math.cos(math.radians(p["yaw"])), math.sin(math.radians(p["yaw"]))
        for q in ("fl","fr"):
            if k.get(q) is not None: a, b, z = k[q]; s.wf[q] = (p["x"]+a*c-b*n, p["y"]+a*n+b*c, z)
        s.k.append((f, e, dict(p), dict(s.wf))); return s
    def sample(s, f):
        K = s.k; i = next((j for j, q in enumerate(K) if q[0] > f), len(K))
        if i == 0: return {**K[0][2], **{"w"+q: Vector(v) for q, v in K[0][3].items()}}
        if i == len(K): return {**K[-1][2], **{"w"+q: Vector(v) for q, v in K[-1][3].items()}}
        a, b = K[i-1], K[i]; u = E_[b[1]]((f-a[0])/(b[0]-a[0])); o = {c: a[2][c]+(b[2][c]-a[2][c])*u for c in SCAL}
        for q in ("hl","hr","sd"): o[q] = Vector(a[2][q]).lerp(Vector(b[2][q]), u)
        for q in ("fl","fr"):
            A, C = Vector(a[3][q]), Vector(b[3][q]); w = A.lerp(C, u); d = (C-A).to_2d().length; w.z += min(.16, d*.32)*math.sin(math.pi*u) if d > .04 and max(A.z, C.z) < .05 else 0; o["w"+q] = w
        return o
def basis(o, zax, yhint): z = Vector(zax).normalized(); y = Vector(yhint); y = (y-z*y.dot(z)); y = y.normalized() if y.length > 1e-5 else Vector((0,1,0)); x = y.cross(z); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = o; return M
def ik(S, T, a, b, h):
    d = T-S; L = min(max(d.length, abs(a-b)+.01), (a+b)*.9985); u = d.normalized(); x = (a*a-b*b+L*L)/(2*L); y = math.sqrt(max(a*a-x*x, 0)); p = h-u*h.dot(u); p = p.normalized() if p.length > 1e-4 else Vector((0,1,0)); return S+u*x+p*y, S+u*L, p
class Biped:
    SEG = ["pelvis","chest","head","uarmL","farmL","handL","uarmR","farmR","handR","thighL","shinL","footL","thighR","shinR","footR"]
    def __init__(s, name="b", scale=1.0, dims=None): s.d = {**D, **(dims or {})}; s.s = scale; s.e = {q: null(name+q) for q in s.SEG}; [setattr(e, "rotation_mode", "QUATERNION") for e in s.e.values()]; [setattr(e, "scale", (scale,)*3) for e in s.e.values()]; s.fing = {"L": [], "R": []}
    def solve(s, p):
        d = s.d; R_ = lambda a, ax: Matrix.Rotation(math.radians(a), 4, ax); Y = R_(p["yaw"],"Z"); fwd = Y.to_3x3() @ Vector((0,1,0)); P = Matrix.Translation((p["x"],p["y"],p["z"])) @ Y @ R_(-p["hip"],"X"); C = P @ Matrix.Translation((0,0,d["waist"])) @ R_(p["twist"],"Z") @ R_(-p["lean"],"X") @ R_(p["side"],"Y"); H = C @ Matrix.Translation((0,0,d["torso"]+d["neck"]*.5)) @ R_(p["look"],"Z") @ R_(-p["nod"],"X") @ R_(p["tilt"],"Y"); o = {"pelvis":P,"chest":C,"head":H}; g = Matrix.Translation((p["x"],p["y"],0)) @ Y
        for q, sg in (("L",-1),("R",1)):
            S = C @ Vector((sg*d["sho"],0,d["shoz"])); T = g @ Vector(p["h"+q.lower()]); h = Y.to_3x3() @ Vector((sg*.55,-.75,-.75)); E, W, pp = ik(S, T, d["uarm"], d["farm"], h); o["uarm"+q] = basis(S, S-E, -pp); o["farm"+q] = basis(E, E-W, (E-S).cross(W-E).cross(W-E)*-1 if (E-S).cross(W-E).length > 1e-4 else fwd); o["hand"+q] = basis(W, E-W, fwd) 
            A = p["wf"+q.lower()]+Vector((0,0,d["ankle"])); hp = P @ Vector((sg*d["hipw"],0,0)); K, An, pp = ik(hp, A, d["thigh"], d["shin"], fwd+Y.to_3x3() @ Vector((sg*.18,0,.1))); o["thigh"+q] = basis(hp, hp-K, pp); o["shin"+q] = basis(K, K-An, pp); o["foot"+q] = Matrix.Translation(An) @ Y @ R_(-p["p"+q.lower()],"X") @ R_(-sg*8,"Z")
        return o
    def bake(s, sample, n):
        """sample(f) -> pose; writes every joint for frames 0..n"""
        L = {q: np.zeros((n+1,3)) for q in s.SEG}; Q = {q: np.zeros((n+1,4)) for q in s.SEG}; last = {}; s.track = {q: [] for q in ("handL","handR","head","chest","footL","footR")}; gr = {"L": [], "R": []}
        for f in range(n+1):
            p = sample(f); o = s.solve(p)
            for q, M in o.items():
                l, r, _ = M.decompose(); l = Vector((p["x"],p["y"],0)).lerp(l, 1) if s.s == 1 else Vector((l.x*s.s, l.y*s.s, l.z*s.s)); r = -r if q in last and last[q].dot(r) < 0 else r; last[q] = r; L[q][f] = l; Q[q][f] = r
                if q in s.track: s.track[q].append(l.copy())
            gr["L"].append(p["gl"]); gr["R"].append(p["gr"])
        for q in s.SEG: bake(s.e[q],"location",L[q]); bake(s.e[q],"rotation_quaternion",Q[q])
        for q in "LR":
            for i, (e, k, ph) in enumerate(s.fing[q]): g = np.array(gr[q]); g = np.interp(np.arange(n+1)-ph, np.arange(n+1), g); bake(e,"rotation_euler",np.stack([-g*k, g*0, g*0],1))
# ---- robot body ----
def shell(secs, mat, parent, pw=3.4, **k): return loft(secs, mat, axis="z", parent=parent, pw=pw, seg=32, **k)
def robot(b, white, accent, dark, glowm, metal, face="round"):
    """returns {'eyes': [objects], 'parts': [all meshes]}; b = Biped"""
    e = b.e; out = []; A = out.append; d = b.d
    A(shell([(-.07,.08,.07,0),(-.04,.135,.1,0),(.03,.15,.11,0),(.07,.12,.09,0)], white, e["pelvis"])); A(cyl(.075,.14,dark,loc=(0,0,.1),parent=e["pelvis"],smooth=True)); [A(cyl(.085,.012,metal,loc=(0,0,.06+.03*i),parent=e["pelvis"])) for i in range(3)]
    A(shell([(.02,.1,.085,0),(.07,.15,.115,0),(.2,.2,.135,0),(.36,.215,.14,0),(.44,.17,.115,0),(.475,.08,.07,0)], white, e["chest"])); A(cyl(.068,.03,dark,loc=(0,.135,.3),rot=(math.pi/2,0,0),parent=e["chest"])); core = cyl(.05,.04,glowm,loc=(0,.137,.3),rot=(math.pi/2,0,0),parent=e["chest"]); A(core)
    A(box((.2,.02,.07),accent,loc=(0,.128,.16),parent=e["chest"],bevel=.008)); A(box((.26,.12,.26),dark,loc=(0,-.17,.26),parent=e["chest"],bevel=.03)); [A(cyl(.035,.2,accent,loc=(q*.07,-.24,.26),parent=e["chest"],smooth=True)) for q in (-1,1)]
    h = e["head"]; A(cyl(.05,.1,dark,loc=(0,0,.0),parent=h,smooth=True)); A(shell([(.03,.08,.08,0),(.055,.135,.125,0),(.15,.165,.15,0),(.26,.155,.14,0),(.32,.11,.1,0),(.335,.04,.04,0)], white, h, pw=3.8)); 
    vis = shell([(.075,.07,.03,.12),(.1,.122,.045,.122),(.17,.135,.05,.125),(.24,.12,.045,.115),(.265,.07,.03,.105)], dark, h, pw=4); A(vis); eyes = [ball((.026,.012,.038), glowm, loc=(q*.055,.171,.172), parent=h) for q in (-1,1)]; out += eyes
    for q in (-1,1): A(cyl(.045,.04,accent,loc=(q*.168,0,.17),rot=(0,math.pi/2,0),parent=h,smooth=True)); A(cyl(.006,.14,metal,loc=(q*.18,-.01,.26),parent=h)); A(ball((.014,.014,.014),glowm,loc=(q*.18,-.01,.335),parent=h))
    for s_, sg in (("L",-1),("R",1)):
        u, f_, hd, th, sh, ft = (e[k+s_] for k in ("uarm","farm","hand","thigh","shin","foot"))
        A(ball((.085,.085,.085),accent,parent=u)); A(cyl(.032,d["uarm"],dark,loc=(0,0,-d["uarm"]/2),parent=u,smooth=True)); A(shell([(-.24,.04,.045,0),(-.22,.055,.058,0),(-.12,.062,.065,0),(-.06,.05,.055,0)], white, u))
        A(ball((.05,.05,.05),dark,parent=f_)); A(shell([(-.265,.038,.04,0),(-.25,.052,.055,0),(-.12,.066,.07,0),(-.05,.056,.06,0),(-.03,.04,.045,0)], white, f_)); A(cyl(.06,.02,accent,loc=(0,0,-.225),parent=f_,smooth=True))
        A(box((.085,.045,.09),dark,loc=(0,0,-.055),parent=hd,bevel=.014)); A(box((.075,.012,.07),white,loc=(0,-.028,-.055),parent=hd,bevel=.006))
        for i in range(3): r1 = null("f", hd, ((i-1)*.03,0,-.098)); A(box((.022,.028,.045),metal,loc=(0,0,-.022),parent=r1,bevel=.006)); r2 = null("f2", r1, (0,0,-.045)); A(box((.02,.025,.04),dark,loc=(0,0,-.02),parent=r2,bevel=.006)); b.fing[s_] += [(r1,-1.45,i*3),(r2,-1.6,i*3+1)]
        t1 = null("t", hd, (-sg*.05,.012,-.05)); t1.rotation_euler = (0,sg*.6,0); A(box((.022,.026,.05),metal,loc=(0,0,-.025),parent=t1,bevel=.006))
        A(ball((.07,.07,.07),dark,parent=th)); A(cyl(.04,d["thigh"],dark,loc=(0,0,-d["thigh"]/2),parent=th,smooth=True)); A(shell([(-.37,.05,.058,0),(-.34,.068,.075,0),(-.18,.085,.095,0),(-.07,.07,.08,0),(-.05,.05,.06,0)], white, th))
        A(ball((.062,.066,.062),accent,parent=sh)); A(cyl(.034,d["shin"],dark,loc=(0,0,-d["shin"]/2),parent=sh,smooth=True)); A(shell([(-.4,.05,.055,0),(-.37,.072,.08,0),(-.2,.082,.092,-.01),(-.08,.064,.072,0),(-.05,.045,.05,0)], white, sh)); A(box((.05,.02,.2),accent,loc=(0,.085,-.2),parent=sh,bevel=.008))
        A(shell([(-.09,.075,.13,.045),(-.055,.078,.135,.045),(-.02,.06,.09,.02),(.0,.04,.05,0)], white, ft)); A(box((.15,.27,.02),dark,loc=(0,.045,-.082),parent=ft,bevel=.006))
    return {"eyes": eyes, "parts": out, "visor": vis, "core": core}
