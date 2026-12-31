"""Reel 9: a samurai game that never was: walk, meet, parry, block, dodge, one clean cut."""
import sys, os; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "../kit"), os.path.dirname(os.path.abspath(__file__))]
import bl; from rig import *; from run import *
OUT, JOBS = start(END, exposure=.05); sc = bl.sc; R = random.Random(17); F = np.arange(END+1); C = np.array([when(int(f)) for f in F])
SUN = Vector((-1,.30,.135)).normalized(); W = world("#FFFFFF", 1); N = NT(W.node_tree); bg = next(n for n in W.node_tree.nodes if n.type == "BACKGROUND"); g = N.n("ShaderNodeTexCoord").outputs["Generated"]; s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], g); z_ = s.outputs[2]; dt = N.n("ShaderNodeVectorMath", operation="DOT_PRODUCT"); N.put(dt.inputs[0], g); dt.inputs[1].default_value = SUN; dt = dt.outputs["Value"]
mp = N.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1,1,7); N.put(mp.inputs[0], g); cl = N.m("MULTIPLY", N.rng(N.noise(mp.outputs[0], 1.9, 9, .6), .5, .72), N.rng(z_, .02, .16)); sky = N.mix(N.rng(z_, -.02, .2), lin("#FFC27A"), N.mix(N.rng(z_, .12, .62), lin("#F0765A"), lin("#4A3C74"))); sky = N.mix(N.m("MULTIPLY", cl, .65), sky, lin("#FFD9B0")); halo = N.m("POWER", N.m("MAXIMUM", dt, 0), 26); disc = N.rng(dt, .9925, .9935); N.put(bg.inputs[0], N.mix(disc, N.mix(N.m("MULTIPLY", halo, .75), sky, lin("#FFD890")), lin("#FFF3D0"))); N.put(bg.inputs[1], N.m("ADD", .8, N.m("ADD", N.m("MULTIPLY", halo, .5), N.m("MULTIPLY", disc, 3.5))))
sun = link(bpy.data.objects.new("sun", bpy.data.lights.new("sun","SUN"))); sun.data.energy = 5.5; sun.data.color = lin("#FFC184")[:3]; sun.data.angle = .02; sun.rotation_euler = SUN.to_track_quat("Z","Y").to_euler(); area((5,-3,3),(0,1,1),4,70,"#9FB4FF")
def fogm(N, p, o, near=10, far=95, top=.85, col="#F7A46E"): d = N.n("ShaderNodeCameraData").outputs["View Distance"]; e = N.n("ShaderNodeEmission"); e.inputs[0].default_value = lin(col); e.inputs[1].default_value = .8; x = N.n("ShaderNodeMixShader"); N.put(x.inputs[0], N.rng(d, near, far, 0, top)); N.t.links.new(p.outputs[0], x.inputs[1]); N.t.links.new(e.outputs[0], x.inputs[2]); N.t.links.new(x.outputs[0], o.inputs[0])
# ---- field ----
m, N, p, o = material("earth"); P = N.n("ShaderNodeNewGeometry").outputs["Position"]; s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], P); n = N.noise(P, 1.2, 8, .65); path = N.rng(N.m("ABSOLUTE", N.m("ADD", s.outputs[0], N.m("MULTIPLY", N.m("SUBTRACT", N.noise(P, .5, 3), .5), 1.2))), .55, 1.3, 1, 0); N.put(p.inputs["Base Color"], N.mix(path, N.mix(n, lin("#6B4A22"), lin("#9A7433")), N.mix(n, lin("#8A6644"), lin("#C09A6C")))); p.inputs["Roughness"].default_value = .95; N.put(p.inputs["Normal"], N.bump(N.noise(P, 7, 6, .7), .4, .04)); fogm(N, p, o); box((400,400,.1), m, loc=(0,0,-.05))
m, N, p, o = material("grass"); tc = N.n("ShaderNodeNewGeometry").outputs["Position"]; s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], tc); n = N.noise(tc, .35, 4); h_ = N.rng(s.outputs[2], .0, .75); col = N.mix(h_, lin("#7A5320"), N.mix(n, lin("#E8B04E"), lin("#F2D08A"))); N.put(p.inputs["Base Color"], col); p.inputs["Roughness"].default_value = .7; N.put(p.inputs["Emission Color"], col); p.inputs["Emission Strength"].default_value = .10; fogm(N, p, o); GR = m
q_ = np.random.RandomState(3)
def patch(x0, y0, w, n, hmax):
    x = x0+q_.rand(n)*w; y = y0+q_.rand(n)*w; keep = (np.abs(x) > .75+.35*q_.rand(n)) | (y > 30); keep &= (np.abs(x) > 2.0) | (y < -1.2) | (y > 4.6) | (q_.rand(n) < .25); keep &= ~((x > 0) & (x < 4.2) & (y > -3) & (y < 8.5)) | (q_.rand(n) < .06); x, y = x[keep], y[keep]; n = len(x); near = np.clip((np.abs(x)-.7)/2.2, .28, 1)*np.where((x > 0) & (y > -3) & (y < 8.5) & (x < 5.5), .34+.12*q_.rand(n), 1); h = (.35+.55*q_.rand(n))*hmax*near; a = q_.rand(n)*6.283; w_ = .007+.007*q_.rand(n); le = q_.rand(n)*.35; dx, dy = np.cos(a), np.sin(a); bx, by = -dy*w_, dx*w_
    V = np.zeros((n,5,3)); top = h[:,None]; V[:,0] = np.stack([x-bx,y-by,x*0],1); V[:,1] = np.stack([x+bx,y+by,x*0],1); V[:,2] = np.stack([x+bx*.8+dx*le*h*.35,y+by*.8+dy*le*h*.35,h*.6],1); V[:,3] = np.stack([x-bx*.8+dx*le*h*.35,y-by*.8+dy*le*h*.35,h*.6],1); V[:,4] = np.stack([x+dx*le*h,y+dy*le*h,h],1)
    me = bpy.data.meshes.new("grass"); k = np.arange(n)[:,None]*5; fs = np.concatenate([k+np.array([[0,1,2,3]])]).tolist()+np.concatenate([k+np.array([[3,2,4]])]).tolist(); me.from_pydata(V.reshape(-1,3).tolist(), [], fs); me.materials.append(GR); o = link(bpy.data.objects.new("grass", me)); o.shape_key_add(name="b"); sk = o.shape_key_add(name="wind"); ZZ = V.reshape(-1,3).copy(); ZZ[:,0] += .32*ZZ[:,2]**1.6; ZZ[:,1] += .10*ZZ[:,2]**1.6; ZZ[:,2] *= .97; sk.data.foreach_set("co", ZZ.reshape(-1)); K = me.shape_keys; ph = (x0*.35+y0*.22); K.animation_data_create(); K.animation_data.action = bpy.data.actions.new("w"); fc = K.animation_data.action.fcurve_ensure_for_datablock(K, 'key_blocks["wind"].value'); v = .45+.32*np.sin(F*.085-ph)+.18*np.sin(F*.21-ph*2.1); fc.keyframe_points.add(END+1); co = np.empty(2*(END+1)); co[::2] = F; co[1::2] = v; fc.keyframe_points.foreach_set("co", co); fc.update(); sk.slider_min = -1
for ix in range(-5,5):
    for iy in range(-6,7): d = max(abs(ix+.5),abs(iy-.5)); patch(ix*3.2, iy*3.2, 3.2, 1500 if d < 3 else 800, .85)
for ix in range(-6,6):
    for iy in range(-3,5):
        if abs(ix+.5) > 2.5 or not -2 <= iy < 2: patch(ix*9, iy*9, 9, 1500, 1.15)
# mountains, gate, tree
for r, h, c, sd in ((190,34,"#C9786A",1),(130,20,"#A05A5C",5),(88,10,"#7A4048",9)):
    def rg(bm, r=r, h=h, sd=sd):
        pr = None
        for i in range(241): a = 2*math.pi*i/240; b_ = i % 240; z = h*(.35+.5*abs(noise.noise(Vector((math.cos(a)*3+sd,math.sin(a)*3,sd))))*2+.25*noise.noise(Vector((math.cos(a)*11,math.sin(a)*11,sd)))); q = (bm.verts.new((r*math.cos(a),r*math.sin(a),-2)), bm.verts.new((r*math.cos(a),r*math.sin(a),max(1,z)))); (bm.faces.new((pr[0],q[0],q[1],pr[1])) if pr else None); pr = q
    m, N, p, o = material("mt"+c); e = N.n("ShaderNodeEmission"); e.inputs[0].default_value = lin(c); e.inputs[1].default_value = .8; N.t.links.new(e.outputs[0], o.inputs[0]); mt = mesh("mt", rg, m); mt.visible_shadow = False
VER = flat("ver","#C8321E",.45,0,.3); BLK = flat("blk","#1A1517",.5); T = null("torii", None, (0,8.2,0))
for q in (-1,1): cyl(.17,3.6,VER,r2=.15,loc=(q*1.45,0,1.8),parent=T,smooth=True,rot=(0,-q*.03,0)); cyl(.2,.4,BLK,loc=(q*1.5,0,.2),parent=T,smooth=True)
box((3.9,.2,.2),VER,loc=(0,0,2.85),parent=T,bevel=.02); box((4.5,.3,.2),VER,loc=(0,0,3.55),parent=T,bevel=.03); box((4.9,.42,.13),BLK,loc=(0,0,3.72),parent=T,bevel=.03); box((.3,.12,.55),VER,loc=(0,0,3.2),parent=T)
BRK = flat("bark","#3A2620",.9); m, N, p, o = material("leaf"); rnd = N.n("ShaderNodeObjectInfo").outputs["Random"]; P = N.n("ShaderNodeNewGeometry").outputs["Position"]; n = N.noise(P, 1.6, 4); c_ = N.mix(N.rng(n, .3, .7), lin("#C21F1A"), lin("#FF7A22")); N.put(p.inputs["Base Color"], c_); p.inputs["Roughness"].default_value = .6; N.put(p.inputs["Emission Color"], c_); p.inputs["Emission Strength"].default_value = .22; fogm(N, p, o, 16, 130); LEAF = m
def clump(bm):
    for _ in range(520):
        d = Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,.7))); d = d.normalized()*R.random()**.45; a, b = Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized()*.085, Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))); b = (b-a*b.dot(a)/a.length_squared).normalized()*.06; bm.faces.new([bm.verts.new(v) for v in (d-a,d-b,d+a,d+b)])
cme = []; [cme.append(mesh("cl", clump, LEAF, loc=(0,0,-60)).data) for _ in range(3)]
def tree(x, y, s_, sd):
    q = random.Random(sd); tips = []
    def br(p0, d, L_, r, k):
        pts = [p0]; 
        for i in range(5): d = (d+Vector((q.gauss(0,.16),q.gauss(0,.16),q.gauss(.03,.08)))).normalized(); pts.append(pts[-1]+d*L_/5)
        tube([tuple(v) for v in pts], r, BRK)
        if k == 0: tips.append(pts[-1]); return
        for _ in range(3): br(pts[q.choice((3,4,5))], (d+Vector((q.gauss(0,.75),q.gauss(0,.75),q.uniform(-.05,.5)))).normalized(), L_*.68, r*.55, k-1)
    br(Vector((x,y,-.1)), Vector((.12,.05,1)), 2.3*s_, .2*s_, 3)
    for t in tips: o = link(bpy.data.objects.new("cl", q.choice(cme))); o.location = t; k = q.uniform(.55,.95)*s_; o.scale = (k*1.25,k*1.25,k*.8); o.rotation_euler = (q.random()*6,q.random(),q.random()*6)
tree(-5.6,4.6,1.35,4); tree(7.5,13,1.5,8); tree(-11,-9,1.4,5); tree(5.5,-14,1.2,11); tree(-13,17,1.7,14)
LF = cme[0]; one = bpy.data.meshes.new("lf"); one.from_pydata([(-.05,0,0),(0,-.032,.006),(.05,0,0),(0,.032,.006)],[],[(0,1,2,3)]); one.materials.append(LEAF)
for i in range(230):
    x0, y0, z0 = R.uniform(-9,9), R.uniform(-9,9), R.uniform(0,6); vx, vz = R.uniform(.022,.05), R.uniform(.006,.016); a, b = R.uniform(0,6), R.uniform(.05,.12); x = (x0+9+vx*F) % 18-9; z = (z0-vz*F) % 6; o = link(bpy.data.objects.new("lf", one)); yb = np.where((F >= WALK) & (F < SEE), -5.0+(F-WALK)*.038, 0); bake(o,"location",np.stack([x+.12*np.sin(F*b+a), y0+yb+.15*np.sin(F*b*.7+a), z+.02],1)); ok = (np.abs(np.gradient(x)) < 1) & (np.abs(np.gradient(z)) < 1); bake(o,"scale",(ok*R.uniform(.8,1.5))[:,None]*np.ones((1,3))); bake(o,"rotation_euler",np.stack([F*b+a,F*b*.8,F*.03+a],1))
# ---- fighters ----
def dress(b, robe, hak, trim, skin, hero):
    e = b.e; loft([(-.1,.15,.13,0),(0,.16,.135,0),(.1,.145,.12,0)], hak, axis="z", parent=e["pelvis"], pw=2.3); loft([(.02,.15,.125,0),(.13,.152,.127,0)], trim, axis="z", parent=e["pelvis"], pw=2.3)
    loft([(-.02,.14,.115,0),(.12,.165,.125,0),(.32,.205,.13,0),(.42,.18,.11,0),(.47,.09,.07,0)], robe, axis="z", parent=e["chest"], pw=2.4); [slab([(0,0),(.035,0),(.035,.34),(0,.34)], .012, trim, loc=(q*.07-.017,.118,.13), rot=(math.pi/2+.03,q*.36,0), parent=e["chest"]) for q in (-1,1)]
    h = e["head"]; cyl(.045,.12,skin,loc=(0,0,.02),parent=h,smooth=True); ball((.095,.11,.13),skin,loc=(0,.01,.16),parent=h)
    for s_, sg in (("L",-1),("R",1)):
        loft([(-.32,.075,.085,0),(-.12,.075,.08,0),(.02,.07,.075,0),(.05,.03,.035,0)], robe, axis="z", parent=e["uarm"+s_], pw=2); loft([(-.25,.09,.135,-.03),(-.12,.075,.1,-.012),(.02,.062,.068,0)], robe, axis="z", parent=e["farm"+s_], pw=2); cyl(.034,.12,skin,loc=(0,0,-.24),parent=e["farm"+s_],smooth=True); box((.065,.075,.085),skin,loc=(0,0,-.045),parent=e["hand"+s_],bevel=.02)
        loft([(-.46,.125,.15,0),(-.25,.12,.14,0),(.0,.105,.125,0),(.06,.06,.08,0)], hak, axis="z", parent=e["thigh"+s_], pw=2); loft([(-.40,.15,.19,-.02),(-.2,.135,.165,-.01),(.0,.12,.145,0),(.05,.08,.1,0)], hak, axis="z", parent=e["shin"+s_], pw=2); box((.085,.24,.07),flat("tabi"+s_+str(hero),"#EFE7D8" if hero else "#2A2224",.7),loc=(0,.045,-.055),parent=e["foot"+s_],bevel=.025)
    if hero:
        ST = flat("straw","#D9B06A",.8); loft([(0,.36,.36,0),(.02,.355,.355,0),(.12,.2,.2,0),(.2,.05,.05,0),(.215,.01,.01,0)], ST, axis="z", parent=h, pw=2, loc=(0,0,.215)); [cyl(.3-.075*i,.006,BLK,loc=(0,0,.262+.032*i),parent=h,caps=False) for i in range(2)]
        RD = flat("scarf","#D81E2C",.7); loft([(-.03,.11,.1,0),(.02,.125,.115,0),(.07,.1,.09,0)], RD, axis="z", parent=e["chest"], pw=2, loc=(0,0,.47)); pr = null("sc", e["chest"], (.06,-.1,.49)); pr.rotation_euler = (0,0,0)
        for i in range(9): k = null("s", pr, (0,0,0) if i == 0 else (0,-.1,0)); box((.12-.004*i,.105,.012), RD, loc=(0,-.05,0), parent=k); bake(k,"rotation_euler",np.stack([(.38 if i == 0 else 0)+.24*np.sin(F*.24-i*.75)*(.4+.1*i), F*0+.05*np.sin(F*.17-i), (-.5 if i == 0 else 0)+.16*np.sin(F*.19-i*.6)],1)); pr = k
        sh = cyl(.02,.76,BLK,loc=(-.17,-.16,.02),rot=(1.85,0,.12),parent=e["pelvis"],smooth=True)
    else:
        HL = flat("helm","#15161C",.25,.8); GD = flat("gold","#E0AE3E",.25,1); loft([(.0,.15,.16,0),(.08,.145,.155,0),(.15,.09,.1,0),(.175,.02,.02,0)], HL, axis="z", parent=h, pw=2, loc=(0,0,.17)); [loft([(0,.17+.03*i,.18+.03*i,-.02),(.03,.16+.03*i,.17+.03*i,-.02)], HL if i % 2 else VER, axis="z", parent=h, pw=2, loc=(0,-.01,.16-.045*i)) for i in range(3)]; [tube([(q*(.03+.13*math.sin(t)),.16,.24+.19*(1-math.cos(t))) for t in np.linspace(0,1.7,9)], .011, GD, parent=h) for q in (-1,1)]; box((.13,.05,.09),flat("mask","#8E1B1B",.35,0,.5),loc=(0,.095,.12),parent=h,bevel=.02); [box((.035,.012,.012),flat(f"ey{q}","#FFD24A",.5,0,0,8),loc=(q*.035,.112,.185),parent=h) for q in (-1,1)]
        for s_, sg in (("L",-1),("R",1)): [box((.03,.2,.055),HL if i % 2 else VER,loc=(sg*(.085+.008*i),0,.0-.06*i),parent=e["uarm"+s_],bevel=.008) for i in range(4)]; [box((.12,.03,.07),HL if i % 2 else VER,loc=(0,.17,-.05-.075*i),parent=e["thigh"+s_],bevel=.008) for i in range(3)]
        [box((.3-.01*i,.03,.05),HL if i % 2 else VER,loc=(0,.128,.12+.06*i),parent=e["chest"],bevel=.008) for i in range(5)]
def katana(name):
    k = null(name); k.rotation_mode = "QUATERNION"; ys = np.linspace(0,.78,16); cv = lambda y: .06*(y/.78)**2; pts = [(cv(y)-.014,y) for y in ys]+[(cv(y)+.014-(.026 if i == 0 else 0),y) for i, y in enumerate(ys[::-1])]; slab(pts, .007, flat("blade","#E9EEF5",.12,1), rot=(math.pi/2,0,math.pi/2), loc=(0,0,.12), parent=k); cyl(.04,.012,flat("tsuba","#C8963A",.3,1),loc=(0,0,.115),parent=k,seg=24); cyl(.016,.24,BLK,loc=(0,0,-.01),parent=k,smooth=True); [cyl(.018,.012,flat("wrap","#7A1A22",.7),loc=(0,0,-.11+.035*i),parent=k) for i in range(6)]; return k
CH = dict(hr=(.05,.36,.98),sd=(-.05,.62,.78),gl=1,gr=1,z=.84,lean=6,twist=0,nod=4,look=0,side=0,hip=0)
H = Keys(y=0,fl=(-.16,-.2,0),fr=(.14,.22,0),**CH); H.at(12,"s",z=.87); H.at(24,"s",y=.06,z=.83); H.at(29,"out",hr=(.24,.30,1.62),sd=(-.93,.28,.22),z=.80,lean=2,y=.02); H.at(30,"l"); H.at(33,"out",z=.74,hr=(.23,.27,1.56),y=-.05); H.at(41,"out",z=.86,hr=(.16,.5,1.5),sd=(-.6,.6,.5),y=.1); H.at(52,"s",hr=(.40,.10,1.24),sd=(.62,-.62,.45),twist=34,z=.8,y=.18); H.at(58,"in",hr=(-.02,.56,1.22),sd=(-.30,.93,.2),twist=-22,y=.42,z=.8,lean=12,fr=(.14,.34,0)); H.at(66,"s",hr=(-.05,.5,1.2)); H.at(74,"s",y=.2,fr=(.14,.22,0),fl=(-.16,-.22,0),**CH)
H.at(82,"s",z=.8); H.at(88,"out",z=.50,lean=34,nod=-14,y=.26,hr=(.16,.34,.66),sd=(.3,.5,.6),side=-10); H.at(94,"s"); H.at(103,"s",y=.05,z=.62,lean=24,nod=-14,side=0,twist=-34,hr=(-.16,.10,.82),sd=(-.30,-.94,-.12),fl=(-.2,-.34,0),fr=(.16,.34,0)); H.at(114,"s",z=.58); H.at(117,"in",x=.72,y=1.9,z=.66,lean=20,twist=20,hr=(.30,.52,1.0),sd=(.55,.82,.1)); H.at(122,"out",x=.72,y=4.0,z=.60,lean=22,twist=44,nod=6,hr=(.62,.10,1.04),sd=(.95,-.12,.28),fl=(-.2,.36,0),fr=(.16,-.38,0)); H.at(148,"s",z=.57); H.at(158,"s",z=.74,twist=20,hr=(.42,.28,1.1),sd=(.5,.7,-.3)); H.at(172,"s",z=.9,lean=2,twist=0,nod=6,hr=(-.05,.26,.98),sd=(-.15,.5,-.8),fl=(-.13,.05,0),fr=(.13,-.05,0)); H.at(186,"s",hr=(-.1,.2,.96),sd=(-.1,.45,-.88)); H.at(480,"l")
V = Keys(y=2.0,yaw=180,fl=(-.16,-.2,0),fr=(.14,.22,0),**CH); V.at(-150,"s"); V.k.sort(key=lambda q: q[0]); V.at(10,"s",z=.86); V.at(20,"s",hr=(.08,.06,1.74),sd=(.05,-.55,.83),z=.9,lean=-4,y=1.9); V.at(30,"in",hr=(.04,.50,1.56),sd=(.0,.96,.10),z=.82,lean=14,y=1.32,fr=(.14,.36,0),fl=(-.16,-.24,0)); V.at(33,"l",hr=(.04,.52,1.52)); V.at(41,"out",hr=(.1,.3,1.66),sd=(0,.4,.9),y=1.5,lean=-4); V.at(50,"s",y=1.86,**CH); V.at(57,"out",hr=(.10,.36,1.10),sd=(.12,.22,.97),y=1.9); V.at(58,"l"); V.at(63,"out",hr=(.14,.28,1.08),y=2.05,lean=-4,sd=(.3,.1,.9)); V.at(74,"s",y=1.9,**CH); V.at(81,"s",hr=(.44,.08,1.34),sd=(.7,-.6,.3),twist=36,y=1.75); V.at(88,"in",hr=(-.24,.52,1.42),sd=(-.86,.5,.0),twist=-34,y=1.4,lean=10,fr=(.14,.34,0)); V.at(94,"out",hr=(-.36,.36,1.4),sd=(-.98,.0,.1),twist=-44); V.at(104,"s",y=1.72,twist=0,hr=(.08,.06,1.74),sd=(.05,-.55,.83),z=.88,lean=-4,fr=(.14,.22,0),fl=(-.16,-.24,0)); V.at(114,"s",hr=(.08,.02,1.78)); V.at(128,"s"); V.at(150,"s",hr=(.12,.24,1.4),sd=(.3,.6,.5),z=.82,lean=10,nod=20); V.at(480,"s")
def walk(f):
    v, T_ = .038, 32; y0 = -.038*(SEE-0)+3.6-6; y = -8.4+v*(f-WALK); p = dict(REST); p.update(y=y,z=.905+.014*math.cos(4*math.pi*f/T_),lean=5,twist=4*math.sin(2*math.pi*f/T_),nod=5,gl=.6,gr=1); sw = math.sin(2*math.pi*f/T_); p["hl"] = Vector((-.30,.06+.14*sw,.93)); p["hr"] = Vector((.32,.10-.10*sw,.90)); p["sd"] = Vector((.18,.30,-.55))
    for q, off, sx in (("fl",0,-.1),("fr",.5,.1)):
        u = f/T_+off; k = math.floor(u); ph = u-k; pl = lambda k: -8.4+v*((k-off)*T_-WALK)+.30*v*T_; w = 0 if ph < .6 else (ph-.6)/.4; w = w*w*(3-2*w); p["w"+q] = Vector((sx,pl(k)+(pl(k+1)-pl(k))*w,.11*math.sin(math.pi*w))); p["p"+("l" if q == "fl" else "r")] = -16*math.sin(math.pi*w)
    return p
def two(p):   # left hand joins the grip
    s_ = Vector(p["sd"]).normalized(); p["hl"] = Vector(p["hr"])-s_*.15+Vector((-.02,0,0)); return p
def hs(f):
    if WALK <= f < SEE: return walk(f)
    if f >= OUTR: p = walk(f-OUTR+WALK); dy = 14.2; p["y"] += dy; p["x"] = 0; [p.__setitem__(q, p[q]+Vector((0,dy,0))) for q in ("wfl","wfr")]; return p
    p = H.sample(C[f]); return p if 117 <= C[f] < 156 and False else two(p) if C[f] < 114 else (p.__setitem__("hl", Vector((-.34,.12,1.0))) or p)
h, v = Biped("H"), Biped("V"); SK = flat("skin","#D9A47C",.6); dress(h, flat("robe","#2F4A8A",.8), flat("hak","#1C2340",.85), flat("trim","#F1EADB",.7), SK, True); dress(v, flat("robe2","#3A1418",.8), flat("hak2","#17131A",.85), flat("trim2","#C8963A",.5), flat("skin2","#B98460",.6), False)
HS = [hs(int(f)) for f in F]; VS = [two(V.sample(C[f])) for f in F]; h.bake(lambda f: HS[f], END); v.bake(lambda f: VS[f], END)
def sword(k, P, tr):
    L, Q, T0, T1 = [], [], [], []; last = None
    for f in range(END+1):
        p = P[f]; Y = Matrix.Rotation(math.radians(p["yaw"]),3,"Z"); d = Y @ Vector(p["sd"]).normalized(); o = tr["handR"][f]+(Y @ Vector((0,.0,-.0))); M = basis(o, d, Y @ Vector((0,.3,-1)) if abs(d.z) < .9 else Y @ Vector((0,1,0))); q = M.to_quaternion(); q = -q if last and last.dot(q) < 0 else q; last = q; L.append(o); Q.append(q); T0.append(o+d*.66); T1.append(o+d*.9)
    bake(k,"location",L); bake(k,"rotation_quaternion",Q); return T0, T1
KH, KV = katana("kh"), katana("kv"); h0, h1 = sword(KH, HS, h.track); v0, v1 = sword(KV, VS, v.track)
gone = (C >= 152) | ((F >= WALK) & (F < SEE-0) & False); vis = (~gone).astype(float); [bake(e,"scale",vis[:,None]*np.ones((1,3))) for e in list(v.e.values())+[KV]]
# slash trails, sparks, the burst of leaves
TRL = glow("trail","#FFF4DC",14); SPK = flat("spk","#FFC24A",.5,0,0,34)
def trail(a, b, t0, t1, dur=9):
    g = lambda q, w: (lambda i, u: .5*((2*q[i])+(q[min(i+1,b)]-q[max(i-1,a)])*u+(2*q[max(i-1,a)]-5*q[i]+4*q[min(i+1,b)]-q[min(i+2,b)])*u*u+(3*q[i]-q[max(i-1,a)]-3*q[min(i+1,b)]+q[min(i+2,b)])*u**3))(min(int(w),b), w-int(w)); ws = np.linspace(a,b,(b-a)*6+1); n = len(ws)-1; me = bpy.data.meshes.new("tr"); vs = [tuple(g(q,w)) for w in ws for q in (t0,t1)]; me.from_pydata(vs, [], [(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)]); me.materials.append(TRL); o = link(bpy.data.objects.new("tr", me)); o.visible_shadow = False; al = np.where((F >= b-1) & (F < b+dur), .10*(1-(F-b+1)/(dur+1))**1.5, 0); bake(o,"color",np.stack([F*0+1]*3+[al],1)); bake(o,"scale",(al > 0)[:,None]*np.ones((1,3)))
def fr_(d): return at(d)
trail(fr_(24),fr_(30),v0,v1); trail(fr_(53),fr_(58),h0,h1); trail(fr_(83),fr_(89),v0,v1); trail(fr_(114),fr_(121),h0,h1,14); trail(22,38,h0,h1,14)
def sparks(f0, hold, c0, g, end):
    for i in range(int(60*g)):
        d = np.array([R.gauss(0,.8),R.gauss(0,1),R.gauss(.4,.9)]); d /= np.linalg.norm(d); sp = R.uniform(.04,.15); t = np.where((F >= f0) & (F < end), np.maximum(F-f0-hold*.6,0)+.4, -1.0); q = np.maximum(t,0); lf = R.uniform(8,20); o = box((.010,R.uniform(.06,.2),.010),SPK); o.visible_shadow = False; bake(o,"location",np.array(c0)+d*(.03+sp*q*np.exp(-q/20))[:,None]-np.array([0,0,1])*(.002*q*q)[:,None]); o.rotation_euler = Vector(d).to_track_quat("Y","Z").to_euler(); bake(o,"scale",((t >= 0)*np.clip(1-q/lf,0,1))[:,None]*np.ones((1,3)))
for d in CLASH: f0 = fr_(d); sparks(f0, CLASH[d], (Vector(v0[f0])+Vector(h0[f0]))/2, 1 if d == 30 else .7, f0+40)
fl = link(bpy.data.objects.new("fl", bpy.data.lights.new("fl","POINT"))); fl.data.color = lin("#FFD9A0")[:3]; fl.data.use_shadow = False; e_ = np.zeros(END+1); lp = np.zeros((END+1,3)); 
for d in CLASH: f0 = fr_(d); t = F-f0; on1 = (t >= 0) & (t < 24); e_ += on1*170*np.exp(-np.maximum(t-CLASH[d],0)/3); lp[on1] = (Vector(v0[f0])+Vector(h0[f0]))/2+Vector((.4,0,0))
bake(fl.data,"energy",e_); bake(fl,"location",lp)
f0 = fr_(152); bp0 = v.track["chest"][f0]
for i in range(260):
    d = np.array([R.gauss(0,1),R.gauss(0,1),R.gauss(0,1)]); d /= np.linalg.norm(d); st = np.array([bp0.x+R.gauss(0,.14),bp0.y+R.gauss(0,.12),R.uniform(.1,1.8)]); t = np.where((F >= f0) & (F < OUTR), F-f0, -1.0); q = np.maximum(t,0); sp = R.uniform(.02,.07); o = link(bpy.data.objects.new("lb", one)); bake(o,"location",st+d*(sp*14*(1-np.exp(-q/14)))[:,None]+np.stack([q*R.uniform(.004,.02), q*0, .006*q-.00022*q*q],1)); bake(o,"scale",((t >= 0)*R.uniform(1,1.9))[:,None]*np.ones((1,3))); bake(o,"rotation_euler",q[:,None]*np.array([[R.uniform(-.25,.25) for _ in range(3)]]))
# ---- cameras ----
def shk(f):
    s_ = 0
    for d in CLASH: t = f-fr_(d)-CLASH[d]; s_ += .05*math.exp(-t/6) if 0 <= t < 30 else 0
    return s_*math.sin(f*2.7), s_*math.sin(f*3.5)
shot("hook",0,HOOK,lambda u,f:((4.5-.25*u,.85+1.95*ease((f-24)/16),.66),(-.6,.95+1.85*ease((f-24)/16),1.22),-2,30))
wy = lambda f: -8.4+.038*(f-WALK)
shot("walk",WALK,SEE,lambda u,f:((.62-.5*u,wy(f)-3.0,1.62),(.1,wy(f)+3,1.22),0,32))
shot("see",SEE,DUEL,lambda u,f:((.98-.34*u,-1.5+.5*u,1.42-.1*u),(-.08,2.0,1.12),0,33),3.2)
def duel(u, f): a, b = shk(f); d = C[f]; k = ease((d-100)/16); y = .86+.1*k; x = 4.55-.35*ease(d/30)+.2*k; return (x,y-.7*math.cos(u*2.2)+a,.98-.3*k+b),(0,y+.02+a,1.1),0,31
shot("duel",DUEL,at(116),duel); shot("cut",at(116),AFTER,lambda u,f:((4.6,2.75,.66),(-.4,2.85,1.08),0,26)); shot("after",AFTER,OUTR,lambda u,f:((2.35-.2*u,5.55-.2*u,.95+.1*u),(.35,2.6+.6*u,1.0),0,30),4)
oy = lambda f: 5.8+.038*(f-OUTR)
shot("out",OUTR,END,lambda u,f:((.5+.5*u,oy(f)-3.2-1.0*u,1.0+.9*u),(-.25*u,oy(f)+3,1.35),0,30))
def pre(f): sc.render.use_motion_blur = f not in CUTS and f+1 not in CUTS and f not in (AFTER, AFTER-1, at(116), at(116)-1)
if __name__ == "__main__": sc.eevee.shadow_pool_size = "1024"; render(OUT, JOBS, pre)
