"""Reel 6: a brass lantern in falling snow, first finished, then stripped back and rebuilt one step at a time."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../kit"))
import bl; from extra import *
END = 780; OUT, JOBS = start(END, exposure=.25); sc = bl.sc; R = random.Random(31); F = np.arange(END+1); Q90 = (math.pi/2,0,0)
GREY, MATS, LAMP, SNOW, LENS, FULL = 90, 190, 290, 390, 490, 590   # each step switches on here
CUTS = {0,GREY,MATS,LAMP,SNOW,LENS,FULL}
def st(f): return 6 if f < GREY else 1+sum(f >= k for k in (MATS,LAMP,SNOW,LENS,FULL))   # 1 grey .. 6 everything
S = np.array([st(int(f)) for f in F]); on = lambda k: (S >= k).astype(float)
def soft(a, d): u = np.clip((F-a)/d, 0, 1); return u*u*(3-2*u)
# every material can fall back to plain clay
CL = []
def clay(m, N, p, o):
    c = N.n("ShaderNodeBsdfDiffuse"); c.inputs[0].default_value = (.42,.42,.43,1); x = N.n("ShaderNodeMixShader"); v = N.n("ShaderNodeValue"); src = o.inputs[0].links[0].from_socket; N.put(x.inputs[0], v.outputs[0]); N.t.links.new(c.outputs[0], x.inputs[1]); N.t.links.new(src, x.inputs[2]); N.t.links.new(x.outputs[0], o.inputs[0]); CL.append((m, v)); return m
def metal(name, base, dark, rough, wear=.5, rust=None):
    m, N, p, o = material(name); P = N.n("ShaderNodeTexCoord").outputs["Object"]; n = N.noise(P, 3.2, 9, .68); n2 = N.noise(P, 26, 8, .7); g = N.n("ShaderNodeNewGeometry").outputs["Pointiness"]; edge = N.rng(g, .505, .56); d = N.rng(n, .42, .66); c = N.mix(N.m("MULTIPLY", d, .85), lin(base), lin(dark))
    if rust: c = N.mix(N.rng(N.m("ADD", N.m("MULTIPLY", n, .7), N.m("MULTIPLY", n2, .3)), .52, .62), c, lin(rust))
    c = N.mix(N.m("MULTIPLY", edge, wear), c, lin("#FFE0A0")); N.put(p.inputs["Base Color"], c); p.inputs["Metallic"].default_value = 1; N.put(p.inputs["Roughness"], N.m("ADD", rough, N.m("ADD", N.m("MULTIPLY", d, .28), N.m("MULTIPLY", n2, .16)))); N.put(p.inputs["Normal"], N.bump(N.m("ADD", n2, N.m("MULTIPLY", n, 1.5)), .22, .012)); return clay(m, N, p, o)
BRASS, IRON = metal("brass","#C98F3C","#4A3014",.20,.8,"#3B4A38"), metal("iron","#3A3836","#1C1917",.42,.25)
def snowmat(name, tint="#E6EEF8"):
    m, N, p, o = material(name); P = N.n("ShaderNodeTexCoord").outputs["Object"]; g = N.n("ShaderNodeNewGeometry").outputs["Position"]; n1, n2, n3 = N.noise(g, 1.3, 6, .6), N.noise(g, 14, 8, .7), N.noise(g, 95, 3, .6); N.put(p.inputs["Base Color"], N.mix(n1, lin(tint), lin("#FFFFFF"))); p.inputs["Roughness"].default_value = .62; p.inputs["Subsurface Weight"].default_value = .6; p.inputs["Subsurface Radius"].default_value = (.10,.14,.22); p.inputs["Subsurface Scale"].default_value = .35; sp = N.n("ShaderNodeTexVoronoi"); sp.inputs["Scale"].default_value = 260; N.put(sp.inputs["Vector"], g); gl = N.m("GREATER_THAN", N.n("ShaderNodeSeparateColor").outputs[0], 2); N.put(p.inputs["Normal"], N.bump(N.m("ADD", N.m("MULTIPLY", n2, .8), N.m("MULTIPLY", n3, .35)), .55, .03)); p.inputs["Specular IOR Level"].default_value = .55; return clay(m, N, p, o)
SNO = snowmat("snow")
m, N, p, o = material("bark"); P = N.n("ShaderNodeTexCoord").outputs["Object"]; mp = N.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (7,7,1.1); N.put(mp.inputs[0], P); n = N.noise(mp.outputs[0], 2.2, 10, .7); N.put(p.inputs["Base Color"], N.mix(N.rng(n,.35,.65), lin("#1B120D"), lin("#5A4030"))); p.inputs["Roughness"].default_value = .9; N.put(p.inputs["Normal"], N.bump(n, .9, .06)); BARK = clay(m, N, p, o)
m, N, p, o = material("needle"); P = N.n("ShaderNodeTexCoord").outputs["Object"]; N.put(p.inputs["Base Color"], N.mix(N.noise(P, 6, 4), lin("#0F2B1E"), lin("#2C5A3A"))); p.inputs["Roughness"].default_value = .6; NEED = clay(m, N, p, o)
m, N, p, o = material("pane"); P = N.n("ShaderNodeTexCoord").outputs["Object"]; p.inputs["Base Color"].default_value = (1,1,1,1); p.inputs["Roughness"].default_value = .06; t = N.n("ShaderNodeBsdfTransparent"); x = N.n("ShaderNodeMixShader"); fr_ = N.n("ShaderNodeLayerWeight"); s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], P); frost = N.m("MULTIPLY", N.rng(N.m("ADD", N.m("ABSOLUTE", s.outputs[2]), N.m("MULTIPLY", N.noise(P, 9, 8, .75), .55)), .70, 1.05), .55); N.put(x.inputs[0], N.m("MAXIMUM", N.m("MULTIPLY", fr_.outputs["Facing"], .3), N.m("ADD", .025, frost))); N.t.links.new(t.outputs[0], x.inputs[1]); N.t.links.new(p.outputs[0], x.inputs[2]); N.t.links.new(x.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"; PANE = m
# ---- the lantern: hexagonal, brass, hung on an iron hook ----
LN = null("ln", None, (0,0,3.72)); sway = null("sw", LN); bake(sway,"rotation_euler",np.stack([.022*np.sin(F*.052),.034*np.sin(F*.071+1),.05*np.sin(F*.03)],1)); LT = null("lt", sway, (0,0,-2.02))
def hexa(r, a0=math.pi/6): return [(r*math.cos(a0+i*math.pi/3), r*math.sin(a0+i*math.pi/3)) for i in range(6)]
def frustum(r0, r1, z0, z1, mat, bev=.012, **k):
    def f(bm): a = [bm.verts.new((*q,z0)) for q in hexa(r0)]; b = [bm.verts.new((*q,z1)) for q in hexa(r1)]; bm.faces.new(a[::-1]); bm.faces.new(b); [bm.faces.new((a[i],a[(i+1)%6],b[(i+1)%6],b[i])) for i in range(6)]
    return mesh("fr", f, mat, parent=LT, bevel=bev, **k)
frustum(.66,.70,-.86,-.78,BRASS); frustum(.70,.62,-.78,-.70,BRASS); frustum(.50,.56,-.98,-.86,BRASS); frustum(.62,.66,.70,.77,BRASS); frustum(.76,.74,.77,.82,BRASS); frustum(.72,.30,.82,1.16,BRASS); frustum(.26,.26,1.16,1.34,BRASS); frustum(.36,.33,1.34,1.38,BRASS); frustum(.32,.06,1.38,1.56,BRASS)
for i, (x, y) in enumerate(hexa(.60)): cyl(.042,1.44,BRASS,loc=(x,y,0),parent=LT,smooth=True,seg=20); ball((.062,.062,.062),BRASS,loc=(x*1.1,y*1.1,.80),parent=LT); cyl(.05,.12,BRASS,loc=(x*.86,y*.86,-1.02),parent=LT,smooth=True); a = math.pi/3*(i+1); q = .60*math.cos(math.pi/6); g = box((.56,.012,1.38),PANE,loc=(q*math.cos(a),q*math.sin(a),0),rot=(0,0,a-math.pi/2),parent=LT); g.visible_shadow = False; [box((.6,.022,.028),BRASS,loc=(q*math.cos(a),q*math.sin(a),z),rot=(0,0,a-math.pi/2),parent=LT) for z in (-.32,.36)]
for i in range(6): a = math.pi/3*(i+1); q = .27*math.cos(math.pi/6); [cyl(.022,.03,flat("hole","#050302",.9),loc=(q*math.cos(a)+.05*k*math.sin(a),q*math.sin(a)-.05*k*math.cos(a),1.25),rot=(0,math.pi/2,a),parent=LT) for k in (-1,1)]
def torus(R_, r, mat, **k):
    def f(bm):
        V = [[bm.verts.new(((R_+r*math.cos(b))*math.cos(a),0,(R_+r*math.cos(b))*math.sin(a))) if False else bm.verts.new(((R_+r*math.cos(b))*math.cos(a), r*math.sin(b), (R_+r*math.cos(b))*math.sin(a))) for b in np.linspace(0,2*np.pi,14,endpoint=False)] for a in np.linspace(0,2*np.pi,48,endpoint=False)]
        [bm.faces.new((V[i][j],V[(i+1)%48][j],V[(i+1)%48][(j+1)%14],V[i][(j+1)%14])) for i in range(48) for j in range(14)]
    return mesh("tor", f, mat, smooth=True, **k)
torus(.17,.032,BRASS,loc=(0,0,1.72),parent=LT); torus(.11,.026,IRON,loc=(0,0,1.95),rot=(0,0,math.pi/2),parent=LT)
# flame and candle
WAX = clay(*(lambda t: (t[1].put(t[2].inputs["Base Color"], lin("#F2E2C4")), t[2].inputs["Subsurface Weight"].__setattr__("default_value",.7), t[2].inputs["Subsurface Radius"].__setattr__("default_value",(.3,.12,.05)), t)[-1])(material("wax")))
cyl(.17,.62,WAX,loc=(0,0,-.39),parent=LT,smooth=True); [ball((.035,.035,.12),WAX,loc=(.165*math.cos(a),.165*math.sin(a),-.16-.1*(i % 3)),parent=LT) for i, a in enumerate((.3,1.5,2.6,3.9,5.2))]; cyl(.012,.09,flat("wick","#1A0F0A",.9),loc=(0,0,-.05),parent=LT)
FL = glow("flame","#FFD27A",34,"#FF6A14"); fk = 1+.10*np.sin(F*.9)+.07*np.sin(F*2.3+1)+.05*np.sin(F*4.1); fl = null("fl", LT, (0,0,-.02)); f1 = loft([(-.05,.02,.02,0),(.02,.055,.055,0),(.10,.062,.062,0),(.22,.036,.036,0),(.34,.004,.004,0)], FL, axis="z", parent=fl, pw=2); f1.visible_shadow = False; lit = on(3); bake(f1,"scale",np.stack([(2-fk)*lit+.0001,(2-fk)*lit+.0001,fk*lit+.0001],1)); bake(fl,"rotation_euler",np.stack([.10*np.sin(F*.33),.13*np.sin(F*.27+2),F*0],1))
pl = link(bpy.data.objects.new("pl", bpy.data.lights.new("pl","POINT")), LT); pl.location = (0,0,.14); pl.data.color = lin("#FFA247")[:3]; pl.data.shadow_soft_size = .07; bake(pl.data,"energy",230*fk*lit)
# ---- hook, post, fir branches ----
bent = [(.0,0,3.86),(.13,0,3.90),(.20,0,4.05),(.10,0,4.20),(-.15,0,4.26),(-.8,.05,4.30),(-1.5,.1,4.24),(-1.72,.12,4.1)]; hk = [Vector(bent[0])]; 
for i in range(len(bent)-1):
    p0, p1, p2, p3 = (Vector(bent[max(0,i-1)]),Vector(bent[i]),Vector(bent[i+1]),Vector(bent[min(len(bent)-1,i+2)])); hk += [.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3) for t in np.linspace(.12,1,8)]
tube([tuple(v) for v in hk], .045, IRON); PX = -1.95
def post(bm):
    ring = []
    for k in range(60): z = -.6+k*.12; ring.append([bm.verts.new((PX+(.26+.05*noise.noise(Vector((math.cos(a)*1.6,math.sin(a)*1.6,z*.35))))*math.cos(a), .14+(.26+.05*noise.noise(Vector((math.cos(a)*1.6+5,math.sin(a)*1.6,z*.35))))*math.sin(a), z)) for a in np.linspace(0,2*np.pi,40,endpoint=False)])
    [bm.faces.new((ring[k][j],ring[k][(j+1)%40],ring[k+1][(j+1)%40],ring[k+1][j])) for k in range(59) for j in range(40)]
mesh("post", post, BARK, smooth=True); [torus(.30,.03,IRON,loc=(PX,.14,z),rot=Q90) for z in (4.12,3.6)]
SNC = []
def branch(a, b, w, n, seed, snow=True):
    q = random.Random(seed); a, b = Vector(a), Vector(b); L_ = (b-a).length; d = (b-a).normalized(); sd = d.cross(Vector((0,0,1))).normalized(); pts = [a+(b-a)*t+Vector((0,0,-.18*L_*t*t)) for t in np.linspace(0,1,12)]; tube([tuple(v) for v in pts], .022, BARK)
    def f(bm):
        for i in range(n):
            t = q.random()**.8; c = a+(b-a)*t+Vector((0,0,-.18*L_*t*t)); s = q.choice((-1,1)); off = sd*s*q.random()*w*(1-t*.75); base = c+off+Vector((0,0,-.10*off.length)); u = (d*q.uniform(.5,1)+sd*s*q.uniform(.4,1)+Vector((0,0,q.uniform(-.35,.45)))).normalized()*q.uniform(.10,.17); nrm = u.cross(Vector((q.gauss(0,1),q.gauss(0,1),q.gauss(0,1)))).normalized()*.0065; bm.faces.new((bm.verts.new(base-nrm),bm.verts.new(base+nrm),bm.verts.new(base+u+nrm*.3),bm.verts.new(base+u-nrm*.3)))
    mesh("nd", f, NEED); tw = 9
    for i in range(tw): t = (i+.8)/tw; c = a+(b-a)*t+Vector((0,0,-.18*L_*t*t)); [tube([tuple(c),tuple(c+sd*s*w*(1-t*.75)+d*.25+Vector((0,0,-.08)))], .008, BARK) for s in (-1,1)]
    if snow:
        for i in range(26): t = q.uniform(.05,.98); s = q.uniform(-1,1); c = a+(b-a)*t+Vector((0,0,-.18*L_*t*t))+sd*s*w*(1-t*.75)*.8; k = q.uniform(.06,.16)*(1.15-t*.5); SNC.append(ball((k*1.5,k*1.2,k*.55), SNO, loc=tuple(c+Vector((0,0,.05))), rot=(0,0,q.random()*3)))
branch((2.6,1.0,5.5),(.75,-.35,4.55),.75,5200,1); branch((2.7,.2,4.6),(1.25,-.7,3.55),.6,4200,2); branch((-2.4,1.2,5.9),(-.5,.2,5.35),.7,4600,3); branch((2.9,1.8,6.3),(.4,.9,5.9),.8,4200,4)
# ---- ground snow with drifts, plus caps on everything that would catch it ----
def gz(x, y): return .20*noise.noise(Vector((x*.45,y*.45,1)))+.07*noise.noise(Vector((x*1.6,y*1.6,3)))+.018*noise.noise(Vector((x*6,y*6,5)))+.42*math.exp(-((x-PX)**2+(y-.14)**2)/.55)
def grd(bm):
    n = 230; V = [[bm.verts.new((x,y,gz(x,y))) for x in np.linspace(-9,9,n)] for y in np.linspace(-5,16,n)]; [bm.faces.new((V[i][j],V[i][j+1],V[i+1][j+1],V[i+1][j])) for i in range(n-1) for j in range(n-1)]
mesh("ground", grd, SNO, smooth=True)
def cap(bm, sd=2):   # a thick soft lid on the lantern roof
    n, rn = 72, 14; V = []
    for k in range(rn+1):
        u = k/rn; row = []
        for j in range(n): a = 2*math.pi*j/n; hx = math.cos(math.pi/6)/math.cos((a % (math.pi/3))-math.pi/6); r = lerp(.24,.755*hx,u)*(1+.03*noise.noise(Vector((math.cos(a)*2,math.sin(a)*2,sd)))*u); rf_ = 1.18-.37*max(0,(r-.27))/.45; t_ = .20*math.sqrt(max(0,1-u**5))*(1+.5*noise.noise(Vector((math.cos(a)*1.7,math.sin(a)*1.7,u*2+sd)))); row.append(bm.verts.new((r*math.cos(a),r*math.sin(a),max(rf_,.80)+t_)))
        V.append(row)
    [bm.faces.new((V[k][j],V[k][(j+1)%n],V[k+1][(j+1)%n],V[k+1][j])) for k in range(rn) for j in range(n)]
SNC += [mesh("cap", cap, SNO, smooth=True, parent=LT), ball((.30,.30,.12),SNO,loc=(0,0,1.44),parent=LT)]; [SNC.append(ball((R.uniform(.07,.13),.07,.045),SNO,loc=(v.x,v.y,v.z+.045))) for v in hk[22::3]]; SNC.append(ball((.33,.33,.2),SNO,loc=(PX,.14,6.52)))
CLK = [mesh("cl", lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1), SNO, smooth=True).data]; bpy.data.objects.remove(bpy.data.objects["cl"])
for i in range(170): x, y = R.uniform(-3.5,3.5), R.uniform(-3.2,4); k = abs(R.gauss(0,.03))+.012; o = link(bpy.data.objects.new("cl", CLK[0])); o.location = (x,y,gz(x,y)+k*.3); o.scale = (k*1.3,k,k*.8); SNC.append(o)
IC = glass("ice", rough=.05) if "rough" in glass.__code__.co_varnames else flat("ice","#CFE6FF",.05,0,1)
for i in range(16): a = R.uniform(0,6.28); hx = math.cos(math.pi/6)/math.cos((a % (math.pi/3))-math.pi/6); L_ = R.uniform(.06,.24); SNC.append(cyl(.014,L_,IC,r2=.001,loc=(.73*hx*math.cos(a),.73*hx*math.sin(a),.78-L_/2),rot=(math.pi,0,0),parent=LT,smooth=True))
[bake(o,"scale",on(4)[:,None]*np.array([list(o.scale)])+.00001) for o in SNC]
# ---- distant forest and falling flakes ----
def tree(bm, h, q):
    for k in range(11): z = h*(.10+.082*k); r = h*.21*(1-k/11.5); [bm.faces.new((bm.verts.new((r*math.cos(a)*q.uniform(.75,1.1),r*math.sin(a)*q.uniform(.75,1.1),z-h*.05)),bm.verts.new((r*.35*math.cos(a+.28),r*.35*math.sin(a+.28),z+h*.05)),bm.verts.new((r*.35*math.cos(a-.28),r*.35*math.sin(a-.28),z+h*.05)))) for a in np.linspace(0,6.28,17)[:-1]+k*.3]; 
TR = []
for i in range(4): q = random.Random(i); o = mesh("tree", lambda bm: tree(bm, 1, q), NEED); TR.append(o.data); bpy.data.objects.remove(o)
for i in range(70): y = R.uniform(7,34); x = R.uniform(-1,1)*(4+y*.55); s = R.uniform(4,8); o = link(bpy.data.objects.new("t", R.choice(TR))); o.location = (x,y,-.1); o.scale = (s,s,s); o.rotation_euler = (0,0,R.random()*6)
FLK = flat("flk","#FFFFFF",.6,0,0,.10); fm = mesh("flake", lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1), FLK, smooth=True); FM = fm.data; bpy.data.objects.remove(fm)
for i in range(420):
    x0, y0, z0 = R.uniform(-5,5), R.uniform(-5.5,9) if i % 3 else R.uniform(-5.5,-2), R.uniform(0,8.5); vz = R.uniform(.018,.034); vx = R.uniform(-.006,.012); a, b = R.uniform(0,6), R.uniform(.03,.08); k = R.uniform(.007,.020); o = link(bpy.data.objects.new("flk", FM)); z = (z0-vz*F) % 8.5; bake(o,"location",np.stack([(x0+vx*F+5) % 10-5+.12*np.sin(F*b+a),y0+.1*np.cos(F*b+a),z],1)); ok = (np.abs(np.gradient(z)) < 1)*on(4); bake(o,"scale",(ok*k)[:,None]*np.array([[1.2,1,.9]])+.000001)
# ---- light and world: flat grey studio first, then dusk ----
W = sc.world or world('#101830', .6); nt = W.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); N = NT(nt); tc = N.n("ShaderNodeTexCoord").outputs["Generated"]; s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], tc); dusk = N.mix(N.rng(s.outputs[2], -.05, .5), lin("#5C6C9C"), lin("#0C1430")); wv = N.n("ShaderNodeValue"); N.put(bg.inputs[0], N.mix(wv.outputs[0], lin("#8A8D92"), dusk)); ws = N.n("ShaderNodeValue"); N.put(bg.inputs[1], ws.outputs[0])
moon = link(bpy.data.objects.new("moon", bpy.data.lights.new("moon","SUN"))); moon.data.color = lin("#8FB2FF")[:3]; moon.data.angle = .05; moon.rotation_euler = (-.85,.5,0); bake(moon.data,"energy",1.5*on(3)); rim = area((3.4,4.2,6.0),(0,0,2),2.4,1,"#7FA4FF"); bake(rim.data,"energy",620*on(3)); stu = area((-3.5,-5,7),(0,0,2),5,1,"#FFFFFF"); bake(stu.data,"energy",900*(1-on(3)))
nt.animation_data_create()
def pre(f):
    k = st(f)
    for m, v in CL: v.outputs[0].default_value = 1.0 if k >= 2 else 0.0
    we = next(n for n in WAX.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); we.inputs["Emission Color"].default_value = lin("#FF9A48"); we.inputs["Emission Strength"].default_value = .55 if k >= 3 else 0
    wv.outputs[0].default_value = float(k >= 3); ws.outputs[0].default_value = .62 if k >= 3 else .55; PANE.node_tree.nodes; fl_ = bpy.data.objects.get("fogbox"); (setattr(fl_,"hide_render",k < 4) if fl_ else None)
    for c in bpy.data.cameras: c.dof.use_dof = k >= 5
    sc.render.use_motion_blur = f not in CUTS and f+1 not in CUTS
# ---- one slow camera, so only the step changes ----
def orb(a, r, z, tz, x=0): a = math.radians(a); return (r*math.sin(a),-r*math.cos(a),z),(x,0,tz)
shot("hero",0,GREY,lambda u,f:(*orb(-20+13*u,6.4-.7*ease(u),2.35,2.72),0,44),.5)
shot("build",GREY,FULL,lambda u,f:(*orb(-14+30*u,6.9-.3*u,2.55,2.70),0,43),.5)
shot("full",FULL,END,lambda u,f:(*orb(20-26*ease(u),6.1-1.7*ease(u*1.05),2.35-.15*u,2.70-.22*ease(u)),0,45),.45)
sc.eevee.shadow_pool_size = "1024"; render(OUT, JOBS, pre)
