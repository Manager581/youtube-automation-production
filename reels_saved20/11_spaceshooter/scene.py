"""Reel 11: one run of a space shooter. The list of targets drives everything: where the ship flies, when it fires, what blows up, and the score."""
import sys, os; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "../kit"), os.path.dirname(os.path.abspath(__file__))]
import bl; from extra import *; from nature import rock_mesh; from run import *
OUT, JOBS = start(END, exposure=.1); sc = bl.sc; R = random.Random(8); F = np.arange(END+1)
# ---- space ----
W = world("#000000", 1); N = NT(W.node_tree); bg = next(n for n in W.node_tree.nodes if n.type == "BACKGROUND"); g = N.n("ShaderNodeTexCoord").outputs["Generated"]; n1 = N.noise(g, 1.7, 9, .6); n2 = N.noise(g, 3.1, 8, .6)
neb = N.mix(N.rng(n1, .44, .74), lin("#02040B"), N.mix(N.rng(n2, .4, .62), lin("#0E5C74"), lin("#8A2A6B"))); vo = N.n("ShaderNodeTexVoronoi"); N.put(vo.inputs["Vector"], g); vo.inputs["Scale"].default_value = 95; st = N.m("MULTIPLY", N.rng(vo.outputs["Distance"], .085, .0), 5); vo2 = N.n("ShaderNodeSeparateColor"); N.put(vo2.inputs[0], vo.outputs["Color"]); st = N.m("MULTIPLY", st, N.rng(vo2.outputs[0], .45, 1)); N.put(bg.inputs[0], N.mix(N.m("MINIMUM", st, 1), neb, (1,1,1,1))); N.put(bg.inputs[1], N.m("ADD", .75, st))
sun = link(bpy.data.objects.new("sun", bpy.data.lights.new("sun","SUN"))); sun.data.energy = 4.2; sun.data.color = lin("#FFE3BE")[:3]; sun.data.angle = .01; sun.rotation_euler = (math.radians(52), math.radians(-38), 0)
rim = link(bpy.data.objects.new("rim", bpy.data.lights.new("rim","SUN"))); rim.data.energy = 1.1; rim.data.color = lin("#6FB8FF")[:3]; rim.rotation_euler = (math.radians(-60), math.radians(40), 0)
m, N, p, o = material("planet"); P = N.n("ShaderNodeVectorMath", operation="SCALE"); N.put(P.inputs[0], N.n("ShaderNodeTexCoord").outputs["Object"]); P.inputs["Scale"].default_value = 1/150; P = P.outputs[0]; s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], P); b = N.m("ADD", N.m("MULTIPLY", s.outputs[2], 6), N.m("MULTIPLY", N.noise(P, 2.2, 8, .6), 1.6)); N.put(p.inputs["Base Color"], N.mix(N.rng(N.m("FRACT", b), .2, .8), lin("#D98B4A"), lin("#6E3324"))); p.inputs["Roughness"].default_value = .9; PLN = m
pl = ball((150,)*3, PLN, loc=(105,560,95), rot=(.4,.3,0)); 
def ring(bm):
    for i in range(160):
        a, b = 2*math.pi*i/160, 2*math.pi*(i+1)/160; bm.faces.new([bm.verts.new((r*math.cos(q), r*math.sin(q), 0)) for r, q in ((195,a),(290,a),(290,b),(195,b))])
m, N, p, o = material("rings"); P = N.n("ShaderNodeTexCoord").outputs["Object"]; ln = N.n("ShaderNodeVectorMath", operation="LENGTH"); N.put(ln.inputs[0], P); c = N.n("ShaderNodeCombineXYZ"); N.put(c.inputs[0], ln.outputs["Value"]); al = N.rng(N.noise(c.outputs[0], .16, 6, .7), .4, .62, 0, .8); p.inputs["Base Color"].default_value = lin("#E8C9A0"); N.put(p.inputs["Alpha"], al); m.surface_render_method = "BLENDED"; mesh("rings", ring, m, loc=(105,560,95), rot=(.38,-.42,0))
# ---- the ship ----
HULL = flat("hull","#E8EAEE",.32,.35,.4); ORG = flat("orange","#FF6A1A",.35,.1,.6); DK = flat("dark","#1C2028",.4,.8); GL = flat("canopy","#0C2233",.06,.3,1); ENG = flat("engine","#58D0FF",.4,0,0,26); GUN = flat("gun","#8A919C",.3,1)
S = null("ship"); loft([(-2.1,.34,.3,.02),(-1.5,.52,.42,.05),(-.2,.56,.42,.05),(1.2,.4,.3,0),(2.5,.2,.15,-.06),(3.3,.05,.04,-.1)], HULL, parent=S); loft([(-.5,.05,.03,.42),(-.1,.27,.22,.42),(.5,.29,.24,.36),(1.1,.18,.12,.27),(1.45,.04,.02,.2)], GL, parent=S, pw=2)
for q in (-1,1):
    slab([(q*.4,1.0),(q*3.1,-1.2),(q*3.1,-1.9),(q*.4,-1.5)], .09, HULL, parent=S, bevel=.02); slab([(q*2.1,-.42),(q*3.12,-1.21),(q*3.12,-1.9),(q*2.1,-1.77)], .1, ORG, parent=S, loc=(0,0,.004), bevel=.02); slab([(q*.9,.55),(q*1.5,.08),(q*1.5,-1.66),(q*.9,-1.58)], .1, DK, parent=S, loc=(0,0,.003))
    cyl(.3,1.9,DK,loc=(q*.78,-1.35,.1),rot=(math.pi/2,0,0),parent=S,smooth=True); cyl(.31,.35,ORG,loc=(q*.78,-.55,.1),rot=(math.pi/2,0,0),parent=S,smooth=True); cyl(.23,.06,ENG,loc=(q*.78,-2.31,.1),rot=(math.pi/2,0,0),parent=S)
    f_ = slab([(-1.0,0),(-2.2,0),(-2.5,1.0),(-1.95,1.0)], .07, HULL, parent=S, loc=(q*.8,0,.32), rot=(math.pi/2,0,math.pi/2), bevel=.015); cyl(.05,1.9,GUN,loc=(q*3.1,-.6,0),rot=(math.pi/2,0,0),parent=S,smooth=True); cyl(.1,.8,DK,loc=(q*3.1,-1.4,0),rot=(math.pi/2,0,0),parent=S,smooth=True)
FL = glow("flame","#7FD4FF",7,"#1550FF")
for q in (-1,1): c = cyl(.17,2.0,FL,r2=.01,loc=(q*.78,-3.3,.1),rot=(math.pi/2,0,0),parent=S,caps=False,smooth=True); c.color = (1,1,1,.55); bake(c,"scale",[(1,1,.8+.25*math.sin(f*2.1+q)+.15*math.sin(f*3.7)) for f in F]); c.visible_shadow = False
pos = np.array([(ship(f)[0], 0, ship(f)[1]) for f in F]); vel = np.gradient(pos, axis=0); bake(S,"location",pos); bake(S,"rotation_euler",np.stack([np.clip(vel[:,2]*.9,-.5,.5), np.clip(vel[:,0]*1.9,-.8,.8)+roll(F), np.clip(-vel[:,0]*.7,-.4,.4)],1))
el = bpy.data.lights.new("el","POINT"); el.energy = 260; el.color = lin("#58C8FF")[:3]; link(bpy.data.objects.new("el", el), S).location = (0,-3.2,.6)
# ---- rocks and dust streaming past ----
m, N, p, o = material("rock"); P = N.n("ShaderNodeTexCoord").outputs["Object"]; n = N.noise(P, 2.4, 9, .65); N.put(p.inputs["Base Color"], N.mix(n, lin("#4A3B34"), lin("#A8907A"))); p.inputs["Roughness"].default_value = .95; N.put(p.inputs["Normal"], N.bump(n, .9, .25)); RK = m; ROCKS = [rock_mesh(f"r{i}", 40+i, RK, 4, .02, 7) for i in range(6)]
def stream(o, x, z, y0, v, span, spin=None, s=1.0, a=0, b=END+1):
    y = (y0-v*F) % span-45; ok = (y < span-45-1.5*v) & (y > -45+1.5*v) & (F >= a) & (F < b); bake(o,"location",np.stack([np.full(len(F),x),y,np.full(len(F),z)],1)); s = np.atleast_1d(s)*np.ones(3); bake(o,"scale",ok[:,None]*s[None,:])
    if spin is not None: bake(o,"rotation_euler",F[:,None]*np.array(spin)[None,:])
for i in range(95):
    a = R.uniform(0,6.283); r = R.uniform(17,75); k = R.uniform(.5,1.2)*(1+r/28); stream(link(bpy.data.objects.new("rk", R.choice(ROCKS))), r*math.cos(a), r*math.sin(a)*.9, R.uniform(0,340), 1.55, 340, [R.uniform(-.03,.03) for _ in range(3)], k)
DU = flat("dust","#BFE6FF",.5,0,0,1.6)
for i in range(130): a = R.uniform(0,6.283); r = R.uniform(4,26); stream(box((.035,1.6,.035),DU), r*math.cos(a), r*math.sin(a), R.uniform(0,150), 3.1, 150)
# ---- targets, bolts, explosions ----
FIRE = fire("fire"); BOLT = flat("bolt","#FF9A2E",.5,0,0,30); EB = flat("ebolt","#FF2A4A",.5,0,0,26); SHOCK = glow("shock","#FFC27A",5); EN = flat("enemy","#3B2D4A",.35,.6,.3); EY = flat("eye","#FF2A4A",.4,0,0,18); EN2 = flat("enemy2","#9A86B8",.3,.7)
def flash(at, x, y, z, rad, dur=20, chunks=12, v=0.0):
    age = np.clip((F-at)/dur, 0, 1); on_ = (F >= at) & (F < at+dur); yy = y-v*(F-at)
    b = ball((1,1,1), FIRE, rot=(R.random()*6,R.random()*6,0)); b.visible_shadow = False; bake(b,"location",np.stack([np.full(len(F),x),yy,np.full(len(F),z)],1)); bake(b,"scale",(on_*rad*(1-(1-age)**3)*1.0+0)[:,None]*np.ones((1,3))); bake(b,"color",np.stack([F*0+1,F*0+1,F*0+1,(1-age)**1.1],1))
    q = cyl(1,.02,SHOCK,caps=False,seg=64,rot=(math.pi/2+R.uniform(-.5,.5),R.uniform(-.4,.4),0)); q.scale = (1,1,1); q.visible_shadow = False; bake(q,"location",np.stack([np.full(len(F),x),yy,np.full(len(F),z)],1)); sc_ = on_*rad*(.3+2.4*(1-(1-age)**2)); bake(q,"scale",np.stack([sc_,sc_,on_*rad*4.0],1)); bake(q,"color",np.stack([F*0+1,F*0+1,F*0+1,.5*(1-age)**2],1))
    l = link(bpy.data.objects.new("fl", bpy.data.lights.new("fl","POINT"))); l.location = (x,y-1,z); l.data.color = lin("#FFB060")[:3]; l.data.use_shadow = False; bake(l.data,"energy",on_*(1-age)**2*900*rad**2)
    for i in range(chunks):
        d = Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized()*R.uniform(.12,.4)*rad**.6; k = R.uniform(.08,.24)*rad**.7; c = link(bpy.data.objects.new("ch", R.choice(ROCKS))); t = np.maximum(F-at, 0); life = (F >= at) & (F < at+45); bake(c,"location",np.stack([x+d.x*t, yy+d.y*t, z+d.z*t],1)); bake(c,"scale",(life*k*np.clip(1-t/45,0,1)**.4)[:,None]*np.ones((1,3))); bake(c,"rotation_euler",t[:,None]*np.array([[R.uniform(-.3,.3) for _ in range(3)]]))
def shoot(m_, a, b, p0, p1, size=(.09,3.2,.09)):
    o = box(size, m_); u = (F-a)/max(b-a,1); ok = (F >= a) & (F < b); p0, p1 = np.array(p0,float), np.array(p1,float); bake(o,"location",p0+(p1-p0)*np.clip(u,-.2,1.2)[:,None]); bake(o,"scale",ok[:,None]*np.ones((1,3))); q = Vector(p1-p0).to_track_quat("Y","Z").to_euler(); o.rotation_euler = q; o.visible_shadow = False
def fighter():
    e = null("fighter"); loft([(-1.6,.12,.1,0),(-.8,.5,.36,0),(.6,.62,.42,0),(1.5,.3,.2,0)], EN, parent=e, pw=2); ball((.3,.3,.24), EY, loc=(0,-1.25,.02), parent=e)
    for q in (-1,1): slab([(q*.4,.7),(q*2.3,-1.5),(q*2.6,-1.4),(q*2.0,1.1),(q*.4,1.2)], .12, EN2, parent=e, rot=(0,-q*.45,0), bevel=.02); box((.1,.7,.1), EY, loc=(q*2.1,-.6,q*0+.98), parent=e)
    return e
for i, (h, x, z, kind) in enumerate(TARGETS):
    if kind == "boss": flash(h, x, BY-7, z, 3.4, 16, 8); 
    else:
        v = VEL[kind]; o = link(bpy.data.objects.new("t", R.choice(ROCKS))) if kind == "rock" else fighter(); ok = (F < h) & (F > h-90); y = HIT+v*(h-F); w_ = np.sin((F-h)*.09)*3*(h-F)/60 if kind == "fighter" else F*0; bake(o,"location",np.stack([x+w_,y,np.full(len(F),z)],1)); bake(o,"scale",ok[:,None]*np.ones((1,3))*(R.uniform(2.3,3.3) if kind == "rock" else 1.35)); bake(o,"rotation_euler",np.stack([F*.03,F*.02+i,F*.01],1) if kind == "rock" else np.stack([F*0,np.cos((F-h)*.09)*.7,F*0],1)); flash(h, x, HIT, z, 4.2 if kind == "rock" else 4.6, 22, 12, v*.6)
        if kind == "fighter":
            for k in (h-44, h-30): sx, sz = ship(k+16); ex = x+math.sin((k-h)*.09)*3*(h-k)/60; shoot(EB, k, k+17, (ex,HIT+v*(h-k)-2,z), (sx+R.choice([-4,4.5]),-14,sz+R.uniform(-2,3)), (.12,3,.12))
    for k in (h-13, h-10, h-7): sx, _, sz = pos[max(k,0)]; [shoot(BOLT, k, k+7, (sx+q*3.1,.6,sz), (x+q*.8,(BY-8 if kind == "boss" else HIT),z)) for q in (-1,1)] if k >= -4 else None
# ---- boss ----
BO = null("boss"); BH = flat("bhull","#4A3A56",.45,.6); BT = flat("btrim","#B79BD6",.3,.8); CORE = flat("core","#FF2A4A",.3,0,0,20)
loft([(-9,1.6,1.4,0),(-6,5,3.6,0),(2,8.5,5.2,0),(12,7,4.5,0),(18,4,3,0)], BH, parent=BO, pw=3.2, seg=36); cyl(2.6,1.6,BT,loc=(0,-8.4,0),rot=(math.pi/2,0,0),parent=BO,bevel=.2); ball((1.9,1.2,1.9), CORE, loc=(0,-9.3,0), parent=BO)
for q in (-1,1):
    slab([(q*6,-3),(q*19,-8),(q*22,-6),(q*20,7),(q*6,9)], 1.5, BH, parent=BO, rot=(0,q*.22,0), bevel=.3); slab([(q*9,-5.2),(q*19,-9),(q*19.6,-7.6),(q*9,-3)], 1.9, BT, parent=BO, rot=(0,q*.22,0), bevel=.2)
    for a, b in ((11,-3.4),(16,-4.8)): cyl(1.1,2.4,BT,loc=(q*a,b,-q*0-a*.2+1.4),parent=BO,bevel=.15); cyl(.34,5,BH,loc=(q*a,b-3,-a*.2+2.1),rot=(math.pi/2,0,0),parent=BO,smooth=True); ball((.45,.45,.45), CORE, loc=(q*a,b-5.4,-a*.2+2.1), parent=BO)
    for k in range(4): box((.5,.3,.5), CORE, loc=(q*(3+k*1.1),-5.4+k*.9,2.3+k*.4), parent=BO)
bp_ = np.array([bossp(f) for f in F]); bake(BO,"location",bp_); bake(BO,"rotation_euler",np.stack([.06*np.sin(F*.05), .12*np.sin(F*.037)+np.where(F > DIE, (F-DIE)*.006, 0), .1*np.sin(F*.03)],1)); vis = (F >= 440) & (F < DIE+26); bake(BO,"scale",vis[:,None]*np.ones((1,3)))
for k in range(486, DIE-6, 13): sx, sz = ship(k+18); q = R.choice((-1,1)); a = R.choice((11,16)); shoot(EB, k, k+19, (q*a,BY-9,-a*.2+2.1+4), (sx+R.choice([-4.4,4.8,-6]),-14,sz+R.uniform(-3,4)), (.2,4.5,.2))
for i in range(9): flash(DIE+i*3, R.uniform(-15,15), BY-8, 4+R.uniform(-4,5), R.uniform(4,8), 18, 6)
flash(DIE+24, 0, BY-6, 4, 23, 36, 46); flash(DIE+31, 7, BY-10, 1, 13, 34, 10)
# ---- cameras ----
def sh(f): e = max([(1-(f-h)/12) for h, *_ in TARGETS if 0 <= f-h < 12]+[2.2*(1-(f-DIE-24)/40) if 0 <= f-DIE-24 < 40 else 0]+[0]); return .16*e*math.sin(f*2.7), .13*e*math.sin(f*3.9+1)
def chase(d, h, lens, k=.62):
    def fn(u, f): (x, z), (a, b) = ship(f), sh(f); return (x*k+a,-d,z*k+h+b),(x*.8+a,24,z*.8+.6+b),-vel[min(f,END),0]*9,lens
    return fn
shot("hook",0,75,chase(8.2,2.1,25,.7)); shot("w1",75,270,chase(10.5,3.0,27)); shot("w2",270,450,chase(9,2.4,25,.7))
def reveal(u, f): x, z = ship(f); return (x+2.6-1.2*u,-9.5+1.2*u,z+1.3),(0,60,7),-4,26
shot("reveal",450,486,reveal); shot("boss",486,DIE,chase(11.5,3.2,27)); 
def boom(u, f): x, z = ship(f); a, b = sh(f); return (x*.6+a*3,-12-3*u,z*.6+3+b*3),(0+a,40,4+b),2*u,26
shot("boom",DIE,712,boom)
def out(u, f): x, z = ship(f); return (x+5.2-1.6*u,7.4+1.5*u,z+1.0+.8*u),(x-.6,-1.2,z+.5),0,26
shot("out",712,END,lambda u,f:(lambda x,z:((x-4.6+1.3*u,-7.6-2.4*u,z+1.1+.9*u),(x+2.4,4,z+1.3),0,27))(*ship(f)))
if JOBS == "hud":
    tg = {str(i): (lambda f, h=h, x=x, z=z, k=k: ((x+math.sin((f-h)*.09)*3*(h-f)/60 if k == "fighter" else x), HIT+VEL[k]*(h-f), z) if h-46 < f < h else None) for i, (h,x,z,k) in enumerate(TARGETS) if k != "boss"}; json.dump(project(tg, 0, END), open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"hud.json"),"w"))
else: render(OUT, JOBS)
