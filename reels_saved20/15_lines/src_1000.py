from bl import *
from extra import *
sc = bpy.context.scene; R = random.Random(11); END = 511; F = np.arange(END+1); Q90 = (math.pi/2,0,0); fbm = lambda x, y, z=0.0, o=5: sum(noise.noise(Vector((x*2**i,y*2**i,z+i*7)))/2**i for i in range(o)); ridge = lambda x, y, z=0.0, o=6: sum((1-abs(noise.noise(Vector((x*2**i,y*2**i,z+i*5)))*1.6))**2/2**i for i in range(o))
# sky: dusk gradient, thin clouds, stars, moon
W = bpy.data.worlds.new("dusk"); sc.world = W; W.use_nodes = True; N = NT(W.node_tree); bg = next(n for n in W.node_tree.nodes if n.type == "BACKGROUND"); g = N.n("ShaderNodeTexCoord").outputs["Generated"]; s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], g); z = s.outputs[2]
sky = N.mix(N.rng(z,-.02,.16), lin("#F0A07A"), N.mix(N.rng(z,.08,.34), lin("#7E6FA8"), N.mix(N.rng(z,.24,.8), lin("#27407E"), lin("#0A1230"))))
mp = N.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.2,1.2,6.5); N.put(mp.inputs[0], g); cl = N.m("MULTIPLY", N.rng(N.noise(mp.outputs[0],1.7,10,.62),.50,.74), N.rng(z,.03,.16)); sky = N.mix(N.m("MULTIPLY",cl,.55), sky, N.mix(N.rng(z,.1,.4), lin("#FFC0A0"), lin("#5E6CA8")))
vo = N.n("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 95; N.put(vo.inputs["Vector"], g); tw = N.noise(g,40,2); st = N.m("MULTIPLY", N.m("MULTIPLY", N.rng(vo.outputs["Distance"],.10,.02), N.rng(tw,.48,.72)), N.m("MULTIPLY", N.rng(z,.16,.42), N.m("SUBTRACT",1,cl))); N.put(bg.inputs[0], N.mix(st, sky, lin("#FFFFFF"))); N.put(bg.inputs[1], N.m("ADD", .85, N.m("MULTIPLY", st, 3.0)))
m, N, p, o = material("moon"); P = N.n("ShaderNodeTexCoord").outputs["Object"]; e = N.n("ShaderNodeEmission"); N.put(e.inputs[0], N.mix(N.rng(N.noise(P,.55,7,.6),.40,.62), lin("#FFF6E0"), lin("#B9B4B6"))); e.inputs[1].default_value = 2.4; N.t.links.new(e.outputs[0], o.inputs[0]); moon = ball((2.6,2.6,2.6), m, loc=(15.5,118,50)); moon.visible_shadow = False
def fogged(N, p, o, near, far, top, col="#8A7FA6", k=.85): d = N.n("ShaderNodeCameraData").outputs["View Distance"]; e = N.n("ShaderNodeEmission"); e.inputs[0].default_value = lin(col); e.inputs[1].default_value = k; x = N.n("ShaderNodeMixShader"); N.put(x.inputs[0], N.rng(d,near,far,0,top)); N.t.links.new(p.outputs[0],x.inputs[1]); N.t.links.new(e.outputs[0],x.inputs[2]); N.t.links.new(x.outputs[0],o.inputs[0])
# mountains with snow that sits only on gentle, high ground
def range_(y0, y1, hgt, sd, snowline, tint, nx=230, ny=90):
    def f(bm):
        V = [[bm.verts.new((x, y, hgt*(ridge(x*.021+sd,y*.021,sd)-.80)*min(1,(y-y0)/16)*(1-.25*abs(x)/110)-1)) for x in np.linspace(-115,115,nx)] for y in np.linspace(y0,y1,ny)]
        for i in range(ny-1):
            for j in range(nx-1): bm.faces.new((V[i][j],V[i][j+1],V[i+1][j+1],V[i+1][j]))
    m, N, p, o = material("mountain"); G = N.n("ShaderNodeNewGeometry"); s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], G.outputs["Position"]); t = N.n("ShaderNodeSeparateXYZ"); N.put(t.inputs[0], G.outputs["Normal"]); n = N.noise(G.outputs["Position"],.22,9,.65); hh = N.m("ADD", s.outputs[2], N.m("MULTIPLY", N.m("SUBTRACT",n,.5), 16)); sn = N.m("MULTIPLY", N.rng(hh,snowline,snowline+7), N.rng(t.outputs[2],.42,.66)); N.put(p.inputs["Base Color"], N.mix(sn, N.mix(n, lin("#2A2C3C"), lin(tint)), lin("#E6ECFA"))); p.inputs["Roughness"].default_value = .9; N.put(p.inputs["Normal"], N.bump(n,.7,.8)); fogged(N,p,o,40,190,.80); return mesh("range", f, m, smooth=True)
range_(62,150,30,3.1,13,"#5B5468"); range_(40,62,9.5,7.7,30,"#33403F",nx=200,ny=50)
# shore: height field, beach, dirt path, moss
def gz(x, y): shore = -3.7+.9*fbm(x*.16,2.0,1)+.05*abs(x); d = y-shore; base = .32*math.tanh(d*.55) if d > 0 else d*.22; lift = max(0,y-5)*.055+max(0,abs(x)-6)*.05; flat_ = 1-math.exp(-((x/3.4)**2+((y-.1)/2.8)**2)**2); return base+(lift+.22*fbm(x*.32,y*.32,4)+.05*fbm(x*1.7,y*1.7,9))*flat_*min(1,max(.12,d*.6))
def shoref(bm):
    xs, ys = np.concatenate([np.linspace(-46,-11,50)[:-1],np.linspace(-11,11,210),np.linspace(11,46,50)[1:]]), np.concatenate([np.linspace(-9,9,190),np.linspace(9,46,70)[1:]]); V = [[bm.verts.new((x,y,gz(x,y))) for x in xs] for y in ys]
    for i in range(len(ys)-1):
        for j in range(len(xs)-1): bm.faces.new((V[i][j],V[i][j+1],V[i+1][j+1],V[i+1][j]))
m, N, p, o = material("ground"); G = N.n("ShaderNodeNewGeometry").outputs["Position"]; s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], G); n1, n2 = N.noise(G,1.1,8,.65), N.noise(G,16,6,.7); wet = N.rng(s.outputs[2],.02,.17); path = N.m("MULTIPLY", N.rng(N.m("ABSOLUTE", N.m("ADD", s.outputs[0], N.m("MULTIPLY", N.m("SUBTRACT",n1,.5),1.3))),.45,.95,1,0), N.rng(s.outputs[1],-1.2,-1.9)); moss = N.rng(n1,.44,.60); c = N.mix(moss, lin("#4A3B26"), lin("#3F5226")); c = N.mix(path, c, lin("#7A6244")); c = N.mix(N.rng(s.outputs[2],.12,.28), N.mix(n2,lin("#6E6048"),lin("#8E7D60")), c); N.put(p.inputs["Base Color"], N.mix(wet, lin("#2A241C"), c)); N.put(p.inputs["Roughness"], N.rng(s.outputs[2],.0,.2,.25,.95)); N.put(p.inputs["Normal"], N.bump(N.m("ADD",n2,n1),.6,.05)); mesh("shore", shoref, m, smooth=True)
# lake: two moving ripple fields, darker with depth
m, N, p, o = material("water"); G = N.n("ShaderNodeNewGeometry").outputs["Position"]; W1, W2 = [N.n("ShaderNodeTexNoise", noise_dimensions="4D") for _ in (0,1)]; MA = N.n("ShaderNodeMapping"); MA.inputs["Scale"].default_value = (.55,1.5,1); N.put(MA.inputs[0], G)
for q, (nd, sc_, sp_) in enumerate(((W1,1.0,.010),(W2,4.6,.022))): N.put(nd.inputs["Vector"], MA.outputs[0]); nd.inputs["Scale"].default_value = sc_; nd.inputs["Detail"].default_value = 3; nd.inputs["W"].default_value = q*3; nd.inputs["W"].keyframe_insert("default_value", frame=0); nd.inputs["W"].default_value = q*3+sp_*END; nd.inputs["W"].keyframe_insert("default_value", frame=END)
for layer in m.node_tree.animation_data.action.layers:
    for strip_ in layer.strips:
        for bag in strip_.channelbags:
            for fc in bag.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
p.inputs["Base Color"].default_value = lin("#0B2230"); p.inputs["Roughness"].default_value = .045; p.inputs["IOR"].default_value = 1.33; p.inputs["Specular IOR Level"].default_value = .75; N.put(p.inputs["Normal"], N.bump(N.m("ADD", N.m("MULTIPLY",W1.outputs[0],1.0), N.m("MULTIPLY",W2.outputs[0],.16)),.20,.09)); lake = box((260,130,.02), m, loc=(0,-20,0))
# paint box
def wood(name, a, b, rough=.75, along=(6,6,.7), k=2.4, moss_=0.0):
    m, N, p, o = material(name); P = N.n("ShaderNodeTexCoord").outputs["Object"]; mp = N.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = along; N.put(mp.inputs[0], P); rn = N.n("ShaderNodeObjectInfo").outputs["Random"]; v = N.n("ShaderNodeVectorMath", operation="ADD"); N.put(v.inputs[0], mp.outputs[0]); cb = N.n("ShaderNodeCombineXYZ"); N.put(cb.inputs[0], N.m("MULTIPLY",rn,37)); N.put(cb.inputs[2], N.m("MULTIPLY",rn,11)); N.put(v.inputs[1], cb.outputs[0]); n = N.noise(v.outputs[0],k,9,.68); w = N.noise(v.outputs[0],k*7,4,.6); c = N.mix(N.m("ADD", N.m("MULTIPLY",n,.75), N.m("MULTIPLY",rn,.30)), lin(a), lin(b))
    if moss_: G = N.n("ShaderNodeNewGeometry").outputs["Position"]; c = N.mix(N.m("MULTIPLY", N.rng(N.noise(G,1.5,7,.7),.54,.66), moss_), c, lin("#4F6A2C"))
    N.put(p.inputs["Base Color"], c); p.inputs["Roughness"].default_value = rough; N.put(p.inputs["Normal"], N.bump(N.m("ADD",n,N.m("MULTIPLY",w,.4)),.65,.02)); return m
LOG, PLK, SHG, OLD, BRK = wood("log","#3E2212","#9A6234",.7), wood("plank","#4A3018","#A37A4C",.8,(6,.7,6)), wood("shingle","#2B1E1A","#6B5044",.9,(7,2,2),2.0,.85), wood("old","#4C443A","#8C8070",.85,(6,.8,6)), wood("bark","#1C130E","#5A4334",.95,(5,5,.9))
IRN, BRASS, BLK = flat("iron","#1C1C20",.45,.8), flat("brass","#D7A24C",.25,1), flat("black","#0B0908",.6); GLS = glass("pane", face=.05, edge=.5)
m, N, p, o = material("stone"); P = N.n("ShaderNodeTexCoord").outputs["Object"]; rn = N.n("ShaderNodeObjectInfo").outputs["Random"]; n = N.noise(P,5,9,.7); N.put(p.inputs["Base Color"], N.mix(N.m("ADD",N.m("MULTIPLY",n,.6),N.m("MULTIPLY",rn,.5)), lin("#3E3C40"), lin("#A09A92"))); p.inputs["Roughness"].default_value = .9; N.put(p.inputs["Normal"], N.bump(n,.8,.03)); STN = m
def rockf(bm, sd=0): bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); [setattr(v,"co",v.co*(1+.34*noise.noise(v.co*1.1+Vector((sd,0,0)))+.10*noise.noise(v.co*3.2+Vector((sd,3,0))))) for v in bm.verts]
def proto(name, f, mat, smooth=True): o = mesh(name, f, mat, smooth=smooth); me = o.data; bpy.data.objects.remove(o); return me
def put(me, loc, scl, rot=(0,0,0), parent=None): o = link(bpy.data.objects.new(me.name, me), parent); o.location = loc; o.scale = scl if hasattr(scl,"__len__") else (scl,)*3; o.rotation_euler = rot; return o
ROCKS = [proto("rock", lambda bm: rockf(bm, k*9.0), STN) for k in range(5)]
# ---- cabin: stacked logs with crossing ends ----
HW, HD, LR, NL = 2.1, 1.6, .135, 10; FLOOR = .42; TOP = FLOOR+NL*LR*1.86
def logs(length, x, y, z, turn, cuts=()):
    spans = [(-length/2,length/2)]
    for a, b in cuts: spans = [q for s0, s1 in spans for q in ((s0,min(s1,a)),(max(s0,b),s1)) if q[1]-q[0] > .05]
    for a, b in spans: c = (a+b)/2; cyl(LR*R.uniform(.94,1.05), b-a, LOG, r2=LR*R.uniform(.92,1.03), loc=(x+(c if not turn else 0), y+(c if turn else 0), z), rot=(math.pi/2 if turn else 0, 0 if turn else math.pi/2, 0), smooth=True, seg=18)
WIN = ((-1.25,.38),(1.25,.38)); DOORW = .46; WZ = (FLOOR+.62, FLOOR+1.55)
for i in range(NL):
    z = FLOOR+LR+i*LR*1.86; ov = .34+R.uniform(-.05,.05); opens = [(-DOORW,DOORW)] if z < FLOOR+1.95 else []
    if WZ[0] < z < WZ[1]: opens += [(c-w,c+w) for c, w in WIN]
    logs(2*(HW+ov), 0, -HD, z, False, sorted(opens)); logs(2*(HW+ov), 0, HD, z, False)
    for q in (-1,1): logs(2*(HD+ov), q*HW, 0, z+LR*.93, True, [(-.42,.42)] if WZ[0] < z < WZ[1] else [])
chink = flat("chink","#8C7A62",.95); [box((dx_,dy_,TOP-FLOOR), chink, loc=(cx_,cy_,(TOP+FLOOR)/2)) for dx_, dy_, cx_, cy_ in ((2*HW-.1,.06,0,HD-.02),(.06,2*HD-.1,-HW,0),(.06,2*HD-.1,HW,0))]; box((2*HW,2*HD,.1), PLK, loc=(0,0,FLOOR))
for x0, x1 in ((-HW,-1.63),(-.87,-DOORW),(DOORW,.87),(1.63,HW)): box((x1-x0,.05,TOP-FLOOR), chink, loc=((x0+x1)/2,-HD,(TOP+FLOOR)/2))
for c, w in WIN: [box((2*w,.05,z1-z0), chink, loc=(c,-HD,(z0+z1)/2)) for z0, z1 in ((FLOOR,WZ[0]),(WZ[1],TOP))]
# gables, rafters, and a roof made of single shingles
PITCH, RISE = .70, 1.75; EAVE = .55; SL = math.hypot(HW+EAVE, RISE*(HW+EAVE)/HW); AN = math.atan2(RISE, HW)
for q in (-1,1):
    n = 15
    for i in range(n): x = -HW+(i+.5)*2*HW/n; h = RISE*(1-abs(x)/HW); box((2*HW/n-.012,.05,h+.06), OLD if q > 0 else PLK, loc=(x,q*(HD-.01),TOP+h/2), bevel=.006)
    box((.62,.06,.62), PLK, loc=(0,q*(HD+.02),TOP+.62), rot=(0,math.pi/4,0), bevel=.01); box((.42,.08,.42), flat("attic","#FFB45A",.6,0,0,3.2), loc=(0,q*(HD+.025),TOP+.62), rot=(0,math.pi/4,0)); [box((a,.1,b), PLK, loc=(0,q*(HD+.03),TOP+.62), rot=(0,math.pi/4,0)) for a, b in ((.03,.44),(.44,.03))]
for sd in (-1,1):
    for y in np.linspace(-HD-.62,HD+.45,9): box((SL+.05,.09,.13), PLK, loc=(sd*(HW+EAVE)/2,y,TOP+RISE-RISE*(HW+EAVE)/HW/2-.02), rot=(0,sd*AN,0), bevel=.01)
    rows = 17
    for r_ in range(rows):
        t = (r_+.5)/rows; y = -HD-.72
        while y < HD+.55: w = R.uniform(.13,.24); d = SL*(1-t); x = sd*d*math.cos(AN); z = TOP+RISE-d*math.sin(AN)+.105+.004*R.random(); box((SL/rows*1.75,w-.008,.022), SHG, loc=(x,y+w/2,z), rot=(R.uniform(-.02,.02),sd*(AN-.075+R.uniform(-.02,.02)),R.uniform(-.03,.03))); y += w
    [box((SL+.1,.045,.19), OLD, loc=(sd*(HW+EAVE)/2,y,TOP+RISE-RISE*(HW+EAVE)/HW/2+.03), rot=(0,sd*AN,0), bevel=.01) for y in (-HD-.74,HD+.57)]
for i in range(12): box((.17,.32,.03), SHG, loc=(.055*(-1)**i,-HD-.6+i*.35,TOP+RISE+.14), rot=(0,.6*(-1)**i,0)); 
# windows: frame, bars, glass, curtain, lamplight
GLOWW = flat("lamplight","#FFB458",.6,0,0,3.4); CUR = flat("curtain","#C9553A",.9,0,0,.5)
for c, w in WIN:
    zc, hh = (WZ[0]+WZ[1])/2, (WZ[1]-WZ[0])/2; box((2*w,.03,2*hh), GLS, loc=(c,-HD-.03,zc)); box((2*w+.3,.02,2*hh+.3), GLOWW, loc=(c,-HD+.62,zc)); [box(sz, OLD, loc=(c+dx,-HD-.10,zc+dz), bevel=.012) for sz, dx, dz in (((.09,.12,2*hh+.2),-w-.03,0),((.09,.12,2*hh+.2),w+.03,0),((2*w+.26,.14,.10),0,hh+.05),((2*w+.34,.2,.08),0,-hh-.05))]; [box(sz, OLD, loc=(c,-HD-.05,zc+dz)) for sz, dz in (((.035,.04,2*hh),0),((2*w,.04,.035),.12))]
    for q in (-1,1): slab([(0,-hh),(q*.20,-hh),(q*.13,-.05),(q*.24,hh),(0,hh)], .02, CUR, loc=(c-q*w,-HD+.06,zc), rot=Q90)
    box((2*w+.24,.22,.18), PLK, loc=(c,-HD-.24,WZ[0]-.20), bevel=.01); [ball((.055,.055,.055), flat("bloom","#E8505B" if k % 2 else "#FFD9E0",.7), loc=(c-w+.05+k*.085,-HD-.25+R.uniform(-.06,.06),WZ[0]-.06+R.uniform(-.02,.05))) for k in range(10)]
box((2*DOORW,.08,1.92), PLK, loc=(0,-HD+.02,FLOOR+.96)); [box((.15,.03,1.88), PLK, loc=(-.375+.15*i,-HD-.04,FLOOR+.95), bevel=.012) for i in range(6)]; [box((.5,.02,.045), IRN, loc=(-.18,-HD-.065,FLOOR+z), bevel=.006) for z in (.35,1.55)]; torus_ = [((.36+.045*math.cos(t)),-HD-.075,FLOOR+.95+.045*math.sin(t)) for t in np.linspace(0,6.283,13)]; tube(torus_, .011, BRASS); [box(sz, OLD, loc=(x,-HD-.07,z), bevel=.012) for sz, x, z in (((.10,.14,2.0),-DOORW-.03,FLOOR+1.0),((.10,.14,2.0),DOORW+.03,FLOOR+1.0),((1.14,.16,.12),0,FLOOR+2.0))]
# porch, posts, rail, steps, rocking bench, lantern
for i in range(24): box((.19,1.25,.05), OLD, loc=(-HW-.12+i*.198-.02,-HD-.72,FLOOR-.03+R.uniform(-.004,.004)), rot=(0,0,R.uniform(-.006,.006)), bevel=.006)
for x in (-HW-.05,-.72,.72,HW+.05): cyl(.065,TOP-FLOOR+.05,LOG,loc=(x,-HD-1.22,(TOP+FLOOR)/2),smooth=True,seg=14); cyl(.09,.5,OLD,loc=(x,-HD-1.22,FLOOR-.28),smooth=True,seg=14)
box((2*HW+.5,.12,.14), LOG, loc=(0,-HD-1.22,TOP+.02), bevel=.02); [box((1.38,.05,.06), OLD, loc=(q*1.42,-HD-1.22,FLOOR+z), bevel=.01) for q in (-1,1) for z in (.28,.72)]; [cyl(.018,.46,OLD,loc=(q*(.85+.115*k),-HD-1.22,FLOOR+.5),seg=8) for q in (-1,1) for k in range(11)]; [box((1.3,.30,.07), OLD, loc=(0,-HD-1.48-.27*k,FLOOR-.12-.12*k), bevel=.012) for k in range(3)]
[box((R.uniform(.16,.24),1.62,.026), SHG, loc=(-HW-.35+i*.205,-HD-.70,TOP+.16+.0*i), rot=(.17,0,R.uniform(-.01,.01))) for i in range(24)]
box((.95,.34,.045), PLK, loc=(1.42,-HD-.42,FLOOR+.42), bevel=.01); [box((.05,.32,.42), PLK, loc=(1.42+q*.42,-HD-.42,FLOOR+.2)) for q in (-1,1)]; box((.95,.04,.34), PLK, loc=(1.42,-HD-.26,FLOOR+.66), rot=(-.18,0,0), bevel=.01)
LT = null("lantern", None, (-.72,-HD-1.02,TOP-.08)); bake(LT,"rotation_euler",np.stack([.05*np.sin(F*.06),.07*np.sin(F*.047+1),F*0],1)); tube([(0,0,0),(0,0,-.16)], .006, IRN, parent=LT); cyl(.075,.02,IRN,loc=(0,0,-.17),parent=LT); cyl(.075,.025,IRN,loc=(0,0,-.40),parent=LT); [cyl(.006,.22,IRN,loc=(.065*math.cos(a),.065*math.sin(a),-.285),parent=LT,seg=8) for a in (0,1.57,3.14,4.71)]; fl = ball((.035,.035,.065), flat("wickfire","#FFC46A",.5,0,0,30), loc=(0,0,-.29), parent=LT); fl.visible_shadow = False
def lamp(loc, power, col, size=.1, parent=None, flick=0): l = link(bpy.data.objects.new("lamp", bpy.data.lights.new("lamp","POINT")), parent); l.location = loc; l.data.color = lin(col)[:3]; l.data.shadow_soft_size = size; bake(l.data,"energy",power*(1+flick*(np.sin(F*.83)*.5+np.sin(F*2.1+1)*.3+np.sin(F*3.7)*.2))); return l
lamp((0,0,-.30),16,"#FFB25A",.04,LT,.10); lamp((0,-.4,FLOOR+1.2),120,"#FFAB55",.2,None,.03); [lamp((c,-HD-.5,FLOOR+1.1),13,"#FFA850",.25) for c, w in WIN]
# chimney laid stone by stone, and slow smoke
for k in range(17):
    for j in range(7): a = j*2*math.pi/7+k*.45; q = .27/max(abs(math.cos(a)),abs(math.sin(a))); put(R.choice(ROCKS), (1.25+min(.27,q*.9)*math.cos(a)*1.15,.75+min(.27,q*.9)*math.sin(a)*1.15,TOP+.30+k*.135), (R.uniform(.13,.17),R.uniform(.12,.16),.085), (R.uniform(-.15,.15),R.uniform(-.15,.15),R.random()*6))
box((.84,.84,.09), STN, loc=(1.25,.75,TOP+2.62), bevel=.03); cyl(.17,.2,BLK,loc=(1.25,.75,TOP+2.72)); SMK = dust("smoke","#B9B4C8",.35)
for i in range(26): t = ((F+i*12.0) % 312)/312; o = ball((1,1,1), SMK); o.visible_shadow = False; bake(o,"location",np.stack([1.25+2.3*t**1.5+.18*np.sin(t*9+i),.75+.3*t,TOP+2.75+4.4*t**.85],1)); sz = .13+.95*t**.9; bake(o,"scale",np.stack([sz,sz,sz*.9],1)); bake(o,"color",np.stack([F*0+1,F*0+1,F*0+1,.22*np.sin(math.pi*np.clip(t*1.02,0,1))**.7*(1-t*.55)],1)); bake(o,"rotation_euler",np.stack([t*2+i,t*1.4,F*0+i],1))
# firewood, chopping block with axe, barrel, crates
for r_ in range(6): [cyl(.085,.62,BRK,loc=(HW+.62+.0*k,-1.05+k*.175+.0875*(r_ % 2),gz(2.8,0)+.10+r_*.152),rot=(0,math.pi/2,0),smooth=True,seg=12) for k in range(11-r_ % 2)]
bx, by = -3.05, -1.9; bz = gz(bx,by); cyl(.24,.46,BRK,loc=(bx,by,bz+.2),smooth=True,seg=22); cyl(.225,.012,PLK,loc=(bx,by,bz+.436),seg=22); tube([(bx+.02,by,bz+.52),(bx+.28,by-.04,bz+.92),(bx+.40,by-.05,bz+1.08)], .017, PLK); slab([(-.05,-.06),(.13,-.09),(.15,.07),(-.05,.05)], .035, IRN, loc=(bx-.02,by,bz+.52), rot=(math.pi/2,.8,0)); ry = -2.55; cyl(.21,.56,LOG,loc=(2.55,ry,gz(2.55,ry)+.28),smooth=True,seg=24); [cyl(.222,.035,IRN,loc=(2.55,ry,gz(2.55,ry)+z),seg=24) for z in (.12,.44)]
# ---- dock and rowboat ----
DX = .25
for i in range(26): y = -3.35-i*.205; box((1.22+R.uniform(-.05,.05),.18,.045), OLD, loc=(DX+R.uniform(-.02,.02),y,.30+R.uniform(-.008,.008)), rot=(R.uniform(-.012,.012),R.uniform(-.012,.012),R.uniform(-.02,.02)), bevel=.008); [cyl(.010,.006,IRN,loc=(DX+q*.5,y,.326),seg=8) for q in (-1,1)]
for y in (-3.7,-5.2,-6.7,-8.3): [cyl(.075,1.5,LOG,loc=(DX+q*.62,y,.02),smooth=True,seg=14) for q in (-1,1)]; box((1.3,.09,.10), OLD, loc=(DX,y,.23))
BT = null("boat", None, (1.75,-6.3,.05)); bake(BT,"location",np.stack([1.75+.03*np.sin(F*.02),-6.3+.05*np.sin(F*.013),.05+.018*np.sin(F*.05)],1)); bake(BT,"rotation_euler",np.stack([.018*np.sin(F*.043),.030*np.sin(F*.05+1),.22+.03*np.sin(F*.016)],1)); HUL = wood("hull","#7A1F1A","#A83A2C",.5,(6,.6,6)); INS = wood("inside","#5C4128","#A17A4E",.7,(6,.6,6))
def hullf(bm, off=0.0):
    V = []
    for t in np.linspace(0,1,26): w = .52*math.sin(math.pi*(.10+.80*t)**.85)**.75*(1 if t < .93 else .9)-off; y = -1.35+2.7*t; keel = -.16+.20*abs(2*t-1)**3+off; top = .26+.12*abs(2*t-1)**2; V.append([bm.verts.new((max(.02,w)*math.sin(a)*1.0 if abs(a) < 1.57 else max(.02,w)*(1 if a > 0 else -1), y, keel+(top-keel)*(1-math.cos(a))**.9)) for a in np.linspace(-1.5708,1.5708,15)])
    for i in range(25):
        for j in range(14): bm.faces.new((V[i][j],V[i][j+1],V[i+1][j+1],V[i+1][j]) if off == 0 else (V[i][j],V[i+1][j],V[i+1][j+1],V[i][j+1]))
mesh("hull", hullf, HUL, parent=BT, smooth=True).modifiers.new("t","SOLIDIFY").thickness = .025; [box((.88*w,.20,.03), INS, loc=(0,y,.13), parent=BT, bevel=.008) for y, w in ((-.62,.88),(.05,1.08),(.72,.86))]
for q in (-1,1): tube([(q*.30,-.75,.20),(q*.42,.55,.30),(q*.50,1.25,.36)], .017, INS, parent=BT); box((.10,.36,.018), INS, loc=(q*.27,-.98,.18), rot=(.08,0,-q*.09), parent=BT, bevel=.006)
tube([(1.62,-5.05,.38),(1.35,-4.95,.14),(1.05,-4.98,.16),(DX+.64,-5.2,.55)], .011, flat("rope","#B79B6A",.9)); [tube([(DX+.62+.09*math.cos(t),-5.2+.09*math.sin(t),.60+.004*t) for t in np.linspace(0,18,60)], .011, flat("rope2","#B79B6A",.9))]
# ---- pines: trunk, drooping boughs, real needles ----
m, N, p, o = material("needles"); rn = N.n("ShaderNodeObjectInfo").outputs["Random"]; P = N.n("ShaderNodeTexCoord").outputs["Object"]; N.put(p.inputs["Base Color"], N.mix(N.m("ADD",N.m("MULTIPLY",N.noise(P,3,4),.6),N.m("MULTIPLY",rn,.4)), lin("#122A20"), lin("#3E6A3E"))); p.inputs["Roughness"].default_value = .65; fogged(N,p,o,16,75,.72); NDL = m
def pinef(bm, sd):
    q = random.Random(sd)
    for lv in range(30):
        t = lv/30; z = .10+.90*t; r = .245*(1-t)**.82+.012; nb = int(11-6*t)
        for k in range(nb):
            a = k*2*math.pi/nb+lv*1.9+q.uniform(-.2,.2); rr = r*q.uniform(.75,1.12); d = Vector((math.cos(a),math.sin(a),0)); s = Vector((-d.y,d.x,0)); nn = int(9+26*(1-t))
            for i in range(nn): u = (i+q.random())/nn; c = d*rr*u+Vector((0,0,z-.16*rr*u-.5*rr*u*u*.35)); w = rr*.34*(1-u*.72); sg = 1 if i % 2 else -1; tip = c+s*sg*w*q.uniform(.6,1.1)+d*rr*.16+Vector((0,0,-.012)); h = Vector((0,0,.0065))+d*.0045; bm.faces.new((bm.verts.new(c-h),bm.verts.new(c+h),bm.verts.new(tip)))
    [bm.faces.new((bm.verts.new((.02*math.cos(a),.02*math.sin(a),.94)),bm.verts.new((.02*math.cos(a+2),.02*math.sin(a+2),.94)),bm.verts.new((0,0,1.03)))) for a in (0,2,4)]
def trunkf(bm): bmesh.ops.create_cone(bm, cap_ends=False, segments=10, radius1=.022, radius2=.003, depth=1.0); [setattr(v,"co",v.co+Vector((0,0,.5))) for v in bm.verts]
PINES = [proto("pine", lambda bm: pinef(bm,k), NDL, False) for k in range(4)]; TRK = proto("trunk", trunkf, BRK)
def pine(x, y, h): z = gz(x,y)-.08; a = R.random()*6; o = put(R.choice(PINES),(x,y,z),(h*R.uniform(.9,1.15),h*R.uniform(.9,1.15),h),(R.uniform(-.02,.02),R.uniform(-.02,.02),a)); put(TRK,(x,y,z),h); ph = R.uniform(0,6); bake(o,"rotation_euler",np.stack([.007*np.sin(F*.045+ph),.009*np.sin(F*.037+ph*2),F*0+a],1))
[pine(x,y,h) for x, y, h in ((-3.9,1.6,6.6),(4.3,1.3,5.6),(-5.7,3.0,8.4),(6.1,3.3,8.0),(-7.4,.6,6.8),(7.7,-.2,6.2),(-3.0,4.6,7.6),(3.2,5.0,8.2),(.4,6.3,7.6),(-5.0,-1.4,3.0),(5.2,-1.2,2.6))]
for i in range(150): y = R.uniform(8,40); x = R.uniform(-1,1)*(5+y*.62); pine(x,y,R.uniform(5.5,9.5))
# ---- grass, reeds, ferns, stones ----
m, N, p, o = material("blade"); rn = N.n("ShaderNodeObjectInfo").outputs["Random"]; P = N.n("ShaderNodeTexCoord").outputs["Object"]; s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0],P); N.put(p.inputs["Base Color"], N.mix(N.rng(s.outputs[2],0,1), lin("#22301A"), N.mix(rn, lin("#6C8A3C"), lin("#A8A05A")))); p.inputs["Roughness"].default_value = .6; GRS = m
def tuftf(bm, sd, n=26, lean=.55, w=.022):
    q = random.Random(sd)
    for _ in range(n): a = q.random()*6.283; b = Vector((q.gauss(0,.12),q.gauss(0,.12),0)); d = Vector((math.cos(a),math.sin(a),0)); s = Vector((-d.y,d.x,0))*w; h = q.uniform(.5,1); l_ = q.uniform(.1,lean); v = [bm.verts.new(b-s),bm.verts.new(b+s),bm.verts.new(b+s*.7+d*l_*.3*h+Vector((0,0,.6*h))),bm.verts.new(b-s*.7+d*l_*.3*h+Vector((0,0,.6*h))),bm.verts.new(b+d*l_*h+Vector((0,0,h)))]; bm.faces.new(v[:4]); bm.faces.new((v[3],v[2],v[4]))
TUFT = [proto("tuft", lambda bm: tuftf(bm,k), GRS, False) for k in range(4)]; REED = [proto("reed", lambda bm: tuftf(bm,k+9,16,.22,.010), GRS, False) for k in range(3)]
for i in range(1500):
    x, y = R.uniform(-9,9), R.uniform(-3.6,8); z = gz(x,y)
    if z < .13 or (abs(x) < 2.75 and -3.0 < y < 1.9) or (abs(x-.1) < .8 and y < -1.5) or (HW+.2 < x < HW+1.1 and -1.4 < y < 1): continue
    s = R.uniform(.12,.34); put(R.choice(TUFT),(x,y,z-.01),(s,s,s*R.uniform(.8,1.3)),(0,0,R.random()*6))
for i in range(64): q = R.choice((-1,1)); x = q*R.uniform(2.6,8.5); y = -3.75-.045*abs(x)+.9*fbm(x*.16,2.0,1)*0+R.uniform(-.7,.25); s = R.uniform(.55,1.1); o = put(R.choice(REED),(x,y,gz(x,y)-.05),(s*.8,s*.8,s),(0,0,R.random()*6)); a = R.random()*6; bake(o,"rotation_euler",np.stack([.035*np.sin(F*.05+a),.045*np.sin(F*.042+a),F*0+a],1))
CAT = flat("cattail","#4A2A16",.9)
for i in range(26): q = R.choice((-1,1)); x, y = q*R.uniform(2.8,7), -4.0+R.uniform(-.5,.3); h = R.uniform(.8,1.25); z = gz(x,y); tube([(x,y,z),(x+.03*q,y,z+h)], .007, GRS); cyl(.024,.17,CAT,loc=(x+.03*q,y,z+h-.02),smooth=True,seg=10)
for i in range(210): x = R.uniform(-9,9); y = -3.72+.9*fbm(x*.16,2.0,1)+R.gauss(0,.35); s = abs(R.gauss(0,.10))+.035; (put(R.choice(ROCKS),(x,y,gz(x,y)+s*.15),(s*R.uniform(1,1.5),s,s*.65),(0,0,R.random()*6)) if abs(x-DX) > .8 or y > -3.2 else None)
[put(ROCKS[i % 5],(x,y,gz(x,y)+.05),(s*1.3,s,s*.75),(0,0,i*1.3)) for i, (x,y,s) in enumerate(((-4.4,-3.9,.42),(-3.7,-4.25,.28),(3.7,-4.1,.38),(4.6,-3.8,.5),(5.4,-4.3,.3),(-6.0,-4.0,.55),(-2.0,-4.0,.2),(2.6,-4.0,.18)))]
# ---- campfire with flames, embers and two log seats ----
CX, CY = -2.45, -3.0; CZ = gz(CX,CY); [put(R.choice(ROCKS),(CX+.36*math.cos(a),CY+.36*math.sin(a),CZ+.05),(.10,.085,.075),(0,0,a)) for a in np.linspace(0,6.283,12)[:-1]]; [cyl(.040,.56,BRK,loc=(CX+.08*math.cos(a),CY+.08*math.sin(a),CZ+.17),rot=(.95*math.sin(a),-.95*math.cos(a),0),smooth=True,seg=10) for a in np.linspace(0,6.283,6)[:-1]]
FIR = fire("fire",k=3.2,scale=2.2); 
for i in range(30): t = ((F*1.0+i*1.27*1.2) % 38)/38; o = ball((1,1,1), FIR); o.visible_shadow = False; a = R.uniform(0,6.28); r_ = R.uniform(0,.13); bake(o,"location",np.stack([CX+r_*math.cos(a)*(1-t*.8)+.03*np.sin(F*.3+i),CY+r_*math.sin(a)*(1-t*.8),CZ+.14+.62*t],1)); sz = (.155*(1-t)**.65+.012)*(1-np.exp(-t*14)); bake(o,"scale",np.stack([sz,sz,sz*1.7],1)); bake(o,"color",np.stack([F*0+1,F*0+1,F*0+1,1-t*.85],1))
EMB = flat("ember","#FF9A3C",.5,0,0,26); [(bake(o,"location",np.stack([CX+.10*math.cos(i)+.35*t*np.sin(t*7+i),CY+.2*t*np.cos(t*6+i),CZ+.3+2.6*t],1)),bake(o,"scale",np.repeat(np.sin(math.pi*t)[:,None],3,1)+.001),setattr(o,"visible_shadow",False)) for i, o, t in ((i,ball((.008,.008,.008),EMB),((F+i*7.3) % 95)/95) for i in range(34))]
lamp((CX,CY-.05,CZ+.55),62,"#FF8A36",.12,None,.22); [cyl(.13,1.05,BRK,loc=(CX+dx,CY+dy,gz(CX+dx,CY+dy)+.12),rot=(math.pi/2,0,rz),smooth=True,seg=16) for dx, dy, rz in ((-.95,.05,.12),(.25,.95,1.45))]
# ---- mist on the water and fireflies ----
MST = dust("mist","#A9A6C6",.40)
for i in range(16): x0, y0 = R.uniform(-9,9), R.uniform(-9.5,-4.2); o = ball((1,1,1), MST, loc=(x0,y0,.12)); o.scale = (R.uniform(1.8,3.4),R.uniform(.7,1.2),R.uniform(.35,.6)); o.visible_shadow = False; bake(o,"location",np.stack([x0+.006*F*(1 if i % 2 else -1),F*0+y0,F*0+.13],1)); bake(o,"color",np.stack([F*0+1]*3+[.018+.006*np.sin(F*.02+i)],1))
FFL = glow("firefly","#E8FF8A",22)
for i in range(46): x0, y0, z0 = R.uniform(-5.5,5.5), R.uniform(-5.2,1.5), R.uniform(.35,2.3); a, b = R.uniform(0,6), R.uniform(.012,.03); o = ball((.014,.014,.014), FFL); o.visible_shadow = False; bake(o,"location",np.stack([x0+.6*np.sin(F*b+a),y0+.4*np.cos(F*b*.8+a),z0+.25*np.sin(F*b*1.7+a)],1)); bake(o,"color",np.stack([F*0+1]*3+[np.clip(np.sin(F*.09+a*3),0,1)**2],1))
# ---- a duck family, their wakes, lily pads ----
DBR, DHD, DBL, DYL = flat("duckbody","#8A6E52",.8), flat("duckhead","#1F5A3C",.35), flat("bill","#E8A030",.4), flat("duckling","#E8C860",.8); WKE = flat("wake","#3E5474",.2)
for k in range(5):
    big = 1.0 if k == 0 else .52; D = null("duck"); lag = 0 if k == 0 else 26+k*20; tt_ = (F-lag)*.0042
    dx = -3.6+tt_*2.1; dy = -7.4+.55*np.sin(tt_*2.2); dz = .03+.008*np.sin(F*.09+k)
    bake(D,"location",np.stack([dx,dy,dz],1)); hd_ = np.arctan2(np.gradient(dy),np.gradient(dx))
    bake(D,"rotation_euler",np.stack([.05*np.sin(F*.11+k),.03*np.sin(F*.07+k),hd_],1)); D.scale = (big,big,big)
    body = loft([(-.24,.02,.02,.12),(-.17,.075,.06,.09),(-.02,.115,.085,.06),(.12,.09,.075,.07),(.19,.03,.03,.09)], DBR if k == 0 else DYL, axis="x", pw=2, parent=D)
    nk = null("neck", D, (.13,0,.10)); bob_ = np.stack([F*0,.10*np.sin(F*.13+k*2),.35*np.sin(F*.031+k)],1); bake(nk,"rotation_euler",bob_)
    tube([(0,0,0),(.03,0,.07),(.04,0,.14)], .034, DHD if k == 0 else DYL, parent=nk)
    ball((.055,.046,.048), DHD if k == 0 else DYL, loc=(.055,0,.165), parent=nk)
    ball((.045,.024,.012), DBL, loc=(.115,0,.155), parent=nk)
    [ball((.007,.006,.008), BLK, loc=(.085,q*.038,.178), parent=nk) for q in (-1,1)]
    for q in (-1,1):
        wing = ball((.13,.03,.055), DBR if k == 0 else DYL, loc=(-.03,q*.095,.09), parent=D); wing.rotation_euler = (q*.25,-.12,q*.06)
        tube([(.15,q*.05,-.01),(-.25,q*.24,-.01),(-.75,q*.44,-.012)], .003, WKE, parent=D)
PAD, LILY, YOLK = flat("lilypad","#3E6B3A",.4,0,.3), flat("lily","#F6DDE8",.6), flat("yolk","#F2C230",.6)
for i in range(30):
    x = R.uniform(-7.5,-1.6) if i % 3 else R.uniform(3.2,7.5); y = R.uniform(-6.4,-4.6); r = R.uniform(.09,.21); notch = R.random()*6
    pts = [(0,0)]+[(r*math.cos(notch+t),r*math.sin(notch+t)) for t in np.linspace(.22,6.06,20)]
    pad_ = slab(pts, .008, PAD, loc=(x,y,.035)); ph = R.random()*6
    bake(pad_,"rotation_euler",np.stack([.025*np.sin(F*.05+ph),.025*np.sin(F*.043+ph),F*0],1))
    if i % 6 == 0:
        for ring_, n_, tilt_ in ((.055,8,.55),(.035,6,1.05)):
            for j in range(n_): an_ = j*2*math.pi/n_+ring_*20; ball((.045,.016,.007), LILY, loc=(x+ring_*math.cos(an_),y+ring_*math.sin(an_),.06+.03*tilt_), rot=(0,-tilt_,an_))
        ball((.018,.018,.014), YOLK, loc=(x,y,.075))
# ---- somebody lives here: cat, boots, mug, broom, fishing rod, sign, wind chime ----
CATM, CATW = flat("cat","#C9803E",.9), flat("catwhite","#F0E4D2",.9); CP = (.42,-5.55,.33)
nap = null("nap", None, CP); breathe = 1+.035*np.sin(F*.075); bake(nap,"scale",np.stack([F*0+1.6,F*0+1.6,1.6*breathe],1))
ball((.17,.125,.085), CATM, loc=(0,0,.075), parent=nap); ball((.07,.062,.055), CATM, loc=(-.15,-.045,.075), parent=nap); ball((.03,.026,.02), CATW, loc=(-.195,-.075,.06), parent=nap)
for q in (-1,1):
    ear_ = cyl(.022,.045,CATM,r2=.002,loc=(-.155+q*.0,-.045+q*.035,.135),parent=nap,seg=10); ear_.rotation_euler = (q*-.25,0,0)
tail_ = [(.16*math.cos(t),-.02+.14*math.sin(t),.035) for t in np.linspace(.2,-2.4,14)]; tube(tail_, .02, CATM, parent=nap); ball((.024,.024,.022), CATW, loc=tail_[-1], parent=nap)
BOOT = flat("boot","#4A3A20",.5,0,.3)
for q in (0,1):
    bx_ = .60+q*.13; cyl(.045,.20,BOOT,loc=(bx_,-HD-.20,FLOOR+.10),smooth=True,seg=16)
    toe = ball((.045,.085,.040), BOOT, loc=(bx_,-HD-.255,FLOOR+.035)); toe.rotation_euler = (0,0,.12*(q*2-1))
    cyl(.049,.02,IRN,loc=(bx_,-HD-.20,FLOOR+.195),smooth=True,seg=16)
MUG = flat("mug","#D8E4E8",.25,0,.6); mug = null("mug", None, (1.66,-HD-.46,FLOOR+.445)); cyl(.030,.07,MUG,loc=(0,0,.035),parent=mug,smooth=True,seg=20); cyl(.026,.004,flat("cocoa","#3A1E10",.4),loc=(0,0,.069),parent=mug,seg=20)
tube([(.028+.018*math.sin(t),0,.035+.02*math.cos(t)) for t in np.linspace(0,math.pi,9)], .005, MUG, parent=mug)
STM = dust("steam","#E8E4F0",.5)
for i in range(6):
    t = ((F+i*11) % 66)/66; st_ = ball((1,1,1), STM); st_.visible_shadow = False; bake(st_,"location",np.stack([1.66+.02*np.sin(t*8+i),F*0-HD-.46,FLOOR+.52+.22*t],1)); sz = .014+.03*t
    bake(st_,"scale",np.stack([sz,sz,sz*1.5],1)); bake(st_,"color",np.stack([F*0+1,F*0+1,F*0+1,.30*np.sin(math.pi*t)],1))
tube([(-1.95,-HD-.18,FLOOR),(-1.86,-HD-.06,FLOOR+1.25)], .014, PLK); STRAW = flat("straw","#C9A24E",.9)
for i in range(34): a_ = R.gauss(0,.055); tube([(-1.945+a_*.3,-HD-.175,FLOOR+.24),(-1.955+a_,-HD-.19+R.gauss(0,.02),FLOOR+.01)], .004, STRAW, seg=5)
rod = [(DX+.52,-5.6,.33),(DX+.62,-6.2,.95),(DX+.80,-7.1,1.62),(DX+.98,-7.8,1.95)]; tube(rod, .009, PLK); tube([rod[-1],(DX+1.05,-8.0,1.0),(DX+1.08,-8.05,.05)], .0018, MUG, seg=5); FLT = null("float", None, (DX+1.08,-8.05,.04)); bake(FLT,"location",np.stack([F*0+DX+1.08,F*0-8.05,.04+.012*np.sin(F*.08)],1))
ball((.03,.03,.03), flat("floatred","#E03A2E",.3,0,.6), loc=(0,0,.01), parent=FLT); ball((.031,.031,.016), MUG, loc=(0,0,-.008), parent=FLT); bk_ = cyl(.10,.17,IRN,r2=.125,loc=(DX-.35,-5.9,.41),smooth=True,seg=22); tube([(DX-.35+.12*math.cos(t),-5.9,.49+.12*math.sin(t)) for t in np.linspace(0,math.pi,13)], .005, IRN)
SG = null("sign", None, (-1.35,-3.35,gz(-1.35,-3.35))); SG.rotation_euler = (0,0,-.16); cyl(.035,1.05,BRK,loc=(0,0,.5),parent=SG,smooth=True,seg=12); box((.78,.035,.24), PLK, loc=(0,-.045,.86), parent=SG, bevel=.012); text("LAKE CABIN", .115, flat("signpaint","#F1E6CC",.8), extrude=.004, loc=(0,-.066,.82), rot=Q90, parent=SG)
CH_ = null("chime", None, (.72,-HD-1.05,TOP-.10)); bake(CH_,"rotation_euler",np.stack([.07*np.sin(F*.055),.06*np.sin(F*.068+2),.4*np.sin(F*.021)],1)); cyl(.055,.012,PLK,loc=(0,0,-.10),parent=CH_,seg=18); tube([(0,0,0),(0,0,-.10)], .003, IRN, parent=CH_, seg=5)
for i in range(6): an_ = i*math.pi/3; ln_ = .16+.022*i; cyl(.007,ln_,BRASS,loc=(.042*math.cos(an_),.042*math.sin(an_),-.13-ln_/2),parent=CH_,smooth=True,seg=10)
# ---- stepping stones from dock to door, mushrooms, fallen needles ----
for i, (x, y) in enumerate(((.10,-3.42),(-.05,-3.18),(.14,-2.96))): put(ROCKS[i], (x,y,gz(x,y)+.01), (.21,.13,.035), (0,0,i*1.1))
MSH, MST2 = flat("mushcap","#B8402E",.4,0,.4), flat("mushstem","#EFE3CC",.8)
for i in range(18):
    q = R.choice((-1,1)); x, y = q*R.uniform(2.9,5.0), R.uniform(-2.6,.6); z = gz(x,y); s_ = R.uniform(.03,.065)
    cyl(s_*.35,s_*1.8,MST2,loc=(x,y,z+s_*.8),smooth=True,seg=12)
    ball((s_,s_,s_*.62), MSH, loc=(x,y,z+s_*1.75))
# ---- lantern on the dock post, wreath on the door ----
DL = null("docklamp", None, (DX-.62,-6.7,.80)); cyl(.07,.02,IRN,loc=(0,0,.01),parent=DL,seg=20)
cyl(.07,.022,IRN,loc=(0,0,.25),parent=DL,seg=20)
cyl(.035,.05,IRN,r2=.01,loc=(0,0,.285),parent=DL,seg=20)
for i in range(4): a_ = i*math.pi/2; cyl(.006,.23,IRN,loc=(.06*math.cos(a_),.06*math.sin(a_),.13),parent=DL,seg=8)
dfl = ball((.022,.022,.045), bpy.data.materials["wickfire"], loc=(0,0,.10), parent=DL)
dfl.visible_shadow = False
tube([(.055*math.cos(t),0,.27+.07*math.sin(t)) for t in np.linspace(0,math.pi,11)], .004, IRN, parent=DL)
lamp((0,0,.12), 7, "#FFB25A", .04, DL, .12)
BERRY = flat("berry","#D8232E",.25,0,.6)
wx, wz = 0, FLOOR+1.25
for i in range(120):
    a_ = i*2*math.pi/120; j_ = R.gauss(0,.018)
    sprig = put(TUFT[i % 4], (wx+(.155+j_)*math.cos(a_),-HD-.075,wz+(.155+j_)*math.sin(a_)), (.07,.07,.075))
    sprig.rotation_euler = (R.uniform(.7,1.5),a_+R.uniform(-.6,.6),R.uniform(-.5,.5))
for i in range(9): a_ = i*.698+.2; ball((.013,.013,.013), BERRY, loc=(wx+.155*math.cos(a_),-HD-.115,wz+.155*math.sin(a_)))
# ---- moths around the porch lantern ----
MOTH = flat("moth","#E8DCC0",.8)
for k in range(3):
    a_ = k*2.1
    rad_ = .16+.05*k
    mo = ball((.011,.004,.009), MOTH)
    mo.visible_shadow = False
    bake(mo,"location",np.stack([-.72+rad_*np.cos(F*.19+a_),-HD-1.02+rad_*np.sin(F*.23+a_),TOP-.36+.07*np.sin(F*.31+a_)],1))
# ---- one shooting star and a few bats ----
SHT = glow("meteor","#FFFFFF",9); T0, DUR = 300, 26
for i in range(18): u = np.clip((F-T0-i*.55)/DUR,0,1); mt = ball((.16*(1-i/20),)*3, SHT); mt.visible_shadow = False; bake(mt,"location",np.stack([-30+44*u,F*0+112,60-13*u],1)); bake(mt,"color",np.stack([F*0+1,F*0+1,F*0+1,np.sin(math.pi*u)*(1-i/18)],1))
BATM = flat("bat","#14121C",.9)
for k in range(5):
    bt_ = null("bat"); a, b, r_ = R.uniform(0,6), R.uniform(.016,.026), R.uniform(1.6,3.4); px_ = .5+r_*np.cos(F*b+a); py_ = 4+1.6*np.sin(F*b+a); pz_ = 6.4+.55*k*.6+.4*np.sin(F*b*2.3+a)
    bake(bt_,"location",np.stack([px_,py_,pz_],1)); bake(bt_,"rotation_euler",np.stack([F*0,F*0,F*b+a+math.pi/2],1)); ball((.05,.022,.022), BATM, parent=bt_)
    for q in (-1,1):
        wg = null("wing", bt_, (0,q*.015,0)); slab([(-.05,0),(.05,0),(.07,q*.13),(.0,q*.26),(-.03,q*.17),(-.06,q*.13)] if q > 0 else [(-.06,q*.13),(-.03,q*.17),(.0,q*.26),(.07,q*.13),(.05,0),(-.05,0)], .004, BATM, parent=wg)
        bake(wg,"rotation_euler",np.stack([q*.75*np.sin(F*.95+k),F*0,F*0],1))
# ---- moonlight, sunset rim, soft fill ----
sun = link(bpy.data.objects.new("moonlight", bpy.data.lights.new("moonlight","SUN"))); sun.data.energy = 1.15; sun.data.color = lin("#A9BEFF")[:3]; sun.data.angle = .03; sun.rotation_euler = (-.55,.62,.2); dk = link(bpy.data.objects.new("afterglow", bpy.data.lights.new("afterglow","SUN"))); dk.data.energy = .8; dk.data.color = lin("#FF9E78")[:3]; dk.data.angle = .4; dk.rotation_euler = (1.15,0,.75); area((-7,-9,6),(0,0,1.5),6,260,"#8FA6E8")
