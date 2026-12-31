"""Reel 12: desert rally. Ground, track, jumps and dust all come from run.py."""
import sys, os; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "../kit"), os.path.dirname(os.path.abspath(__file__))]
import bl; from extra import *; from nature import rock_mesh, inst, haze; from run import *
OUT, JOBS = start(END, exposure=.0); sc = bl.sc; R = random.Random(3); F = np.arange(END+1)
HZ = "#F3C391"; W = world("#FFFFFF", 1.0); N = NT(W.node_tree); bg = next(n for n in W.node_tree.nodes if n.type == "BACKGROUND"); s = N.n("ShaderNodeSeparateXYZ"); g = N.n("ShaderNodeTexCoord").outputs["Generated"]; N.put(s.inputs[0], g); z_ = s.outputs[2]
mp = N.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1,1,5); N.put(mp.inputs[0], g); cl = N.m("MULTIPLY", N.rng(N.noise(mp.outputs[0], 2.6, 9, .6), .52, .74), N.rng(z_, .03, .2)); N.put(bg.inputs[0], N.mix(N.m("MULTIPLY", cl, .7), N.mix(N.rng(z_, .0, .12), lin(HZ), N.mix(N.rng(z_, .08, .6), lin("#9CCBE6"), lin("#2F74B8"))), lin("#FFF1DE"))); bg.inputs[1].default_value = .95
sun = link(bpy.data.objects.new("sun", bpy.data.lights.new("sun","SUN"))); sun.data.energy = 5.2; sun.data.color = lin("#FFDDB0")[:3]; sun.data.angle = .012; sun.rotation_euler = (math.radians(58), 0, math.radians(-118))
# ---- ground ----
xs = np.concatenate([np.linspace(-260,-46,62), np.linspace(-45,45,151), np.linspace(46,260,62)]); ys = np.arange(-70, S[END]+330, 1.15); Y, D_ = np.meshgrid(ys, xs, indexing="ij"); X = D_+px(Y); ZZ = ground(X, Y); nx = len(xs); ny = len(ys)
me = bpy.data.meshes.new("sand"); i = np.arange(ny*nx).reshape(ny,nx); q = np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); me.vertices.add(ny*nx); me.vertices.foreach_set("co", np.stack([X,Y,ZZ],-1).reshape(-1).astype(np.float32)); me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.reshape(-1).astype(np.int32)); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0,q.size,4,dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(q),bool)); me.update(calc_edges=True)
m, N, p, o = material("sand"); P = N.n("ShaderNodeNewGeometry").outputs["Position"]; s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], P); x, y = s.outputs[0], s.outputs[1]; c_ = N.m("ADD", N.m("MULTIPLY", N.m("SINE", N.m("DIVIDE", y, 95)), 24), N.m("MULTIPLY", N.m("SINE", N.m("ADD", N.m("DIVIDE", y, 43), 1)), 8)); d = N.m("SUBTRACT", x, c_); ad = N.m("ABSOLUTE", N.m("ADD", d, N.m("MULTIPLY", N.m("SUBTRACT", N.noise(P, .25, 3), .5), 2.2))); on_ = N.rng(ad, 3.2, 5.2, 1, 0)
rut = N.m("MULTIPLY", on_, N.rng(N.m("ABSOLUTE", N.m("SUBTRACT", N.m("ABSOLUTE", d), .95)), .12, .34, 1, 0)); tread = N.m("GREATER_THAN", N.m("FRACT", N.m("MULTIPLY", y, 3.2)), .45); n1, n2 = N.noise(P, .09, 6, .55), N.noise(P, 9, 6, .7)
mp = N.n("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0,0,.5); N.put(mp.inputs[0], P); wv = N.n("ShaderNodeTexWave"); N.put(wv.inputs["Vector"], mp.outputs[0]); wv.inputs["Scale"].default_value = .75; wv.inputs["Distortion"].default_value = 5; wv.inputs["Detail"].default_value = 3; wv.inputs["Detail Scale"].default_value = 1.2
N.put(p.inputs["Base Color"], N.mix(N.m("MULTIPLY", rut, N.m("ADD", .45, N.m("MULTIPLY", tread, .3))), N.mix(N.m("MULTIPLY", on_, .45), N.mix(N.rng(n1, .35, .65), lin("#E9AC66"), lin("#CF8446")), lin("#B9794A")), lin("#7A4A2C"))); p.inputs["Roughness"].default_value = .95
h = N.m("ADD", N.m("MULTIPLY", N.m("MULTIPLY", wv.outputs[0], N.m("SUBTRACT", 1, on_)), .5), N.m("ADD", N.m("MULTIPLY", n2, .35), N.m("MULTIPLY", rut, -.7))); N.put(p.inputs["Normal"], N.bump(h, .55, .16)); haze(N, p, o, HZ, 60, 420, .9, 1.0)(True); me.materials.append(m); link(bpy.data.objects.new("sand", me))
# ---- rocks, scrub, course flags, gates ----
m, N, p, o = material("rock"); P = N.n("ShaderNodeNewGeometry").outputs["Position"]; s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], P); st = N.m("ADD", N.m("MULTIPLY", s.outputs[2], .8), N.m("MULTIPLY", N.noise(P, .3, 6), 2)); N.put(p.inputs["Base Color"], N.mix(N.m("FRACT", st), lin("#B4623A"), lin("#7C3F2A"))); p.inputs["Roughness"].default_value = .95; haze(N, p, o, HZ, 60, 480, .88, 1.0)(True); RKS = [rock_mesh(f"r{i}", 60+i, m, 4) for i in range(5)]
def put_(o, x, y, dz=0): o.location = (x, y, float(ground(x, y))+dz)
for i in range(46): y = R.uniform(-20,S[END]+260); q = R.choice((-1,1)); x = float(px(y))+q*R.uniform(34,130); k = R.uniform(2,7)*(1+abs(x-px(y))/90); put_(inst(R.choice(RKS),(0,0,0),(k*R.uniform(.9,1.5),k*R.uniform(.9,1.5),k*R.uniform(.8,2.2)),R.uniform(0,6)), x, y, -k*.2)
for i in range(120): y = R.uniform(-20,S[END]+120); q = R.choice((-1,1)); x = float(px(y))+q*R.uniform(6.5,26); k = R.uniform(.12,.6); put_(inst(R.choice(RKS),(0,0,0),(k*1.3,k*1.2,k),R.uniform(0,6)), x, y, 0)
BUSH = flat("bush","#7C7A3C",.9)
def bush(bm):
    for _ in range(70): a = R.uniform(0,6.283); l = R.uniform(.4,1); t = R.uniform(.2,1.25); p0 = Vector((0,0,0)); p1 = Vector((math.cos(a)*math.cos(t),math.sin(a)*math.cos(t),math.sin(t)))*l; w_ = Vector((-math.sin(a),math.cos(a),0))*.03; bm.faces.new([bm.verts.new(v) for v in (p0-w_,p0+w_,p1)])
BU = []
for i in range(3): bme = bpy.data.meshes.new("bush"); bm = bmesh.new(); bush(bm); bm.to_mesh(bme); bm.free(); bme.materials.append(BUSH); BU.append(bme)
for i in range(170): y = R.uniform(-20,S[END]+120); q = R.choice((-1,1)); x = float(px(y))+q*R.uniform(6,34); put_(inst(R.choice(BU),(0,0,0),R.uniform(.5,1.5),R.uniform(0,6)), x, y)
POLE, RED, WHT, TEAL, BLK = flat("pole","#E9E4DA",.5), flat("red","#E8452C",.6), flat("wht","#F5F1E8",.5), flat("teal","#0FA3A0",.35,0,.6), flat("blk","#17181C",.5)
for i, y in enumerate(np.arange(8, S[END]+60, 17)):
    q = 1 if i % 2 else -1; x = float(px(y))+q*5.6; e = null("flag"); put_(e, x, y); cyl(.045,2.2,POLE,loc=(0,0,1.1),parent=e,seg=10); fl = slab([(0,0),(1.0,-.28),(0,-.56)], .02, RED if i % 2 else TEAL, loc=(0,0,2.15), rot=(math.pi/2,0,0), parent=e); bake(fl,"rotation_euler",np.stack([F*0+math.pi/2,F*0,.5*np.sin(F*.31+i)+.4],1))
for k, y in enumerate(CPS):
    e = null("gate"); x = float(px(y)); put_(e, x, y); e.rotation_euler = (0,0,-math.atan(float(px(y+1)-px(y-1))/2)); fin = k == 2
    for q in (-1,1): cyl(.34,6.2,TEAL if not fin else RED,loc=(q*5.6,0,3),parent=e,smooth=True); [cyl(.36,.6,WHT,loc=(q*5.6,0,1.2+1.9*j),parent=e,smooth=True) for j in range(3)]
    box((12,.5,1.5), TEAL if not fin else BLK, loc=(0,0,6.3), parent=e, bevel=.08); text("FINISH" if fin else f"CHECKPOINT {k+1}", 1.15 if fin else .95, WHT, extrude=.03, loc=(0,-.28,6.3), rot=(math.pi/2,0,0), parent=e)
    if fin: [box((.5,.52,.24), WHT, loc=(-5.75+.5*j,0,5.68+(j % 2)*.24), parent=e) for j in range(24)]
# ---- the car ----
PNT, OR, GLS, TY, RIM, LMP, RDL = flat("paint","#F4F1EA",.25,0,1), flat("or","#FF6A1A",.25,0,1), flat("gls","#0A1016",.05,.2,1), flat("ty","#141416",.85), flat("rim","#D9DCE0",.3,1), flat("lmp","#FFF2CF",.3,0,0,9), flat("rdl","#FF2418",.4,0,0,5)
CAR = null("car"); BD0 = null("ride", CAR, (0,0,-.1)); BD = null("body", BD0)
loft([(-2.02,.82,.3,.86),(-1.9,.9,.38,.86),(-.9,.95,.42,.84),(.6,.95,.42,.82),(1.5,.92,.34,.78),(2.0,.82,.24,.72)], PNT, pw=5, parent=BD); loft([(-1.95,.66,.06,1.3),(-1.55,.74,.32,1.42),(-.3,.76,.36,1.46),(.35,.72,.28,1.38),(1.05,.62,.04,1.14)], GLS, pw=5, parent=BD); slab([(-.7,-1.6),(.7,-1.6),(.68,.2),(-.68,.2)], .07, PNT, loc=(0,0,1.8), parent=BD, bevel=.03)
for q in (-1,1):
    slab([(-2.03,0),(2.02,0),(1.2,.22),(-2.03,.34)], .02, OR, loc=(q*.965,0,.78), rot=(math.pi/2,0,math.pi/2), parent=BD); slab([(-2.03,0),(.9,0),(.7,.07),(-2.03,.07)], .022, TEAL, loc=(q*.966,0,1.14), rot=(math.pi/2,0,math.pi/2), parent=BD); box((.3,.05,.2),LMP,loc=(q*.55,2.0,.8),parent=BD); box((.3,.05,.16),RDL,loc=(q*.58,-2.04,.98),parent=BD); box((.06,.5,.05),BLK,loc=(q*.76,-1.6,1.98),parent=BD); box((.12,.18,.1),BLK,loc=(q*1.05,.62,1.22),parent=BD,bevel=.02)
    for a in (-1.28,1.3): cyl(.47,.1,BLK,loc=(q*.9,a,.62),rot=(0,math.pi/2,0),parent=BD)
    text("07",.52,BLK,extrude=.004,loc=(q*.985,-.25,.92),rot=(math.pi/2,0,q*math.pi/2),parent=BD)
box((1.7,.42,.05),OR,loc=(0,-1.72,2.02),parent=BD,bevel=.015); box((1.5,.12,.3),BLK,loc=(0,2.0,.52),parent=BD,bevel=.04); [cyl(.13,.08,LMP,loc=(-.54+.36*i,.24,1.93),rot=(math.pi/2,0,0),parent=BD) for i in range(4)]; cyl(.36,.24,TY,loc=(0,-1.0,1.94),parent=BD,smooth=True); cyl(.2,.25,RIM,loc=(0,-1.0,1.94),parent=BD); text("07",.55,BLK,extrude=.004,loc=(0,1.5,1.135),rot=(-.2,0,math.pi),parent=BD); text("JEFF BUILDS",.2,BLK,extrude=.004,loc=(0,-2.05,.72),rot=(math.pi/2,0,0),parent=BD)
f2 = np.arange(END+1); cy = S[f2]; hd = np.arctan((px(cy+2)-px(cy-2))/4); cur = np.gradient(hd); yaw = -hd-np.clip(np.convolve(np.pad(cur,(8,8),"edge"),np.ones(17)/17,"valid")*16,-.55,.55); cx = px(cy); zc = Z[f2]
def wz(dy, dx): y = cy+dy; return road(y)+.045*np.sin(y*2.3+dx*3)
fr_, rr = np.maximum(road(cy+1.3), zc-.12), np.maximum(road(cy-1.3), zc-.12); pit = np.where(AIR[f2], 0, np.arctan((fr_-rr)/2.6)); pit = np.convolve(np.pad(pit,(3,3),"edge"),np.ones(7)/7,"valid")
vz_ = np.gradient(zc); imp = np.zeros(END+1); [imp.__setitem__(slice(a,min(END+1,a+26)), -.22*np.exp(-np.arange(min(END+1,a+26)-a)/7)*np.cos(np.arange(min(END+1,a+26)-a)*.75)) for a in range(1,END) if AIR[a-1] and not AIR[a]]
bake(CAR,"location",np.stack([cx,cy,zc],1)); bake(CAR,"rotation_euler",np.stack([pit,np.zeros(END+1),yaw],1)); bake(BD,"location",np.stack([f2*0,f2*0,imp+.02*np.sin(f2*1.7)+.015*np.sin(f2*2.9)],1)); bake(BD,"rotation_euler",np.stack([.012*np.sin(f2*1.3)+imp*.12, np.clip(cur*5,-.13,.13)+.01*np.sin(f2*.9), f2*0],1))
def tyre(bm):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=.44, radius2=.44, depth=.3)
    for i in range(20): a = i*math.pi/10; r = bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(.05,.09,.31), verts=r["verts"]); bmesh.ops.translate(bm, vec=(.445,0,0), verts=r["verts"]); bmesh.ops.rotate(bm, cent=(0,0,0), matrix=__import__("mathutils").Matrix.Rotation(a,3,"Z"), verts=r["verts"])
for q in (-1,1):
    for a in (-1.28,1.3):
        hub = null("hub", CAR); air = AIR[f2]; dz = np.where(air, -.13, .03*np.sin(cy*2.1+a*2+q)); bake(hub,"location",np.stack([f2*0+q*.92,f2*0+a,.45+dz],1)); st_ = np.clip(-cur*26,-.5,.5) if a > 0 else f2*0; bake(hub,"rotation_euler",np.stack([f2*0,f2*0,st_],1)); w = null("wheel", hub); bake(w,"rotation_euler",np.stack([-cy/.45,f2*0,f2*0],1)); mesh("tyre", tyre, TY, rot=(0,math.pi/2,0), parent=w); cyl(.27,.32,RIM,rot=(0,math.pi/2,0),parent=w); cyl(.09,.36,OR,rot=(0,math.pi/2,0),parent=w); [box((.33,.05,.42),BLK,rot=(k*math.pi/3,0,0),parent=w) for k in range(3)]
# ---- dust ----
m, N, p, o = material("dustm"); oi = N.n("ShaderNodeObjectInfo"); P = N.n("ShaderNodeTexCoord").outputs["Object"]; v = N.n("ShaderNodeVectorMath", operation="ADD"); N.put(v.inputs[0], P); c = N.n("ShaderNodeCombineXYZ"); [N.put(c.inputs[i], N.m("MULTIPLY", oi.outputs["Random"], 30+11*i)) for i in range(3)]; N.put(v.inputs[1], c.outputs[0]); n = N.noise(v.outputs[0], 1.5, 5, .6); lw = N.n("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .5; core = N.m("SUBTRACT", 1, lw.outputs["Facing"])
al = N.m("MULTIPLY", N.rng(N.m("ADD", core, N.m("MULTIPLY", N.m("SUBTRACT", n, .5), 1.7)), .3, 1.05), oi.outputs["Alpha"]); df = N.n("ShaderNodeBsdfDiffuse"); df.inputs[0].default_value = lin("#F0BE84"); tl = N.n("ShaderNodeEmission"); tl.inputs[0].default_value = lin("#F0BE84"); tl.inputs[1].default_value = .42; a_ = N.n("ShaderNodeAddShader"); N.t.links.new(df.outputs[0], a_.inputs[0]); N.t.links.new(tl.outputs[0], a_.inputs[1]); t = N.n("ShaderNodeBsdfTransparent"); x = N.n("ShaderNodeMixShader"); N.put(x.inputs[0], al); N.t.links.new(t.outputs[0], x.inputs[1]); N.t.links.new(a_.outputs[0], x.inputs[2]); N.t.links.new(x.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"; DST = m
SPH = ball((1,1,1), DST, loc=(0,0,-900)).data; NP = 132; LIFE = 62; born = [[] for _ in range(NP)]; k = 0
for f in np.arange(-LIFE, END, .75):
    fi = int(math.floor(f)); air = AIR[max(fi,0)]
    if air: continue
    land = any(AIR[max(fi-j,0)] for j in range(1,5)); born[k % NP].append((f, land)); k += 1
for i, B_ in enumerate(born):
    o = bpy.data.objects.new("puff", SPH); link(o); o.visible_shadow = False; loc, scl, col = np.zeros((END+1,3)), np.zeros((END+1,3)), np.ones((END+1,4)); loc[:,2] = -900
    for f0, land in B_:
        y0 = float(np.interp(f0, np.arange(-90,END+60), np.concatenate([np.arange(-90,0)*sp[0], S[:END+60]])))-1.5; q = R.choice((-1,1)); r1, r2 = R.uniform(1.3,2.4)*(1.6 if land else 1), R.uniform(0,6); x0 = float(px(y0))+q*.8; z0 = float(road(y0)); vx = q*R.uniform(.01,.05)*(2.2 if land else 1); up = R.uniform(.012,.034)*(1.8 if land else 1); a0 = R.uniform(.6,.95)
        for f in range(max(0, math.ceil(f0)), min(END+1, int(f0+LIFE))): t = f-f0; u = t/LIFE; loc[f] = (x0+vx*t, y0+.16*t*math.exp(-t/14)*2, z0+.25+up*t*2.0*math.exp(-t/60)); scl[f] = (.3+r1*(1-math.exp(-t/16)),)*3; col[f,3] = a0*min(1,t/2)*(1-u)**1.4
    bake(o,"location",loc); bake(o,"scale",scl); bake(o,"color",col); [setattr(kp,"interpolation","CONSTANT") for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves for f0, _ in B_ for kp in [fc.keyframe_points[max(0,min(END,math.ceil(f0)-1))]]]
# ---- cameras ----
def g(x, y, h=0): return float(ground(x, y))+h
def sm(a, f, w=9): i = np.clip(np.arange(f-w, f+w+1), 0, END); return float(np.mean(a[i]))
def chase(back, up, side, lens, sh=.05):
    def fn(u, f): y = float(cy[f])-back; x = sm(cx,f,12)+side; k = max(sm(zc,f,7)+up, g(x,y,.6)); j = sh*(1.6 if AIR[f-1] else 1); return (float(px(y))*.55+x*.45+j*math.sin(f*2.3),y,k+j*math.sin(f*3.1+1)),(float(px(cy[f]+9)),float(cy[f])+9,float(zc[f])*.6+.4*float(road(cy[f]+9))+1.1),1.2*math.sin(f*.21)*1.0,lens
    return fn
hy = 21.0; hx = float(px(hy))-4.2
shot("hook",0,36,lambda u,f:(lambda f:((hx,hy,g(hx,hy,1.0)),(float(cx[f])*.94+hx*.06,float(cy[f])+.4,float(zc[f])+.9),-3,86-58*ease(max(f,0)/17)))(max(f,0)))
shot("hook2",36,82,chase(7.4,1.5,.9,22,.07))
shot("dunes",82,165,chase(9.5,3.4,1.2,26)); shot("cp1",165,255,lambda u,f:((float(cx[f])+9-3*u,float(cy[f])+8.5,max(g(float(cx[f])+9-3*u,float(cy[f])+8.5,1.2),float(zc[f])+1.6)),(float(cx[f]),float(cy[f])+.4,float(zc[f])+1.1),0,31))
yl = LIPS[1]+20; sx = float(px(yl))+15
shot("jump",255,360,lambda u,f:((float(cx[f])+11.5,float(cy[f])+2.5,max(g(float(cx[f])+11.5,float(cy[f])+2.5,.8),float(zc[f])*.4+.6*float(road(cy[f]))+1.0)),(float(cx[f]),float(cy[f])+.6,float(zc[f])*.7+float(road(cy[f]))*.3+1.5),2,29))
shot("dust",360,450,lambda u,f:((float(cx[f])-1.5-.7*u,float(cy[f])+5.6,float(zc[f])+1.25),(float(cx[f])+.3,float(cy[f])-3,float(zc[f])+1.0),3+.8*math.sin(f*.9),24))
shot("map",450,545,lambda u,f:((float(cx[f])*.6-6,float(cy[f])-22+10*u,sm(zc,f)+44-8*u),(float(cx[f])*.75,float(cy[f])+13,0),0,30))
shot("jump2",545,640,chase(7.6,1.7,-.6,23,.08)); yf = CPS[2]; ey = yf+50; ex = float(px(ey))+3.4
shot("run",640,714,chase(10.5,2.6,.8,30)); shot("finish",714,END,lambda u,f:((ex,ey,g(ex,ey,1.3)),(float(cx[f])*.92+ex*.08,float(cy[f]),float(zc[f])+2.2-.9*u),0,62-36*ease(u*1.05)))
sc.eevee.shadow_pool_size = "1024"; render(OUT, JOBS)
