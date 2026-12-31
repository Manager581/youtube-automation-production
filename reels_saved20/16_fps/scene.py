"""Reel 16: a night city chase. One messy version and five honest fixes, timed for real."""
import sys, os; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "../kit"), os.path.dirname(os.path.abspath(__file__))]
import bl; from extra import *; from run import *
OUT, JOBS = start(END, exposure=.35); sc = bl.sc; R = random.Random(6); F = np.arange(END+1); world("#1A2048", .75); V = .42; BL = 15.0
fogc = "#241C48"
def fogm(m, N, p, o, near=30, far=190, top=.92): d = N.n("ShaderNodeCameraData").outputs["View Distance"]; e = N.n("ShaderNodeEmission"); e.inputs[0].default_value = lin(fogc); x = N.n("ShaderNodeMixShader"); N.put(x.inputs[0], N.rng(d,near,far,0,top)); N.t.links.new(p.outputs[0],x.inputs[1]); N.t.links.new(e.outputs[0],x.inputs[2]); N.t.links.new(x.outputs[0],o.inputs[0]); return m
def paint(name, col, rough=.4, metal=0, coat=0, emit=0): m, N, p, o = material(name); p.inputs["Base Color"].default_value = lin(col); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal; p.inputs["Coat Weight"].default_value = coat; p.inputs["Emission Color"].default_value = lin(col); p.inputs["Emission Strength"].default_value = emit; return fogm(m,N,p,o)
# street
m, N, p, o = material("road"); P = N.n("ShaderNodeNewGeometry").outputs["Position"]; s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0],P); ax = N.m("ABSOLUTE",s.outputs[0]); n = N.noise(P,.35,5); dash = N.m("MULTIPLY", N.m("LESS_THAN", N.m("ABSOLUTE", N.m("SUBTRACT", ax, 2.6)), .07), N.m("LESS_THAN", N.m("FRACT", N.m("DIVIDE",s.outputs[1],7.5)), .45)); mid = N.m("LESS_THAN", N.m("ABSOLUTE", N.m("SUBTRACT", ax, .14)), .05); ln_ = N.m("MAXIMUM",dash,mid); cw = N.m("MULTIPLY", N.m("MULTIPLY", N.m("LESS_THAN", N.m("FRACT", N.m("DIVIDE",s.outputs[0],1.0)), .5), N.m("LESS_THAN",ax,5.2)), N.m("LESS_THAN", N.m("ABSOLUTE", N.m("SUBTRACT", N.m("FRACT", N.m("DIVIDE",s.outputs[1],BL*4)), .5)), .02)); ln_ = N.m("MAXIMUM",ln_,cw); N.put(p.inputs["Base Color"], N.mix(ln_, N.mix(n,lin("#15161C"),lin("#22242C")), lin("#E8E4D4"))); N.put(p.inputs["Roughness"], N.rng(N.noise(P,.22,6,.6),.42,.60,.07,.42)); N.put(p.inputs["Normal"], N.bump(N.noise(P,22,3),.10,.01)); fogm(m,N,p,o); box((11.6,520,.1),m,loc=(0,200,-.05)); WALK = paint("walk","#3A3A46",.8); [box((3.2,520,.26),WALK,loc=(q*7.4,200,.05)) for q in (-1,1)]
WALLS = [paint(f"w{i}",c,.75) for i, c in enumerate(("#4A3A55","#2F3E5C","#5A4048","#33485A","#443650"))]; TRIM = paint("trim","#1A1A26",.6); WINS = [paint(f"wn{i}",c,.3,0,0,e) for i, (c, e) in enumerate((("#FFC26A",2.6),("#8FD0FF",1.6),("#1C2436",0),("#FF9A58",2.0)))]; SHOPS = [paint(f"sh{i}",c,.5,0,0,e) for i, (c, e) in enumerate((("#E08A3C",.5),("#3A7FB0",.35),("#A83C68",.4),("#D8B060",.5)))]; NEONS = [paint(f"nn{i}",c,.4,0,0,2.6) for i, c in enumerate(("#FF2E88","#22E0FF","#FFB020","#8A5CFF","#3BFF9C"))]
STAGE = [set() for _ in range(6)]; EXTRA = []
def building(i, q, full):
    """one block; full = every ledge, frame and pipe modelled. Returns joined mesh"""
    r = random.Random(i*2+(q > 0)); w, d, h = r.uniform(7,9), BL-1.4, r.uniform(11,30); bm = bmesh.new(); mats = [WALLS[r.randrange(5)],TRIM]+WINS+[NEONS[r.randrange(5)]]+SHOPS
    def b(cx, cy, cz, sx, sy, sz, mi, sub=0):
        g = bmesh.ops.create_cube(bm, size=1); vs = g["verts"]; [setattr(v,"co",Vector((v.co.x*sx+cx,v.co.y*sy+cy,v.co.z*sz+cz))) for v in vs]; fs = {f_ for v in vs for f_ in v.link_faces}; [setattr(f_,"material_index",mi) for f_ in fs]
        if sub: es = list({e for v in vs for e in v.link_edges}); bmesh.ops.subdivide_edges(bm, edges=es, cuts=sub, use_grid_fill=True)
    b(q*w/2,0,h/2,w,d,h,0); fx = 0
    for k in range(int((h-3.5)/2.6)):
        z = 4.4+k*2.6; b(-q*.0,0,z-1.05,.24,d,.12,1)
        for j in range(5): y = -d/2+(j+.5)*d/5; mi = 2+r.choice((0,0,1,2,2,2,3)); b(-q*.03,y,z,.10,1.5,1.6,mi); (([b(-q*.09,y+a*.8,z,.10,.10,1.8,1,3) for a in (-1,0,1)],[b(-q*.09,y,z+a*.85,.10,1.7,.10,1,3) for a in (-1,0,1)],b(-q*.22,y,z-.95,.42,1.9,.09,1,3),[b(-q*.40,y+c*.16,z-.68,.03,.03,.5,1,1) for c in range(-5,6)]) if full else None)
    [(b(-q*.05,-d/2+(j+.5)*d/4,1.6,.12,d/4*.84,2.4,7+r.randrange(4)), b(-q*.06,-d/2+j*d/4,1.6,.2,.22,3.0,1)) for j in range(4)]; b(-q*.55,0,3.05,1.1,d*.9,.12,6); b(-q*.62,r.uniform(-4,4),r.uniform(5.5,9),1.0,.16,3.2,6); me = bpy.data.meshes.new("bld"); bm.to_mesh(me); bm.free(); [me.materials.append(x) for x in mats]; return me
# cars: body, glass, wheels, lights
CARS = [paint(f"c{i}",c,.22,.3,1) for i, c in enumerate(("#D6283A","#E8E8F0","#1F6FE0","#F0B020","#22252E","#2FA86A"))]; GL = paint("glass","#0A0E18",.05,.2,1); TIRE = paint("tire","#0C0C10",.8); RIM = paint("rim","#B8BCC8",.25,1); HEAD = paint("head","#FFF0CC",.3,0,0,9); TAIL = paint("tail","#FF0A14",.3,0,0,3.2)
def carmesh(ci, lod):
    seg, objs = (64 if lod == 0 else 10), []; T = null("tmp"); body = loft([(-2.2,.72,.22,.62),(-2.1,.88,.32,.62),(-1.2,.93,.36,.62),(.4,.94,.35,.60),(1.6,.90,.29,.55),(2.15,.76,.20,.50),(2.25,.55,.12,.48)], CARS[ci], axis="y", pw=4.5, seg=seg, parent=T); cab = loft([(-1.75,.60,.10,.96),(-1.2,.72,.30,1.05),(-.3,.74,.36,1.10),(.45,.70,.26,1.03),(1.05,.62,.07,.90)], GL, axis="y", pw=4, seg=seg, parent=T); roof = loft([(-1.15,.60,.05,1.39),(-.2,.63,.05,1.44),(.2,.58,.04,1.36)], CARS[ci], axis="y", pw=4, seg=seg, parent=T); objs = [body,cab,roof]
    for x in (-.88,.88):
        for y in (-1.38,1.42): objs += [cyl(.36,.24,TIRE,loc=(x,y,.36),rot=(0,math.pi/2,0),seg=seg,smooth=True), cyl(.24,.26,RIM,loc=(x,y,.36),rot=(0,math.pi/2,0),seg=seg,smooth=True)]
        objs += [box((.42,.08,.13),HEAD,loc=(x*.68,2.16,.62),bevel=.02 if lod == 0 else 0), box((.50,.06,.11),TAIL,loc=(x*.66,-2.2,.74),bevel=.02 if lod == 0 else 0)]
    if lod == 0:
        for o_ in objs[:3]: s_ = o_.modifiers.new("s","SUBSURF"); s_.levels = s_.render_levels = 2
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); mats = []
    for o_ in objs:
        e = o_.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e); me.transform(o_.matrix_world); mt = o_.data.materials[0]; (mats.append(mt) if mt not in mats else None); [setattr(q,"material_index",mats.index(mt)) for q in me.polygons]; bm.from_mesh(me)
    out = bpy.data.meshes.new("car"); bm.to_mesh(out); bm.free(); [out.materials.append(x) for x in mats]; [setattr(q,"use_smooth",True) for q in out.polygons]; [bpy.data.objects.remove(o_) for o_ in objs+[T]]; return out
HI, LO = [carmesh(i,0) for i in range(6)], [carmesh(i,1) for i in range(6)]
NB = 30; BHI = {(i % 6,q): building(i % 6, q, True) for i in range(6) for q in (-1,1)}; BLO = {(i,q): building(i, q, False) for i in range(6) for q in (-1,1)}
def put(me, loc, rz=0): o = link(bpy.data.objects.new(me.name, me)); o.location = loc; o.rotation_euler = (0,0,rz); return o
UNIQ, SHARE, BLD = [], [], []
for i in range(NB):
    for q in (-1,1): loc = (q*9.0,-30+i*BL,0); a = put(BHI[(i % 6,q)].copy(), loc); b_ = put(BHI[(i % 6,q)], loc); c = put(BLO[(i % 6,q)], loc); BLD.append((a,b_,c,loc[1]))
hy = 8+V*F; hx = 1.4+2.5*(.5+.5*np.sin(F*.045-1.2)); LN = {-1:(-3.9,-1.4),1:(1.4,3.9)}; TRAF = []
def ytraf(i): return None
for i in range(64):
    q = 1 if i % 2 else -1; ln = LN[q][i//2 % 2]; ci = R.randrange(6); yy_ = -20+i*5.4+(V*(.80,.70)[i//2 % 2])*F; 
    if q > 0 and (np.abs(yy_-hy) < 7.0)[np.abs(LN[q][i//2 % 2]-hx) < 2.15].any(): continue
    y0 = -20+i*(5.4 if q > 0 else 10.4)+R.uniform(-1.0,1.0); li = i//2 % 2; v = (V*.80,V*.70)[li] if q > 0 else (-V*.52,-V*.62)[li]; a = put(HI[ci].copy(),(ln,0,0),0 if q > 0 else math.pi); b_ = put(HI[ci],(ln,0,0),0 if q > 0 else math.pi); c = put(LO[ci],(ln,0,0),0 if q > 0 else math.pi); y = y0+v*F; [bake(o_,"location",np.stack([F*0+ln,y,F*0],1)) for o_ in (a,b_,c)]; TRAF.append((a,b_,c,y))
# hero car weaves through
hy = 8+V*F; hx = 1.4+2.5*(.5+.5*np.sin(F*.045-1.2)); HERO = put(HI[0],(0,0,0)); bake(HERO,"location",np.stack([hx,hy,F*0],1)); bake(HERO,"rotation_euler",np.stack([F*0,.05*np.gradient(np.gradient(hx))*60,-np.arctan2(np.gradient(hx),V)*1.1],1)); cx = -1.4+0*F
hl = []
for q in (-1,1): l = link(bpy.data.objects.new("hl", bpy.data.lights.new("hl","SPOT"))); l.data.energy = 900; l.data.spot_size = 1.0; l.data.color = (1,.92,.75); l.data.shadow_soft_size = .05; l.parent = HERO; l.location = (q*.6,2.3,.62); l.rotation_euler = (math.radians(82),0,0); hl.append(l)
LAMPS, POLE = [], paint("pole","#20222C",.4,.6)
for i in range(60):
    q = 1 if i % 2 else -1; y = -28+i*7.5; cyl(.07,6.4,POLE,loc=(q*6.0,y,3.2),seg=12); box((1.5,.10,.10),POLE,loc=(q*5.3,y,6.4)); box((.6,.24,.07),HEAD,loc=(q*4.7,y,6.33)); l = link(bpy.data.objects.new("lamp", bpy.data.lights.new("lamp","POINT"))); l.location = (q*4.6,y,6.1); l.data.energy = 520; l.data.color = lin("#FFC27A" if i % 3 else "#FF7AB8")[:3]; l.data.shadow_soft_size = .12; LAMPS.append((l,y))
moon = link(bpy.data.objects.new("moon", bpy.data.lights.new("moon","SUN"))); moon.data.energy = .8; moon.data.color = (.55,.62,1); moon.rotation_euler = (.6,.45,0)
camy = lambda f: hy[min(max(f,0),END)]
shot("chase",0,END,lambda u,f:((.9*math.sin(f*.017)+1.2,camy(f)-9.6,3.35+.5*math.sin(f*.023)),(float(hx[min(max(f,0),END)])*.55,camy(f)+7,-.45),1.2*math.sin(f*.03),27))
def stage(f): return 0 if f < 40 else 5 if f < S0 else min(5,(f-S0)//SEG)
def setup(k, f):
    """k = how many fixes are applied (0-5). Every fix is a real scene change"""
    y = camy(f)-9.6
    for a, b_, c, by in BLD: far = by-y > 60; seen = -12 < by-y < 185 if k >= 4 else True; w = 0 if k < 1 else 2 if (k >= 3 and far) else 1; [setattr(o_,"hide_render",not (seen and i == w)) for i, o_ in enumerate((a,b_,c))]
    for a, b_, c, yy in TRAF: d = float(yy[min(f,END)])-y; seen = -8 < d < 170 if k >= 4 else True; w = 0 if k < 1 else 2 if (k >= 3 and d > 34) else 1; [setattr(o_,"hide_render",not (seen and i == w)) for i, o_ in enumerate((a,b_,c))]
    for l, ly in LAMPS: d = ly-y; l.data.use_shadow = k < 2 or (0 < d < 26); l.hide_render = k >= 4 and not (-14 < d < 120)
    sc.eevee.taa_render_samples = SAM if k < 5 else max(1,SAM//2); sc.eevee.use_raytracing = True; sc.eevee.ray_tracing_options.resolution_scale = "2" if k >= 5 else "1"
SAM = sc.eevee.taa_render_samples; sc.eevee.shadow_pool_size = "1024"; sc.render.use_motion_blur = False
def tris(k, f):
    setup(k, f); bpy.context.view_layer.update(); n, u = 0, set()
    for o_ in sc.objects:
        if o_.type == "MESH" and not o_.hide_render: t = sum(len(p_.vertices)-2 for p_ in o_.data.polygons); n += t; u.add(o_.data.name)
    return n, len(u), sum(1 for o_ in sc.objects if o_.type == "LIGHT" and not o_.hide_render and o_.data.use_shadow)
if __name__ == "__main__":
    if JOBS.startswith("bench"):
        # wait until nothing else heavy is running, and repeat a stage if something started during it
        import subprocess
        def busy(): return sum(1 for l in subprocess.run(["ps","-axo","command"],capture_output=True,text=True).stdout.split("\n") if ("--background --python" in l and "MacOS/Blender" in l) or "kit/assemble.py" in l) > 1
        # each stage: warm up, then time 5 renders of different frames without saving; report the median
        sc.render.resolution_percentage = 50; res = []; fs = [120,230,340,450,560,640]; T_ = {k: {f: [] for f in fs} for k in range(6)}; sc.camera = CAMS[0][2]
        def one(k, f): sc.frame_set(f); setup(k, f); t = time.perf_counter(); bpy.ops.render.render(write_still=False); return (time.perf_counter()-t)*1000
        [one(k, f) for k in range(6) for f in fs[:2]]            # warm up shaders and memory, not counted
        for rnd in range(3):                                      # every stage sees the same six frames, order reversed each round
            for k in (range(6) if rnd % 2 == 0 else range(5,-1,-1)):
                while True:
                    while busy(): time.sleep(1)
                    one(k, fs[0]); got = [one(k, f) for f in fs]
                    if not busy(): break
                    print("busy, repeating", rnd, k, flush=True)
                [T_[k][f].append(g) for f, g in zip(fs, got)]
        med = lambda q: sorted(q)[len(q)//2]; tc = lambda me: sum(len(p_.vertices)-2 for p_ in me.polygons)
        for k in range(6):
            per = [med(T_[k][f]) for f in fs]; inf = [tris(k, f) for f in fs]; rounds = [sum(T_[k][f][r] for f in fs)/6 for r in range(3)]
            res.append(dict(stage=k,ms=round(sum(per)/6,1),rounds=[round(x,1) for x in rounds],info=[med([q[c_] for q in inf]) for c_ in range(3)])); print("BENCH", res[-1], flush=True)
        extra = dict(car_hi=tc(HI[0]),car_lo=tc(LO[0]),bld_hi=med([tc(m_) for m_ in BHI.values()]),bld_lo=med([tc(m_) for m_ in BLO.values()]),lamps=len(LAMPS),samples=SAM); print("EXTRA", extra, flush=True)
        json.dump(dict(stages=res,**extra), open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"bench.json"),"w"))
    else: render(OUT, JOBS, lambda f: setup(stage(f), f))
