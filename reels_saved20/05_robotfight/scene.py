"""Reel 5: one robot fight, built up from a stick skeleton to the finished hit."""
import sys, os; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "../kit"), os.path.dirname(os.path.abspath(__file__))]
import bl; from rig import *; from run import *
OUT, JOBS = start(END, exposure=.15); sc = bl.sc; W = world("#FFFFFF", 1); wb = next(n for n in W.node_tree.nodes if n.type == "BACKGROUND"); R = random.Random(2); F = np.arange(END+1); LT = [when(int(f)) for f in F]; LV = np.array([q[0] for q in LT]); C = np.array([q[1] for q in LT])
G = dict(hl=(-.13,.36,1.36), hr=(.15,.27,1.30), gl=1, gr=1, z=.85, lean=8, twist=-20, nod=4, side=0, hip=0, look=14, tilt=0)
A = Keys(x=-.6,yaw=-90,fl=(-.17,.22,0),fr=(.17,-.24,0),**G); A.at(6,"s",z=.88); A.at(12,"s",z=.84,x=-.62,twist=-6); A.at(16,"in",hl=(-.02,.8,1.45),twist=-40,x=-.46,lean=13,fl=(-.12,.3,0)); A.at(23,"s",x=-.54,**G); A.at(27,"s",twist=-34,hr=(.22,.04,1.25),z=.82); A.at(32,"in",hr=(.0,.84,1.5),twist=44,x=-.40,lean=17,z=.86,hl=(-.16,.24,1.34)); A.at(38,"out",hr=(-.06,.8,1.42),twist=48,x=-.38); A.at(48,"s",twist=6,hr=(.18,.4,1.24),x=-.42)
A.at(50,"l"); A.at(55,"out",x=-.72,lean=36,z=.78,nod=16,hl=(-.2,.24,.96),hr=(.2,.22,.92),twist=0,fl=(-.17,.12,0),fr=(.17,-.34,0)); A.at(68,"s",x=-.66,**G); A.at(78,"s",x=-.40,z=.60,lean=26,twist=-26,nod=-14,hr=(.3,.06,.62),hl=(-.18,.3,1.02),fl=(-.2,.24,0)); A.at(83,"s",z=.57); A.at(88,"in",hr=(.02,.50,1.70),z=.98,lean=-4,twist=46,x=-.30,nod=-10,look=0,hl=(-.26,.1,1.05)); A.at(97,"out",hr=(-.02,.34,2.02),z=.99,lean=-10,twist=52); A.at(112,"s",z=.92,lean=0,twist=10,hr=(.3,.16,1.2),hl=(-.3,.12,1.0),x=-.32,fr=(.17,-.14,0)); A.at(128,"back",hl=(-.335,0,1.0),hr=(.335,0,1.0),twist=0,look=20,nod=0,z=.93); A.at(142,"s",look=62,tilt=0); A.at(160,"back",look=64,tilt=11); A.at(190,"s")
Z = Keys(x=.6,yaw=90,fl=(-.17,.22,0),fr=(.17,-.24,0),**G); Z.at(6,"s",z=.83); Z.at(12,"s",z=.86); Z.at(15,"out",hl=(-.07,.27,1.46),hr=(.09,.25,1.44),nod=12); Z.at(16,"l"); Z.at(20,"out",x=.72,lean=-5,fr=(.17,-.34,0)); Z.at(25,"s",x=.66,**G); Z.at(31,"out",z=.60,lean=34,nod=-18,x=.52,side=8,hl=(-.16,.26,1.02),hr=(.16,.24,1.0)); Z.at(42,"s",z=.62,twist=34,hl=(-.36,.06,.86),x=.48,side=0); Z.at(50,"in",hl=(.02,.66,1.06),twist=-40,z=.72,x=.36,lean=24); Z.at(57,"out",hl=(.1,.6,1.1),twist=-46); Z.at(68,"s",x=.5,**G); Z.at(76,"s",hl=(-.16,.2,1.34),twist=0,x=.46); Z.at(82,"in",hl=(-.02,.84,1.48),twist=-42,x=.38,lean=15); Z.at(88,"s",hl=(-.04,.76,1.44),x=.36,lean=12)
Z.at(91,"out",nod=-52,lean=-24,z=1.0,x=.46,twist=0,hl=(-.5,.24,1.5),hr=(.5,.2,1.45),gl=.1,gr=.1); Z.at(100,"l",x=1.02,z=.98,hip=-44,lean=-18,nod=-20,fl=(-.17,.42,.42),fr=(.17,.36,.34),hl=(-.55,.3,1.4),hr=(.55,.3,1.4)); Z.at(109,"in",x=1.42,z=.2,hip=-86,lean=-2,nod=8,fl=(-.2,.78,.12),fr=(.2,.74,.05),hl=(-.6,-.3,.1),hr=(.6,-.3,.1)); Z.at(113,"out",z=.27); Z.at(117,"in",z=.19); Z.at(140,"s"); Z.at(150,"out",hr=(.46,-.32,.62),gr=1); Z.at(190,"s")
WH, OR, DK, ME = flat("w","#F0F1F3",.28,0,.7), flat("a","#FF7A1F",.35,0,.6), flat("k","#14171D",.3,.3), flat("m","#9AA3AF",.25,1); NV, RE = flat("nv","#2A3350",.3,.35,.7), flat("re","#E2263C",.35,0,.6); EA, EB = glow("ea","#62E6FF",16), glow("eb","#FF3B4E",18)
a, z = Biped("A"), Biped("Z"); ra, rz = robot(a, WH, OR, DK, EA, ME), robot(z, NV, RE, DK, EB, ME); a.bake(lambda f: A.sample(C[f]), END); z.bake(lambda f: Z.sample(C[f]), END)
off = C > 108; [bake(e,"color",np.stack([F*0+1,F*0+1,F*0+1,np.where(off, .12+.5*(np.sin(F*1.7) > .8), 1)],1)) for e in rz["eyes"]]
for f_ in (145,): pass
# ---- the same bodies as sticks and as blocks ----
STK = {"A": flat("sa","#FFB347",.5,0,0,3.0), "Z": flat("sz","#59C8FF",.5,0,0,3.0)}; JNT = flat("jn","#FFFFFF",.5,0,0,3.2); CLA = {"A": flat("ca","#E9A06A",.8), "Z": flat("cz","#6A8FD0",.8)}
LEN = {"uarm":D["uarm"],"farm":D["farm"],"hand":.1,"thigh":D["thigh"],"shin":D["shin"]}; sticks, blocks = [], []
for bp, n in ((a,"A"),(z,"Z")):
    for s_ in "LR":
        for q, L_ in LEN.items(): e = bp.e[q+s_]; sticks += [cyl(.014,L_,STK[n],loc=(0,0,-L_/2),parent=e,seg=10), ball((.032,)*3,JNT,parent=e)]; w_ = {"uarm":.1,"farm":.09,"hand":.1,"thigh":.14,"shin":.12}[q]; blocks.append(box((w_,w_,L_*.92),CLA[n],loc=(0,0,-L_/2),parent=e))
        e = bp.e["foot"+s_]; sticks.append(tube([(0,-.05,-.08),(0,0,0),(0,.16,-.08)],.013,STK[n],parent=e)); blocks.append(box((.12,.26,.08),CLA[n],loc=(0,.04,-.05),parent=e))
    c = bp.e["chest"]; sticks += [tube([(0,0,-.1),(0,0,.5)],.015,STK[n],parent=c), tube([(-D["sho"],0,D["shoz"]),(D["sho"],0,D["shoz"])],.013,STK[n],parent=c), tube([(-D["hipw"],0,0),(D["hipw"],0,0)],.013,STK[n],parent=bp.e["pelvis"]), ball((.1,.11,.13),STK[n],loc=(0,.01,.17),parent=bp.e["head"])]; blocks += [box((.36,.2,.44),CLA[n],loc=(0,0,.24),parent=c), box((.24,.18,.14),CLA[n],parent=bp.e["pelvis"]), box((.24,.24,.26),CLA[n],loc=(0,.01,.18),parent=bp.e["head"])]
model = ra["parts"]+rz["parts"]
# ---- floors and arena ----
m, N, p, o = material("grid"); P = N.n("ShaderNodeNewGeometry").outputs["Position"]; s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], P); ln = N.m("MAXIMUM", *[N.m("GREATER_THAN", N.m("ABSOLUTE", N.m("SUBTRACT", N.m("FRACT", N.m("DIVIDE", s.outputs[i], .5)), .5)), .485) for i in (0,1)]); d = N.n("ShaderNodeCameraData").outputs["View Distance"]; p.inputs["Base Color"].default_value = lin("#14161C"); p.inputs["Emission Color"].default_value = lin("#5E6E90"); N.put(p.inputs["Emission Strength"], N.m("MULTIPLY", ln, N.rng(d, 3, 11, .9, 0))); grid = box((40,40,.02), m, loc=(0,0,-.01)); plain = box((60,60,.02), flat("pl","#C9CDD6",.8), loc=(0,0,-.01))
arena = []; Q = arena.append; m, N, p, o = material("deck"); P = N.n("ShaderNodeNewGeometry").outputs["Position"]; n = N.noise(P, 3, 8, .65); s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], P); r_ = N.n("ShaderNodeVectorMath", operation="LENGTH"); N.put(r_.inputs[0], P); seam = N.m("GREATER_THAN", N.m("ABSOLUTE", N.m("SUBTRACT", N.m("FRACT", N.m("DIVIDE", s.outputs[0], .8)), .5)), .49); N.put(p.inputs["Base Color"], N.mix(seam, N.mix(n, lin("#22252E"), lin("#454B5A")), lin("#08090C"))); N.put(p.inputs["Roughness"], N.rng(n, .3, .7, .16, .5)); p.inputs["Metallic"].default_value = .5
Q(cyl(3.4,.3,m,loc=(0,0,-.15),seg=96,bevel=.04)); Q(cyl(3.46,.05,flat("rimg","#19D3FF",.4,0,0,9),loc=(0,0,-.12),seg=96)); Q(box((60,60,.02),flat("void","#0A0C14",.35),loc=(0,0,-.6)))
MG, CY = flat("mg","#FF2E88",.4,0,0,7), flat("cy","#22C8FF",.4,0,0,7)
for i in range(22): t = math.pi*(-.12+1.24*i/21); r = 8.6; Q(box((.2,.2,R.uniform(3.4,6.6)),MG if i % 3 == 0 else CY if i % 3 == 1 else DK,loc=(r*math.cos(t),r*math.sin(t)+.5,2)))
m, N, p, o = material("screen"); P = N.n("ShaderNodeNewGeometry").outputs["Position"]; s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], P); cell = N.m("MULTIPLY", *[N.m("LESS_THAN", N.m("ABSOLUTE", N.m("SUBTRACT", N.m("FRACT", N.m("DIVIDE", s.outputs[i], .42)), .5)), .42) for i in (0,2)]); p.inputs["Base Color"].default_value = lin("#07080D"); N.put(p.inputs["Emission Color"], N.mix(N.rng(s.outputs[0], -7, 7), lin("#D61F7A"), lin("#1E8FE0"))); N.put(p.inputs["Emission Strength"], N.m("MULTIPLY", cell, N.rng(s.outputs[2], 6.5, .5, .05, .75))); Q(box((26,.1,9),m,loc=(0,9.6,3.6)))
CR = flat("crowd","#10131E",.9)
for i in range(120): t = math.pi*R.uniform(-.1,1.1); r = R.uniform(5.2,7.8); h = .3+(r-5)*.3; Q(ball((.2,.2,.26),CR,loc=(r*math.cos(t),r*math.sin(t)+.5,h+.55))); Q(box((.42,.3,.8),CR,loc=(r*math.cos(t),r*math.sin(t)+.5,h-.05)))
HB = glow("beam","#9CC8FF",5)
for i, (x, y) in enumerate(((-3,2.6),(3,2.6),(0,3.4))): bm_ = cyl(1.1,6.5,HB,r2=.1,loc=(x*.7,y*.8,3.1),rot=(.22,-x*.07,0),caps=False,smooth=True); bm_.color = (1,1,1,.05); bm_.visible_shadow = False; Q(bm_)
L2 = [area((-2.6,-3.2,3.6),(0,0,1),2.4,170,"#FFFFFF"), area((3,-1.6,3),(0,0,1),2,80,"#DDE8FF")]; L3 = [area((-2.2,-2.6,3.4),(0,0,1.1),.8,150,"#FFE6C8"), area((-3.0,2.0,2.4),(0,0,1.2),.9,240,"#FF2E88",2.2), area((3.2,1.8,2.6),(.3,0,1.2),.9,300,"#22C8FF",2.2), area((0,.4,5),(0,0,0),1.2,170,"#CFE0FF")]
# ---- impact ----
SPK = flat("spk","#FFC24A",.5,0,0,34); DST = dust("dst","#AEB8D8",.25); fxs = []; PT = {16: None, 50: None, 88: None}; i0 = S0
PT[16] = a.track["handL"][i0+16]; PT[50] = z.track["handL"][i0+50]; PT[88] = z.track["head"][i0+88]+Vector((-.1,0,.08)); SIZ = {16: .45, 50: .75, 88: 1.25}
start_ = [(HITS_f, h) for HITS_f, h in ((11,88),(S4+16,16),(S4+HITS[16]+50,50),(S4+HITS[16]+HITS[50]+88,88),(SLOW+20,88))]; slowed = {SLOW+20: .36}
def since(f0, h): sp = slowed.get(f0, 1); hold = HITS[h] if sp == 1 else 10; t = F-f0; end = {11: HOOK, SLOW+20: OUT_}.get(f0, SLOW); return np.where((t < 0) | (F >= end), -1.0, np.where(t < hold, 0, (t-hold)*sp))
shk = np.zeros(END+1); fl = link(bpy.data.objects.new("flash", bpy.data.lights.new("flash","POINT"))); fl.data.color = lin("#FFD9A0")[:3]; fl.data.shadow_soft_size = .3; fe, fp = np.zeros(END+1), np.zeros((END+1,3))
for f0, h in start_:
    T = since(f0, h); c0 = np.array(PT[h]); g = SIZ[h]; shk = np.maximum(shk, np.where(T > 0, g*np.exp(-T/6), 0)); on1 = T >= 0; fe += on1*np.where(T == 0, 330*g, 330*g*np.exp(-np.maximum(T,0)/3)); fp[on1] = c0+np.array([0,-.35,.1])
    for i in range(int(46*g)):
        v = np.array([R.gauss(0,1),R.gauss(0,1)*.8,R.gauss(.35,1)]); v /= np.linalg.norm(v); sp = R.uniform(.05,.17)*g**.5; t = np.maximum(T,0); lf = R.uniform(7,18); o = box((.014,R.uniform(.09,.26)*g**.4,.014),SPK); o.visible_shadow = False; bake(o,"location",c0+v*(.08+sp*t*np.exp(-t/20))[:,None]-np.array([0,0,1])*(.0022*t*t)[:,None]); o.rotation_euler = Vector(v).to_track_quat("Y","Z").to_euler(); bake(o,"scale",(on1*np.clip(1-t/lf,0,1))[:,None]*np.ones((1,3))); fxs.append(o)
    rg = cyl(1,.02,glow(f"rg{f0}","#FFFFFF",5),caps=False,seg=48,loc=tuple(c0),rot=(math.pi/2,0,0)); rg.visible_shadow = False; t = np.maximum(T,0); q = on1*g*(.12+.09*t); bake(rg,"scale",np.stack([q,q,on1*1.0],1)); bake(rg,"color",np.stack([t*0+1,t*0+1,t*0+1,.6*np.clip(1-t/9,0,1)],1)); fxs.append(rg)
bake(fl.data,"energy",fe); bake(fl,"location",fp); fxs.append(fl)
SPH = ball((1,1,1),DST,loc=(0,0,-90)).data
for f0, sp in ((18+int((109-88)/.95),1),(S4+EXTRA+109,1),(SLOW+30+int(21/.36),.36)):
    if f0 >= END: continue
    for i in range(20): t_ = 6.283*i/20; v = R.uniform(.5,1.1); t = np.where((F >= f0) & (F < min(f0+70, HOOK if f0 < HOOK else SLOW if f0 < SLOW else END)), (F-f0)*sp, -1.0); q = np.maximum(t,0); o = link(bpy.data.objects.new("pf",SPH)); o.visible_shadow = False; rr = .3+v*(1-np.exp(-q/8)); bake(o,"location",np.stack([1.75+rr*math.cos(t_)*1.3,rr*math.sin(t_)*.8,.08+.008*q],1)); bake(o,"scale",((t >= 0)*(.08+R.uniform(.16,.34)*(1-np.exp(-q/10))))[:,None]*np.ones((1,3))); bake(o,"color",np.stack([q*0+1,q*0+1,q*0+1,.6*np.clip(1-q/30,0,1)],1)); fxs.append(o)
# ---- what each stage shows ----
GROUPS = [(sticks,{0}),(blocks,{1}),(model,{2,3,4}),([grid],{0,1}),([plain],{2}),(arena,{3,4}),(L2,{1,2}),(L3,{3,4}),(fxs,{4})]; now = [None]
def pre(f):
    sc.render.use_motion_blur = f not in CUTS and f+1 not in CUTS
    lv = int(LV[f])
    if lv != now[0]:
        now[0] = lv; [setattr(o,"hide_render",lv not in ok) for g, ok in GROUPS for o in g]; wb.inputs[0].default_value = lin(("#0C0E14","#20242E","#C9CDD6","#1A1440","#1A1440")[lv]); wb.inputs[1].default_value = (1,.8,.75,.5,.5)[lv]; sc.view_settings.exposure = (.0,.1,-.1,.25,.25)[lv]
# ---- cameras ----
def mid(c): return .02 if c < 90 else .02+.62*ease((c-90)/18)
def cam(az, d=4.4, h=1.25, lens=34, a0=0):
    def fn(u, f): f = max(f, a0); u = max(u, 0); c = C[min(f,END)]; k = ease((c-90)/16); a_ = math.radians(az*(1-.35*u)); m_ = mid(c); e = shk[min(f,END)]; r = d+.75*k; return (m_+r*math.sin(a_)+.09*e*math.sin(f*2.9),-r*math.cos(a_),h+.1*e*math.sin(f*3.7)),(m_+.07*e*math.sin(f*2.9),0,1.12-.18*k+.07*e*math.sin(f*3.3)),2.4*e*math.sin(f*2.3),lens
    return fn
def hook(u, f): f = max(f,0); e = shk[f] if f <= END else 0; c = C[min(f,END)]; k = ease((c-92)/14); return (-.95+.9*u+.09*e*math.sin(f*2.9),-2.75-.6*k,.72+.1*e*math.sin(f*3.7)),(.06+.55*k,0,1.28-.42*k),-4+3*e*math.sin(f*2.3),25
def slow(u, f): e = shk[f] if f <= END else 0; return (.95-.75*u+.05*e*math.sin(f*2.2),-2.35-.5*u,.95+.3*u+.05*e*math.sin(f*2.9)),(.18+.32*ease(u*1.2-.2),0,1.42-.25*u),4-3*u,27
shot("hook",0,HOOK,hook)
for i, az in enumerate((-16,14,-26,20)): shot(f"s{i}",S0+i*ST,S0+(i+1)*ST,cam(az,a0=S0+i*ST))
shot("s4",S4,SLOW,cam(-10,4.2,1.05,32,S4)); shot("slow",SLOW,OUT_,slow); shot("end",OUT_,END,lambda u,f:((-.55+.5*u,-3.15+.35*u,.98),(.18-.1*u,0,1.14),0,31))
if __name__ == "__main__": render(OUT, JOBS, pre)
