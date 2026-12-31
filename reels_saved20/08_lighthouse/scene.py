"""Reel 08: a lighthouse storm lit in 8 steps. Levels: 0 flat, 1 moon, 2 shadows, 3 blue fill, 4 windows, 5 beam, 6 fog, 7 wet, 8 lightning"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../kit"))
import bl; from bl import *; from nature import *
END = 870; A = sys.argv[sys.argv.index("--")+1:]; sys.argv = sys.argv[:sys.argv.index("--")+1]+A[:3]+["x"]; OUT, _ = start(END, exposure=.55); JOBS = A[3:]; sc = bl.sc; W = world("#0A1420", 1); Nw = NT(W.node_tree); bg = next(n for n in W.node_tree.nodes if n.type == "BACKGROUND")
g = Nw.n("ShaderNodeTexCoord").outputs["Generated"]; s = Nw.n("ShaderNodeSeparateXYZ"); Nw.put(s.inputs[0], g); mp = Nw.n("ShaderNodeMapping"); Nw.put(mp.inputs[0], g); mp.inputs["Scale"].default_value = (1,1,2.6); cl = Nw.noise(mp.outputs[0], 2.1, 8, .6)
Nw.put(bg.inputs[0], Nw.mix(Nw.rng(cl, .35, .7), Nw.mix(Nw.rng(s.outputs[2], 0, .5), lin("#3E6A88"), lin("#0D2036")), lin("#6F93AC"))); sky_on = toggle(Nw, bg.inputs[0], lin("#0A1420"))
# materials
wetters, hazers = [], []
m, N, p, o = material("rock"); P = N.n("ShaderNodeNewGeometry"); n = N.noise(P.outputs["Position"], .35, 7, .62); z = N.n("ShaderNodeSeparateXYZ"); N.put(z.inputs[0], P.outputs["Position"]); c = N.mix(n, lin("#3B3F45"), lin("#8C8478")); c = N.mix(N.rng(z.outputs[2], 2.6, .6), c, lin("#1E2A26")); N.put(p.inputs["Base Color"], c); N.put(p.inputs["Normal"], N.bump(N.noise(P.outputs["Position"], 1.3, 8, .66), .8, .5)); ROCK = m; wetters.append((p, .85, .22)); hazers.append(haze(N, p, o, "#86AABF", 24, 98, .88, .4))
m, N, p, o = material("tower"); tc = N.n("ShaderNodeTexCoord").outputs["Object"]; z = N.n("ShaderNodeSeparateXYZ"); N.put(z.inputs[0], tc); st = N.rng(N.m("ABSOLUTE", N.m("SUBTRACT", N.m("FRACT", N.m("MULTIPLY", z.outputs[2], .16)), .5)), .245, .255); dirt = N.noise(tc, .9, 6); N.put(p.inputs["Base Color"], N.mix(N.rng(dirt, .5, .8, 0, .45), N.mix(st, lin("#F1EDE2"), lin("#C8322A")), lin("#6B5A4A"))); TOWER = m; wetters.append((p, .7, .25)); hazers.append(haze(N, p, o, "#86AABF", 24, 98, .88, .4))
m, N, p, o = material("sea"); at = N.n("ShaderNodeAttribute"); at.attribute_name = "foam"; P = N.n("ShaderNodeNewGeometry").outputs["Position"]; fm = N.rng(N.m("ADD", N.m("MULTIPLY", at.outputs["Fac"], 1.5), N.m("MULTIPLY", N.noise(P, .8, 6, .65), .6)), .55, 1.15); N.put(p.inputs["Base Color"], N.mix(fm, lin("#0B3A4A"), lin("#DDEBEF"))); N.put(p.inputs["Roughness"], N.m("ADD", .12, N.m("MULTIPLY", fm, .6))); N.put(p.inputs["Normal"], N.bump(N.noise(P, 1.1, 5), .35, .3)); SEA = m; hazers.append(haze(N, p, o, "#86AABF", 24, 110, .95, .4))
DARK, ROOF, WALL, PLASTER = flat("dark","#23272C",.4,.4), flat("roof","#8E2A22",.6), flat("wall","#E6DFD0",.8), flat("rail","#D8D8D8",.4,.5); WIN = flat("win","#FFB84A",.4); wp = next(n for n in WIN.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); wp.inputs["Emission Color"].default_value = lin("#FFA63A"); LAMP = flat("lamp","#FFF2C8",.3); lp = next(n for n in LAMP.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); lp.inputs["Emission Color"].default_value = lin("#FFE9B0")
# islet
R = random.Random(12); RM = [rock_mesh(f"rk{i}", i+20, ROCK, 5, .05, 9) for i in range(4)]
inst(RM[0], (0,0,-1.5), (17,14,6.4), .4); inst(RM[1], (-10,4,-.5), (9,8,6), 2); inst(RM[2], (11,-2,-1), (8,9,4.6), 1); inst(RM[3], (3,-10,-1.2), (8,6,3.6), 3)
for i in range(34): a = R.uniform(0,6.28); r = R.uniform(15,25); k = R.uniform(1,3.2); inst(R.choice(RM), (r*math.cos(a), r*math.sin(a)*.85, R.uniform(-.8,.5)), (k*1.2,k,k*R.uniform(.7,1.3)), R.uniform(0,6))
Z0 = 3.6
def tower(bm):
    pr = [(3.1,0),(2.75,.7),(2.55,1.0),(2.3,6),(2.0,12),(1.8,17),(1.75,18.4)]; rings = [[bm.verts.new((r*math.cos(a), r*math.sin(a), z)) for a in np.linspace(0, 2*np.pi, 64, endpoint=False)] for r, z in pr]
    for a, b in zip(rings, rings[1:]):
        for k in range(64): bm.faces.new((a[k], a[(k+1)%64], b[(k+1)%64], b[k]))
mesh("tower", tower, TOWER, loc=(0,0,Z0), smooth=True); T = Z0+18.4
cyl(2.7,.4,DARK,loc=(0,0,T),bevel=.05); cyl(1.35,2.2,glass("lant",edge=.5),loc=(0,0,T+1.3),caps=False,smooth=True); cyl(1.75,1.5,ROOF,r2=.12,loc=(0,0,T+3.1),smooth=True); ball((.25,.25,.25),DARK,loc=(0,0,T+4)); cyl(.45,1.2,LAMP,loc=(0,0,T+1.3),smooth=True)
for i in range(8): a = i*math.pi/4; cyl(.05,2.2,DARK,loc=(1.35*math.cos(a),1.35*math.sin(a),T+1.3),seg=8)
for i in range(24): a = i*math.pi/12; cyl(.03,.95,PLASTER,loc=(2.55*math.cos(a),2.55*math.sin(a),T+.65),seg=6)
for zz in (.75,1.1): bpy.ops.mesh.primitive_torus_add(major_radius=2.55, minor_radius=.035, location=(0,0,T+zz), major_segments=64, minor_segments=8); bpy.context.object.data.materials.append(PLASTER)
for a, zz in ((-1.75,4.5),(-1.3,9),(-1.9,13.5)): rr = 2.42-.036*zz; box((.62,.25,1.05),WIN,loc=(rr*math.cos(a),rr*math.sin(a),Z0+zz),rot=(0,0,a+math.pi/2)); box((.8,.18,1.25),DARK,loc=((rr-.05)*math.cos(a),(rr-.05)*math.sin(a),Z0+zz),rot=(0,0,a+math.pi/2))
H = link(bpy.data.objects.new("house", None)); H.location = (6.2,-1.6,Z0+.1); H.rotation_euler = (0,0,-.18); box((6,4.4,3.4),WALL,loc=(0,0,1.5),parent=H,bevel=.05)
def roof(bm):
    v = [bm.verts.new(c) for c in ((-3.4,-2.6,3.1),(3.4,-2.6,3.1),(3.4,2.6,3.1),(-3.4,2.6,3.1),(-3.4,0,5.3),(3.4,0,5.3))]; [bm.faces.new([v[i] for i in q]) for q in ((0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5),(3,2,1,0))]
mesh("roof", roof, ROOF, parent=H); box((.8,.8,2.2),WALL,loc=(2,0.5,5.2),parent=H)
for x in (-1.9,1.9): box((1.05,.1,1.25),WIN,loc=(x,-2.22,1.75),parent=H); [box((1.15,.14,.09),PLASTER,loc=(x,-2.24,1.75+k),parent=H) for k in (-.66,0,.66)]; [box((.08,.14,1.3),PLASTER,loc=(x+k,-2.24,1.75),parent=H) for k in (-.55,0,.55)]
box((1,.12,2.1),ROOF,loc=(0,-2.22,.9),parent=H)
bpy.ops.mesh.primitive_plane_add(size=1, location=(-120,-120,0)); sea = bpy.context.object; sea.data.materials.append(SEA); om = sea.modifiers.new("o","OCEAN"); om.geometry_mode = "GENERATE"; om.spatial_size = 60; om.resolution = 9; om.viewport_resolution = 9; om.repeat_x = om.repeat_y = 6; om.wave_scale = 2.1; om.choppiness = 1.15; om.wind_velocity = 17; om.wave_alignment = .35; om.use_foam = True; om.foam_layer_name = "foam"; om.foam_coverage = .12; om.random_seed = 4
sea.location = (-150,-120,0)
for f in (0, END): om.time = 3+f/30*1.05; om.keyframe_insert("time", frame=f)
for fc in sea.animation_data.action.layers[0].strips[0].channelbag(sea.animation_data.action_slot).fcurves:
    for k in fc.keyframe_points: k.interpolation = "LINEAR"
# lights
moon = link(bpy.data.objects.new("moon", bpy.data.lights.new("moon","SUN"))); moon.data.color = lin("#A9CDF5")[:3]; moon.data.angle = .03; moon.rotation_euler = (math.radians(58), 0, math.radians(-62))
warm = []
for loc, e in (((4.0,-5.6,Z0+1.6),260),((8.2,-6.0,Z0+1.6),260),((-.7,-4.2,Z0+4.6),120)): l = bpy.data.lights.new("warm","POINT"); l.color = lin("#FFA040")[:3]; l.energy = e; l.shadow_soft_size = .6; q = link(bpy.data.objects.new("warm", l)); q.location = loc; warm.append(q)
piv = link(bpy.data.objects.new("beam", None)); piv.location = (0,0,T+1.3); bm_, N, p, o = material("beam"); tc = N.n("ShaderNodeTexCoord").outputs["Object"]; z = N.n("ShaderNodeSeparateXYZ"); N.put(z.inputs[0], tc); lw = N.n("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .5; edge = N.m("POWER", N.m("SUBTRACT", 1, lw.outputs["Facing"]), 2.2); fall = N.m("POWER", N.rng(z.outputs[2], 85, 0), 2.0); e = N.n("ShaderNodeEmission"); e.inputs[0].default_value = lin("#FFE7AE"); N.put(e.inputs[1], N.m("MULTIPLY", N.m("MULTIPLY", edge, fall), .62)); t = N.n("ShaderNodeBsdfTransparent"); ad = N.n("ShaderNodeAddShader"); N.t.links.new(e.outputs[0], ad.inputs[0]); N.t.links.new(t.outputs[0], ad.inputs[1]); N.t.links.new(ad.outputs[0], o.inputs[0]); bm_.surface_render_method = "BLENDED"
beams = []
for s_ in (1,-1):
    def cone(bm):
        a = [[bm.verts.new((r*math.cos(k), r*math.sin(k), zz)) for k in np.linspace(0, 2*np.pi, 64, endpoint=False)] for r, zz in ((.35,0),(3.2,28),(9.2,85))]
        for x, y in zip(a, a[1:]):
            for k in range(64): bm.faces.new((x[k], x[(k+1)%64], y[(k+1)%64], y[k]))
    c = mesh("beam", cone, bm_, rot=(0, s_*math.radians(91.5), 0), parent=piv, smooth=True); c.visible_shadow = False; l = bpy.data.lights.new("spot","SPOT"); l.energy = 260000; l.color = lin("#FFE0A0")[:3]; l.spot_size = .24; l.spot_blend = .7; q = link(bpy.data.objects.new("spot", l), piv); q.rotation_euler = (0, -s_*math.radians(86), 0); beams += [c, q]
for f in range(-1, END+1): piv.rotation_euler = (0,0,-.5+f/30*.62); piv.keyframe_insert("rotation_euler", frame=f)
# lightning
BOLTS = [14, 52, 697, 722, 768, 815, 846]; bolts = []; BM = flat("bolt","#E8F2FF",.5,0,0,60)
for i, b in enumerate(BOLTS):
    q = random.Random(b); cu = bpy.data.curves.new("bolt","CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .32; cu.materials.append(BM); an = -1.57+.62*(b/30)*0; pts = []; x = q.uniform(-26,26)
    for br in range(4):
        y0, zz, xx = 120, 95 if br == 0 else q.uniform(40,75), x if br == 0 else None
        if br: xx = min(pts, key=lambda v: abs(v[1]-zz))[0]
        sp = cu.splines.new("POLY"); co = []; dx = q.uniform(-1.3,1.3) if br else 0
        while zz > (0 if br == 0 else 18): co.append((xx, y0, zz)); (pts.append((xx, zz)) if br == 0 else 0); xx += q.uniform(-2.6,2.6)+dx; zz -= q.uniform(2,4.5)
        sp.points.add(len(co)-1)
        for k, v in enumerate(co): sp.points[k].co = (*v, 1); sp.points[k].radius = (1 if br == 0 else .45)*(1-.6*k/len(co))
    o_ = link(bpy.data.objects.new("bolt", cu)); bolts.append(o_)
flash = link(bpy.data.objects.new("flash", bpy.data.lights.new("flash","SUN"))); flash.data.color = lin("#CFE2FF")[:3]; flash.rotation_euler = (math.radians(-62), 0, math.radians(20)); flash.data.angle = .05
def strike(f):
    v = 0
    for i, b in enumerate(BOLTS): d = f-b; k = {0:1,1:.35,2:.05,3:.85,4:.5,5:.28,6:.15,7:.08}.get(d, 0); bolts[i].hide_render = not (d in (0,1,3,4)); v = max(v, k)
    return v
# rain streaks, in front of the camera
NR = 900; q = np.random.RandomState(2); rp = q.rand(NR, 3)*[26,34,34]-[13,0,17]; RAIN, N, p, o = material("rain"); e = N.n("ShaderNodeEmission"); e.inputs[0].default_value = lin("#BFD6E6"); e.inputs[1].default_value = .55; t = N.n("ShaderNodeBsdfTransparent"); x = N.n("ShaderNodeMixShader"); x.inputs[0].default_value = .34; N.t.links.new(t.outputs[0], x.inputs[1]); N.t.links.new(e.outputs[0], x.inputs[2]); N.t.links.new(x.outputs[0], o.inputs[0]); RAIN.surface_render_method = "BLENDED"
me = bpy.data.meshes.new("rain"); me.from_pydata(np.zeros((NR*4,3)).tolist(), [], [tuple(range(i*4, i*4+4)) for i in range(NR)]); me.materials.append(RAIN); rain = link(bpy.data.objects.new("rain", me)); rain.visible_shadow = False
def pre(f, L):
    k = strike(f) if L >= 8 else 0; [setattr(b, "hide_render", True) for b in bolts if L < 8]; flash.data.energy = 3.4*k; bg.inputs[1].default_value = BG[0]*(1+1.1*k)
    if L >= 7:
        cam = sc.camera; M = cam.matrix_world; z = (rp[:,2]-f/30*21) % 34-17; xx = (rp[:,0]+f/30*3) % 26-13; d = rp[:,1]+5; F = -np.array(M.col[2])[:3]; F[2] = 0; F /= np.linalg.norm(F); Rr = np.array([F[1],-F[0],0]); c = np.array(M.translation)+F[None]*d[:,None]+Rr[None]*xx[:,None]+np.array([0,0,1])[None]*z[:,None]; h = np.array([.1*Rr[0],.1*Rr[1],-.75]); w_ = Rr*.011; v = np.stack([c-w_, c+w_, c+w_+h, c-w_+h], 1); me.vertices.foreach_set("co", v.reshape(-1).astype(np.float32)); me.update()
BG = [1]
def level(L):
    sky_on(L >= 3); BG[0] = {0:0,1:.12,2:.12}.get(L, .5)
    if L == 0: bg.inputs[0].default_value = lin("#8E959C"); BG[0] = 1.0
    moon.data.energy = 0 if L == 0 else 2.6; moon.data.use_shadow = L >= 2; sc.eevee.use_raytracing = L >= 3; sc.view_settings.exposure = 0 if L == 0 else .55
    wp.inputs["Emission Strength"].default_value = 7 if L >= 4 else 0; [setattr(w, "hide_render", L < 4) for w in warm]; lp.inputs["Emission Strength"].default_value = 40 if L >= 5 else 0; [setattr(b, "hide_render", L < 5) for b in beams]; [h(L >= 6) for h in hazers]
    for p, dry, wet in wetters: p.inputs["Roughness"].default_value = wet if L >= 7 else dry
    rain.hide_render = L < 7; flash.hide_render = L < 8
def orbit(u, f): a = math.radians(-100+f*.034); r = 57-f*.006; return (r*math.cos(a), r*math.sin(a), 6.5+.35*math.sin(f*.05)), (0,0,17.5), .5*math.sin(f*.043), 33
ids = [i.identifier for i in sc.eevee.bl_rna.properties['shadow_pool_size'].enum_items]; print('STAGE shadow pools', ids, sc.eevee.shadow_pool_size); sc.eevee.shadow_pool_size = '1024' if '1024' in ids else ids[-1]
shot("orbit", 0, END, orbit); render_layers(OUT, JOBS, level, pre)
