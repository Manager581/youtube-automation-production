"""Reel 10: a night city with every system on its own switch. Lights spread outward from the camera when a system is turned on."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../kit"))
import bl; from bl import *
END = 780; OUT, JOBS = start(END, exposure=.35); sc = bl.sc; W = world("#0C1222", .55); Nw = NT(W.node_tree); bg = next(n for n in W.node_tree.nodes if n.type == "BACKGROUND")
g = Nw.n("ShaderNodeTexCoord").outputs["Generated"]; s = Nw.n("ShaderNodeSeparateXYZ"); Nw.put(s.inputs[0], g); Nw.put(bg.inputs[0], Nw.mix(Nw.rng(s.outputs[2], -.02, .55), lin("#3A3566"), lin("#070B1A")))
V = 9.0; SPEED = V/30; on = {"windows":135,"signs":195,"lamps":255,"traffic":315,"rain":375,"wet":435,"haze":495}; OFF = 75
def camy(f): return -6+SPEED*f
class Sw:   # per-material wavefront: value 1 where |distance| < front
    def __init__(s, N, name):
        s.v = N.n("ShaderNodeValue"); d = N.n("ShaderNodeCameraData").outputs["View Distance"]; s.out = N.rng(N.m("SUBTRACT", s.v.outputs[0], d), 0, 14)
        for f, v in ((-1,600),(OFF-1,600),(OFF,-20),(on[name],-20),(on[name]+42,320),(on[name]+43,600)): s.v.outputs[0].default_value = v; s.v.outputs[0].keyframe_insert("default_value", frame=f)
hz = []
def fog(N, p, o, amt=.9):
    d = N.n("ShaderNodeCameraData").outputs["View Distance"]; z = N.n("ShaderNodeSeparateXYZ"); N.put(z.inputs[0], N.n("ShaderNodeNewGeometry").outputs["Position"]); v = N.n("ShaderNodeValue")
    for f, k in ((OFF-1,1),(OFF,.25),(on["haze"],.25),(on["haze"]+45,1)): v.outputs[0].default_value = k; v.outputs[0].keyframe_insert("default_value", frame=f)
    f_ = N.m("MULTIPLY", N.rng(d, 18, 230, 0, amt), v.outputs[0]); e = N.n("ShaderNodeEmission"); N.put(e.inputs[0], N.mix(N.rng(z.outputs[2], 0, 60), lin("#C2508F"), lin("#2B3A78"))); e.inputs[1].default_value = .3; x = N.n("ShaderNodeMixShader"); N.put(x.inputs[0], f_); N.t.links.new(p.outputs[0], x.inputs[1]); N.t.links.new(e.outputs[0], x.inputs[2]); N.t.links.new(x.outputs[0], o.inputs[0])
def facade(name, wall, cw, ch, lit, cols, strength):
    m, N, p, o = material(name); G = N.n("ShaderNodeNewGeometry"); P = N.n("ShaderNodeSeparateXYZ"); N.put(P.inputs[0], G.outputs["Position"]); Q = N.n("ShaderNodeSeparateXYZ"); N.put(Q.inputs[0], G.outputs["True Normal"]); side = N.m("GREATER_THAN", N.m("ABSOLUTE", Q.outputs[0]), .5)
    u = N.m("DIVIDE", N.m("ADD", N.m("MULTIPLY", P.outputs[1], side), N.m("MULTIPLY", P.outputs[0], N.m("SUBTRACT", 1, side))), cw); v = N.m("DIVIDE", P.outputs[2], ch); fu, fv = N.m("FRACT", u), N.m("FRACT", v); wall_ = N.m("LESS_THAN", N.m("ABSOLUTE", Q.outputs[2]), .5)
    win = N.m("MULTIPLY", N.m("MULTIPLY", N.m("LESS_THAN", N.m("ABSOLUTE", N.m("SUBTRACT", fu, .5)), .33), N.m("LESS_THAN", N.m("ABSOLUTE", N.m("SUBTRACT", fv, .5)), .3)), wall_)
    c = N.n("ShaderNodeCombineXYZ"); N.put(c.inputs[0], N.m("FLOOR", u)); N.put(c.inputs[1], N.m("FLOOR", v)); N.put(c.inputs[2], N.m("MULTIPLY", N.n("ShaderNodeObjectInfo").outputs["Random"], 97)); w_ = N.n("ShaderNodeTexWhiteNoise"); N.put(w_.inputs[0], c.outputs[0]); rgb = N.n("ShaderNodeSeparateColor"); N.put(rgb.inputs[0], w_.outputs["Color"])
    lit_ = N.m("MULTIPLY", N.m("LESS_THAN", w_.outputs["Value"], lit), win); col = N.mix(N.m("GREATER_THAN", rgb.outputs[0], .72), lin(cols[0]), lin(cols[1])); blind = N.m("ADD", .35, N.m("MULTIPLY", rgb.outputs[1], .9)); sw = Sw(N, "windows")
    N.put(p.inputs["Base Color"], N.mix(win, N.mix(N.noise(G.outputs["Position"], .5, 6), lin(wall), lin("#14161F")), lin("#0B1018"))); N.put(p.inputs["Roughness"], N.m("SUBTRACT", .8, N.m("MULTIPLY", win, .68))); N.put(p.inputs["Emission Color"], col); N.put(p.inputs["Emission Strength"], N.m("MULTIPLY", N.m("MULTIPLY", N.m("MULTIPLY", lit_, blind), strength), sw.out)); fog(N, p, o); return m
FAC = [facade("f1","#3B4256",2.2,3.2,.42,("#FFC27A","#9FD4FF"),3.2), facade("f2","#5A4148",1.7,3.4,.5,("#FFD9A0","#FF9E5E"),2.8), facade("f3","#2F4A52",3.1,3.0,.36,("#BFE6FF","#FFE1A8"),3.0), facade("f4","#4C4A5E",1.2,3.6,.58,("#FFE7C2","#8FC7FF"),2.4)]
m, N, p, o = material("trim"); p.inputs["Base Color"].default_value = lin("#262B38"); p.inputs["Roughness"].default_value = .7; fog(N, p, o); TRIM = m
def neon(col, name="signs", k=9):
    m, N, p, o = material("neon"+col); sw = Sw(N, name); p.inputs["Base Color"].default_value = lin("#1A1A20"); p.inputs["Emission Color"].default_value = lin(col); N.put(p.inputs["Emission Strength"], N.m("MULTIPLY", sw.out, k)); fog(N, p, o, .6); return m
NC = ["#FF2E7E","#19E3FF","#FFB020","#7CFF5A","#B366FF","#FF5A36"]; NE = [neon(c) for c in NC]
R = random.Random(21); RW = 8.5
for side in (-1,1):
    y = -30
    while y < 460:
        w_, d_, h = R.uniform(11,19), R.uniform(14,20), R.choice([R.uniform(18,34), R.uniform(34,62), R.uniform(50,95)]); x = side*(RW+3.4+d_/2); cy = y+w_/2; F = R.choice(FAC); b = box((d_,w_-.6,h), F, loc=(x,cy,h/2)); box((d_+.8,w_-.2,.7), TRIM, loc=(x,cy,h)); box((d_+.5,w_-.3,.45), TRIM, loc=(x,cy,5.2))
        if h > 40: box((d_*.7,w_*.68,h*.28), F, loc=(x,cy,h*1.14))
        for _ in range(3): box((R.uniform(1,3),R.uniform(1,3),R.uniform(1,2.6)), TRIM, loc=(x+R.uniform(-4,4),cy+R.uniform(-4,4),h+1.2))
        for k in range(R.choice([1,1,2])):   # vertical blade signs over the pavement
            t = R.choice(["HOTEL","NOODLES","ARCADE","CAFE","BAR","24H","RECORDS","TAXI","KARAOKE","BOOKS","PIZZA","CINEMA"]); mt = R.choice(NE); n = len(t); sz = R.uniform(1.25,1.9); z0 = R.uniform(6.5, max(7, min(h-n*sz-2, 20))); yy = cy+R.uniform(-w_*.35, w_*.35); xx = side*(RW+2.0); box((sz*1.35,.35,n*sz*1.02+.7), TRIM, loc=(xx,yy,z0+n*sz/2)); 
            for i, ch in enumerate(t): text(ch, sz*1.05, mt, loc=(xx,yy-.22,z0+(n-i-.5)*sz), rot=(math.pi/2,0,0), extrude=.03)
            m2 = R.choice(NE); [box((.07,.07,n*sz*1.02+.5), m2, loc=(xx+q*sz*.66,yy-.2,z0+n*sz/2)) for q in (-1,1)]
        if R.random() < .75: box((.12,w_*.8,.5), R.choice(NE), loc=(side*(RW+3.3),cy,4.6))
        y += w_
# street
m, N, p, o = material("road"); P = N.n("ShaderNodeNewGeometry").outputs["Position"]; s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], P); ax = N.m("ABSOLUTE", s.outputs[0]); dash = N.m("MULTIPLY", N.m("LESS_THAN", ax, .1), N.m("LESS_THAN", N.m("FRACT", N.m("DIVIDE", s.outputs[1], 7)), .5)); edge = N.m("LESS_THAN", N.m("ABSOLUTE", N.m("SUBTRACT", ax, 7.6)), .08); zebra = N.m("MULTIPLY", N.m("LESS_THAN", N.m("FRACT", N.m("DIVIDE", s.outputs[1], 62)), .06), N.m("LESS_THAN", N.m("FRACT", N.m("DIVIDE", s.outputs[0], 1.5)), .5)); mk = N.m("MAXIMUM", N.m("MAXIMUM", dash, edge), zebra)
gr = N.noise(P, 6, 6, .7); pud = N.rng(N.noise(P, .22, 4, .55), .42, .56); wet = N.n("ShaderNodeValue")
for f, k in ((OFF-1,1),(OFF,0),(on["wet"],0),(on["wet"]+30,1)): wet.outputs[0].default_value = k; wet.outputs[0].keyframe_insert("default_value", frame=f)
wm = N.m("MULTIPLY", wet.outputs[0], N.m("ADD", .55, N.m("MULTIPLY", pud, .45))); N.put(p.inputs["Base Color"], N.mix(N.m("MULTIPLY", mk, N.rng(gr, .3, .55)), N.mix(wm, N.mix(gr, lin("#23252C"), lin("#3A3D46")), lin("#0B0C11")), lin("#C9C6B8"))); N.put(p.inputs["Roughness"], N.m("SUBTRACT", .85, N.m("MULTIPLY", wm, .8))); N.put(p.inputs["Normal"], N.bump(gr, .12, .03)); fog(N, p, o)
box((RW*2,560,.2), m, loc=(0,200,-.1)); ROAD = m
m, N, p, o = material("walk"); P = N.n("ShaderNodeNewGeometry").outputs["Position"]; N.put(p.inputs["Base Color"], N.mix(N.noise(P, 2, 5), lin("#30333D"), lin("#4A4D58"))); p.inputs["Roughness"].default_value = .45; fog(N, p, o); [box((3.6,560,.4), m, loc=(q*(RW+1.8),200,.02)) for q in (-1,1)]
LAMPM = neon("#FFD49A","lamps",16); PL = []
for i in range(16):
    y = 6+i*24; q = 1 if i % 2 else -1; cyl(.09,7.4,TRIM,loc=(q*(RW+.5),y,3.7),seg=10); box((2.4,.12,.12),TRIM,loc=(q*(RW-.6),y,7.4)); box((1.0,.32,.1),LAMPM,loc=(q*(RW-1.5),y,7.32)); l = bpy.data.lights.new("lamp","SPOT"); l.color = lin("#FFCE90")[:3]; l.spot_size = 2.1; l.spot_blend = .8; l.shadow_soft_size = .3; l.use_shadow = False; ob = link(bpy.data.objects.new("lamp", l)); ob.location = (q*(RW-1.5),y,7.2); PL.append((ob, y, "lamps", 2600))
for i in range(12): l = bpy.data.lights.new("glow","POINT"); l.color = lin(NC[i % 6])[:3]; l.shadow_soft_size = 1.5; l.use_shadow = False; ob = link(bpy.data.objects.new("glow", l)); y = 10+i*30; ob.location = ((1 if i % 2 else -1)*(RW-.5),y,8); PL.append((ob, y, "signs", 1500))
for ob, y, nm, e in PL:
    t = on[nm]+max(0, min(42, (y-camy(on[nm]))/330*42))
    for f, k in ((OFF-1,e),(OFF,0),(t,0),(t+3,e)): ob.data.energy = k; ob.data.keyframe_insert("energy", frame=f)
# traffic
HEAD, TAIL = neon("#FFF3D8","traffic",22), neon("#FF1E2D","traffic",12); CARM = [flat(f"car{i}", c, .2, .3, 1) for i, c in enumerate(("#20242E","#8C1F2B","#D8DCE2","#1E4C7A","#E0A21C"))]; TYRE = flat("tyre","#0A0A0C",.7); GL = flat("carglass","#05070B",.08,.2,1)
def car(i, x, y0, v):
    e = link(bpy.data.objects.new("car", None)); d = 1 if v > 0 else -1; B_ = CARM[i % 5]; box((1.85,4.4,.62),B_,loc=(0,0,.62),parent=e,bevel=.14); box((1.6,2.3,.55),GL,loc=(0,-.15,1.15),parent=e,bevel=.2); box((1.45,1.7,.08),B_,loc=(0,-.15,1.45),parent=e,bevel=.03)
    for a in (-1,1): [cyl(.33,.24,TYRE,loc=(a*.86,b,.33),rot=(0,math.pi/2,0),parent=e,seg=24,smooth=True) for b in (-1.35,1.35)]; box((.42,.08,.16),HEAD,loc=(a*.62,2.2,.68),parent=e); box((.5,.08,.13),TAIL,loc=(a*.6,-2.2,.74),parent=e)
    e.rotation_euler = (0,0,0 if d > 0 else math.pi)
    for f, y in ((-1,y0),(END,y0+v*END/30)): e.location = (x,y,0); e.keyframe_insert("location", frame=f)
    ac = e.animation_data
    for fc in ac.action.layers[0].strips[0].channelbag(ac.action_slot).fcurves:
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
for i in range(9): car(i, 2.1 if i % 2 else 5.4, 14+i*21, 11+(i % 3)*.9)
for i in range(16): car(i+2, -2.1 if i % 2 else -5.4, 60+i*32, -13-(i % 3))
# rain
NR = 1300; q = np.random.RandomState(2); rp = q.rand(NR,3)*[15,30,22]-[7.5,0,8]; RAIN, N, p, o = material("rain"); e = N.n("ShaderNodeEmission"); e.inputs[0].default_value = lin("#C9D8FF"); e.inputs[1].default_value = .8; t = N.n("ShaderNodeBsdfTransparent"); x = N.n("ShaderNodeMixShader"); x.inputs[0].default_value = .3; N.t.links.new(t.outputs[0], x.inputs[1]); N.t.links.new(e.outputs[0], x.inputs[2]); N.t.links.new(x.outputs[0], o.inputs[0]); RAIN.surface_render_method = "BLENDED"
me = bpy.data.meshes.new("rain"); me.from_pydata(np.zeros((NR*4,3)).tolist(), [], [tuple(range(i*4,i*4+4)) for i in range(NR)]); me.materials.append(RAIN); rain = link(bpy.data.objects.new("rain", me)); rain.visible_shadow = False
def pre(f):
    k = 1 if f < OFF else min(1, max(0, (f-on["rain"])/20)); rain.hide_render = k <= 0
    if k > 0:
        M = sc.camera.matrix_world; c0 = np.array(M.translation); z = (rp[:,2]+8-f/30*17) % 22-8; y = (rp[:,1]-f*SPEED*.0) % 30+2.5; keep = np.arange(NR) < NR*k; c = np.stack([c0[0]+rp[:,0], c0[1]+y, c0[2]+z], 1); c[~keep, 2] = -50; a = np.array([.007,0,0]); h = np.array([.02,0,-.55]); me.vertices.foreach_set("co", np.stack([c-a,c+a,c+a+h,c-a+h],1).reshape(-1).astype(np.float32)); me.update()
moon = link(bpy.data.objects.new("moon", bpy.data.lights.new("moon","SUN"))); moon.data.energy = .55; moon.data.color = lin("#9DB4FF")[:3]; moon.rotation_euler = (math.radians(40), math.radians(18), 0)
def fly(u, f): y = camy(f); h = 9.5+3.2*math.sin(f*.0085+.6); return (1.4*math.sin(f*.011),y,h), (1.9*math.sin(f*.011+.5),y+30,h-.6+1.6*math.sin(f*.0085)), 3.2*math.sin(f*.013), 25
shot("fly", 0, END, fly)
sc.eevee.shadow_pool_size = "1024"; render(OUT, JOBS, pre)
