"""Reel 13: one fox, one walk, ten animation styles."""
import sys, os; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "../kit"), os.path.dirname(os.path.abspath(__file__))]
import bl; from extra import *; from run import *
OUT, JOBS = start(END, exposure=0); sc = bl.sc; R = random.Random(12); F = np.arange(END+1); V = .0345
VT = (sc.view_settings.view_transform, sc.view_settings.look); MS = []
def mk(name, c, rough=.6, sheen=0, sh=(.60,.50,.72), glow_=0):
    """one paint that can be lit, two-tone or flat"""
    m, N, p, o = material(name); P = N.n("ShaderNodeTexCoord").outputs["Object"]; vt, vf, vb = [N.n("ShaderNodeValue") for _ in range(3)]; n = N.noise(P, 7, 5, .6); n2 = N.noise(P, 38, 3, .6); vo = N.n("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 5; N.put(vo.inputs["Vector"], P)
    N.put(p.inputs["Base Color"], N.mix(N.m("MULTIPLY", n, .35), lin(c), lin("#FFFFFF" if glow_ else c))); p.inputs["Roughness"].default_value = rough; p.inputs["Sheen Weight"].default_value = sheen; p.inputs["Subsurface Weight"].default_value = .12; p.inputs["Subsurface Radius"].default_value = (.12,.06,.03); b = N.n("ShaderNodeBump"); b.inputs["Distance"].default_value = .03; N.put(b.inputs["Height"], N.m("ADD", N.m("MULTIPLY", n, 1.1), N.m("ADD", N.m("MULTIPLY", n2, .25), N.m("MULTIPLY", vo.outputs["Distance"], .7)))); N.put(b.inputs["Strength"], vb.outputs[0]); N.put(p.inputs["Normal"], b.outputs[0])
    d = N.n("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (1,1,1,1); sr = N.n("ShaderNodeShaderToRGB"); N.t.links.new(d.outputs[0], sr.inputs[0]); lit = N.m("GREATER_THAN", N.n("ShaderNodeRGBToBW").outputs[0], .86); N.t.links.new(sr.outputs[0], lit.node.inputs[0].links[0].from_node.inputs[0]); L = lin(c); et = N.n("ShaderNodeEmission"); N.put(et.inputs[0], N.mix(lit, (L[0]*sh[0],L[1]*sh[1],L[2]*sh[2],1), L)); ef = N.n("ShaderNodeEmission"); ef.inputs[0].default_value = L
    x1, x2 = N.n("ShaderNodeMixShader"), N.n("ShaderNodeMixShader"); N.put(x1.inputs[0], vt.outputs[0]); N.t.links.new(p.outputs[0], x1.inputs[1]); N.t.links.new(et.outputs[0], x1.inputs[2]); N.put(x2.inputs[0], vf.outputs[0]); N.t.links.new(x1.outputs[0], x2.inputs[1]); N.t.links.new(ef.outputs[0], x2.inputs[2]); N.t.links.new(x2.outputs[0], o.inputs[0]); MS.append((p, vt, vf, vb, rough, sheen)); return m
OR, WH, DK, NO, PK = mk("orange","#EE6A1E",.6,.12), mk("white","#FFF3E2",.6,.12), mk("dark","#4A2A24",.6,.3), mk("nose","#1C1418",.22), mk("ear","#F7B7A0",.6)
GR, GR2, PA, TK, LF1, LF2, HL1, HL2, CL, RD, ST = mk("grass","#7CC15A",.8), mk("grass2","#5FA84C",.8), mk("path","#E8C68A",.85), mk("trunk","#8A5A3C",.8), mk("leaf1","#F2A93B",.7), mk("leaf2","#E4703A",.7), mk("hill1","#9BD3A6",.9), mk("hill2","#BFE3D6",.9), mk("cloud","#FFFFFF",.9), mk("cap","#E5423D",.4), mk("stone","#B8B4C4",.7)
FOX, ALL = [], []
def reg(o, fox=False): ALL.append(o); (FOX.append(o) if fox else None); return o
# ---- fox, walking toward +x ----
B = null("bodyn"); w = 2*math.pi*F/CYC; bob = .022*np.cos(2*w); bake(B,"location",np.stack([F*0,F*0,1.0+bob],1)); bake(B,"rotation_euler",np.stack([.035*np.sin(w),.02*np.sin(2*w+.6),F*0],1))
reg(loft([(-.78,.03,.04,.04),(-.72,.12,.13,.03),(-.60,.19,.20,.02),(-.42,.232,.25,.0),(-.1,.225,.235,.0),(.2,.245,.27,-.01),(.45,.23,.275,.0),(.62,.16,.21,.05),(.70,.06,.09,.08)], OR, axis="x", parent=B, pw=2, seg=48), 1)
reg(ball((.20,.19,.23),WH,loc=(.52,0,-.07),parent=B),1); reg(loft([(-.3,.02,.02,-.20),(-.1,.14,.07,-.20),(.25,.17,.08,-.225),(.5,.13,.08,-.18)], WH, axis="x", parent=B, pw=2),1)
[reg(ball((.215-.012*i,.195-.008*i,.215-.010*i),OR,loc=(.50+.075*i,0,.10+.085*i),parent=B),1) for i in range(5)]; [reg(ball((.15,.15,.17),WH,loc=(.63+.055*i,0,.02+.08*i),parent=B),1) for i in range(4)]
H = null("head", B, (.88,0,.60)); H.scale = (1.2,1.2,1.2); bake(H,"rotation_euler",np.stack([.05*np.sin(w),.05*np.sin(2*w+1.2),.06*np.sin(w*.5)],1))
reg(ball((.30,.315,.285),OR,loc=(0,0,.02),parent=H),1); reg(loft([(.10,.20,.17,-.05),(.28,.135,.115,-.075),(.44,.075,.07,-.09),(.53,.035,.04,-.085)], OR, axis="x", parent=H, pw=2),1); reg(loft([(.05,.19,.10,-.13),(.26,.125,.075,-.13),(.44,.068,.045,-.125),(.52,.03,.03,-.115)], WH, axis="x", parent=H, pw=2),1); reg(ball((.055,.06,.05),NO,loc=(.545,0,-.06),parent=H),1)
for q in (-1,1):
    reg(ball((.17,.10,.15),WH,loc=(.05,q*.215,-.10),parent=H),1); reg(ball((.052,.036,.076),NO,loc=(.215,q*.205,.06),parent=H),1); reg(ball((.017,.014,.022),WH,loc=(.250,q*.232,.092),parent=H),1)
    e = null("ear", H, (-.06,q*.18,.22)); e.rotation_euler = (-q*.22,-.12,0); reg(loft([(-.04,.075,.125,0),(.10,.055,.10,0),(.22,.035,.066,0)], OR, axis="z", parent=e, pw=2),1); reg(loft([(.215,.036,.068,0),(.30,.018,.036,0),(.36,.004,.006,0)], DK, axis="z", parent=e, pw=2),1); reg(loft([(.0,.012,.07,0),(.12,.01,.055,0),(.22,.004,.02,0)], PK, axis="z", parent=e, pw=2, loc=(.062,q*.0,.0)),1)
L1, L2 = .43, .47
for nm, hx, ph, fr_ in (("RL",-.50,0,0),("FL",.42,.25,1),("RR",-.50,.5,0),("FR",.42,.75,1)):
    q = -1 if nm[1] == "R" else 1; u = (F/CYC+ph) % 1; du = .62; k = np.clip((u-du)/(1-du),0,1); fx = np.where(u < du, .29-.58*u/du, -.29+.58*(k*k*(3-2*k))); fz = np.where(u < du, 0, .19*np.sin(math.pi*k))+.075; hz = .86; hy = q*.135
    dx, dz = fx-0*F, fz-(hz+bob); d = np.minimum(np.hypot(dx,dz), L1+L2-.004); a0 = np.arctan2(-dx,-dz); ca = np.arccos(np.clip((L1**2+d**2-L2**2)/(2*L1*d),-1,1)); cb = np.arccos(np.clip((L1**2+L2**2-d**2)/(2*L1*L2),-1,1)); s = -1 if fr_ else 1; A = a0+s*ca; K_ = -s*(math.pi-cb)
    h = null("hip", None); bake(h,"location",np.stack([F*0+hx,F*0+hy,hz+bob],1)); bake(h,"rotation_euler",np.stack([F*0,A,F*0],1)); kn = null("knee", h, (0,0,-L1)); bake(kn,"rotation_euler",np.stack([F*0,K_,F*0],1)); ft = null("paw", kn, (0,0,-L2)); bake(ft,"rotation_euler",np.stack([F*0,-(A+K_)+np.where(u < du,0,.6*np.sin(math.pi*k)),F*0],1))
    reg(loft([(-L1-.02,.062,.066,0),(-.25,.085,.10,0),(-.05,.115,.16,0),(.10,.10,.15,0),(.18,.04,.06,0)], OR, axis="z", parent=h, pw=2),1); reg(loft([(-.20,.053,.053,0),(.0,.062,.066,0),(.05,.03,.03,0)], OR, axis="z", parent=kn, pw=2),1); reg(loft([(-L2-.02,.054,.054,0),(-.18,.055,.056,0)], DK, axis="z", parent=kn, pw=2),1); reg(ball((.105,.068,.055),DK,loc=(.04,0,-.02),parent=ft),1)
NT_ = 22
for i in range(NT_):
    t = i/(NT_-1); s = t*1.12; r = .055+.155*math.sin(math.pi*min(1,t*1.02))**.75*(1-.18*t) if t < 1 else .05; an = 2.62+.55*np.sin(w-2.2*t)*t-.75*t; 
    if i == 0: px, pz = -.64+0*F, 1.05+bob
    else: px, pz = px+1.12/(NT_-1)*np.cos(an), pz+1.12/(NT_-1)*np.sin(an)*.75
    o = reg(ball((r,r*.92,r),WH if t > .72 else OR),1); bake(o,"location",np.stack([px,.05*np.sin(w-1.5*t)*t+0*F,pz],1))
# ---- the park scrolls past underneath ----
def belt(o, x0, span, spin=False): bake(o,"location",np.stack([(x0-V*F+span/2) % span-span/2, F*0+o.location.y, F*0+o.location.z],1)); return reg(o)
reg(box((60,60,.2),GR,loc=(0,18,-.1))); reg(box((60,2.3,.06),PA,loc=(0,-.05,.0)))
for i in range(13): x = -13+i*2; g = null("tree"); g.location = (0,R.uniform(3.4,8),0); s = R.uniform(.85,1.35); reg(cyl(.13*s,1.7*s,TK,r2=.09*s,loc=(0,0,.85*s),parent=g,smooth=True)); lf = R.choice((LF1,LF2,LF1)); [reg(ball((a*s,a*s*.9,a*s*.9),lf,loc=(dx*s,dy*s,z*s),parent=g)) for a, dx, dy, z in ((.72,0,0,2.15),(.52,-.5,.1,1.9),(.52,.5,-.1,1.95),(.48,.1,-.1,2.7))]; bake(g,"location",np.stack([(x+R.uniform(-.6,.6)-V*F+13) % 26-13,F*0+g.location.y,F*0],1))
for i in range(16): y = R.choice((-1,1)); belt(ball((R.uniform(.09,.2),.12,R.uniform(.07,.13)),ST,loc=(0,1.45 if y > 0 else -1.5,.04)), -8+i, 16)
for i in range(9): g = null("mush"); s = R.uniform(.7,1.2); reg(cyl(.05*s,.2*s,WH,loc=(0,0,.1*s),parent=g,smooth=True)); reg(ball((.15*s,.15*s,.10*s),RD,loc=(0,0,.22*s),parent=g)); [reg(ball((.025,.025,.015),WH,loc=(.09*s*math.cos(a),.09*s*math.sin(a)-.02,.29*s),parent=g)) for a in (0,2,4)]; bake(g,"location",np.stack([(-8+i*1.8+R.uniform(-.4,.4)-V*F+8.1) % 16.2-8.1,F*0+R.choice((1.9,2.3,-1.7,-1.95)),F*0],1))
for i in range(40): s = R.uniform(.12,.24); o = mesh("tuft", lambda bm: [bm.faces.new((bm.verts.new((a*.5-.035,0,0)),bm.verts.new((a*.5+.035,0,0)),bm.verts.new((a*1.1,0,1)))) for a in (-.3,0,.3)], GR2, loc=(0,R.choice((-1,1))*R.uniform(1.4,2.6),0)); o.scale = (s,s,s); belt(o, -8+i*.4, 16)
for i, (x, y, r, h, m) in enumerate(((-9,24,9,4.6,HL1),(5,26,11,5.6,HL1),(17,24,8,4.2,HL1),(-16,34,13,8.5,HL2),(4,38,12,10,HL2),(20,36,14,8,HL2))): reg(ball((r,3,h),m,loc=(x,y,-.6)))
for i in range(5): g = null("cl"); [reg(ball((a,.4,a*.7),CL,loc=(dx,0,dz),parent=g)) for a, dx, dz in ((1.0,0,0),(.7,-1,-.15),(.75,1,-.12),(.6,.4,.45))]; bake(g,"location",np.stack([(-14+i*6.2-V*.55*F+15.5) % 31-15.5,F*0+22,F*0+8.6+(i % 3)*1.5],1))
for i in range(26):
    o = reg(slab([(-.06,0),(0,-.035),(.07,0),(0,.035)],.006,LF1 if i % 2 else LF2)); x0, y0, z0 = R.uniform(-3,3), R.uniform(-1.4,3), R.uniform(0,4); vz = R.uniform(.010,.02); a = R.uniform(0,6); bake(o,"location",np.stack([(x0-V*1.4*F+3.2) % 6.4-3.2,y0+.1*np.sin(F*.07+a),(z0-vz*F) % 4],1)); bake(o,"rotation_euler",np.stack([F*.06+a,F*.045,F*.02+a],1))
# ---- outlines and a faceted twin of every mesh ----
OUTL = bpy.data.materials.new("outl"); OUTL.use_nodes = True; OUTL.use_backface_culling = True; OUTL.use_backface_culling_shadow = True; t_ = OUTL.node_tree; t_.nodes.clear(); e_, o_ = t_.nodes.new("ShaderNodeEmission"), t_.nodes.new("ShaderNodeOutputMaterial"); e_.inputs[0].default_value = lin("#2A1420"); t_.links.new(e_.outputs[0], o_.inputs[0]); SOL, HI, LO = [], {}, {}
for o in ALL: me = o.data; (me.materials.append(OUTL) if len(me.materials) == 1 else None); s = o.modifiers.new("ol","SOLIDIFY"); s.thickness = .020 if o in FOX else .032; s.offset = 1; s.use_flip_normals = True; s.material_offset = 1; s.use_rim = False; SOL.append((s, o in FOX))
seen = {}
for o in ALL:
    me = o.data; HI[o] = me
    if me.name not in seen:
        t = bpy.data.objects.new("tmp", me); bl.sc.collection.objects.link(t); n = len(me.polygons)
        if n > 60: d = t.modifiers.new("d","DECIMATE"); d.ratio = max(.012, min(.5, (64 if o in FOX else 42)/n))
        bpy.context.view_layer.update(); lo = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); [setattr(p_,"use_smooth",False) for p_ in lo.polygons]; bpy.data.objects.remove(t); seen[me.name] = lo
    LO[o] = seen[me.name]
# ---- real strands for the movie look ----
FUR = []
for o in FOX:
    mt = o.data.materials[0].name
    if mt not in ("orange","white") or len(o.data.polygons) < 60: continue
    ar = sum(p_.area for p_ in o.data.polygons)*abs(o.scale[0]*o.scale[2]); m_ = o.modifiers.new("fur","PARTICLE_SYSTEM"); q = o.particle_systems[0].settings; q.type = "HAIR"; q.count = int(min(16000, 11000*ar**.9+500)); q.hair_length = .032; q.hair_step = 3; q.use_advanced_hair = True; q.object_align_factor = (-.012,0,-.006); q.brownian_factor = .004; q.factor_random = .004; q.root_radius = .35; q.tip_radius = .05; q.radius_scale = .010; q.material = 1; q.display_step = 3; q.render_step = 3; FUR.append(m_)
# ---- light and sky per look ----
W = world("#BFE3FF", 1); wb = next(n for n in W.node_tree.nodes if n.type == "BACKGROUND"); SKY = ["#A9D6EE","#8FD0F5","#8FD0F5","#A9DDF3","#F6E6B8","#FFC58A","#A8C8F5","#EAF3F5","#8FCBF2","#0A0A1E"]
sun = link(bpy.data.objects.new("sun", bpy.data.lights.new("sun","SUN"))); sun.rotation_euler = (.72,-.38,.25); key = area((2.6,-4.4,4.6),(.2,0,1),2.2,1,"#FFE3BE"); rim = area((-3.4,3.4,3.6),(0,0,1.1),1.8,1,"#FFB877"); fil = area((-4,-5,2.6),(0,0,1),4,1,"#BFD6FF")
LG = {0:(3.0,230,60,150,1.05),1:(3.4,0,0,0,.35),5:(3.4,150,520,90,.85),6:(4.4,80,80,120,1.05)}; cur = [None]
def pre(f):
    s = style(min(f,END-1)); sc.render.use_motion_blur = False
    if cur[0] == s: return
    cur[0] = s; md = MODE[s]; g = LG.get(s, LG[1]); sc.view_settings.view_transform = VT[0] if md == 0 else "Standard"
    try: sc.view_settings.look = VT[1] if md == 0 else "None"
    except TypeError: pass
    for p, vt, vf, vb, r0, sh in MS: vt.outputs[0].default_value = float(md == 1); vf.outputs[0].default_value = float(md == 2); vb.outputs[0].default_value = {0:.75,5:.12}.get(s,0); p.inputs["Roughness"].default_value = min(1,r0+.12) if s == 0 else r0; p.inputs["Sheen Weight"].default_value = sh if s == 5 else 0
    for m, fx in SOL: m.show_render = s in (1,2) or (s in (4,)); m.thickness = (.020 if fx else .030)*(1.45 if s == 4 else 1.7 if s == 2 else 1)
    for m in FUR: m.show_render = s == 5
    for o in ALL: o.data = LO[o] if s == 6 else HI[o]
    wb.inputs[0].default_value = lin(SKY[s]); wb.inputs[1].default_value = g[4] if md == 0 else 1.0; sun.data.energy = g[0]; key.data.energy = g[1]; rim.data.energy = g[2]; fil.data.energy = g[3]; sun.data.angle = .12 if s == 5 else .02; sun.data.color = lin("#FFD2A0")[:3] if s == 5 else (1,1,1)
    for c in bpy.data.cameras: c.dof.use_dof = s in (0,5)
shot("walk",0,END,lambda u,f:((1.55,-6.6,1.75),(.16,0,1.30),0,36.5),.35)
sc.eevee.shadow_pool_size = "1024"; render(OUT, JOBS, pre)
