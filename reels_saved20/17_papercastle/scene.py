"""Reel 17: a book opens on a dark desk and a paper castle unfolds out of it, layer by layer."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../kit"))
import bl; from extra import *
END = 750; OUT, JOBS = start(END, exposure=.15); sc = bl.sc; world("#0B1026", .5); R = random.Random(5); F = np.arange(END+1); Q90 = (math.pi/2,0,0)
def paper(name, col, col2=None, tr=.12, dk=.16):
    m, N, p, o = material(name); P = N.n("ShaderNodeTexCoord").outputs["Object"]; n = N.noise(P, 9, 6, .7); fib = N.noise(P, 60, 4, .8); c = N.mix(N.rng(n, .3, .7), lin(col), lin(col2 or col)); N.put(p.inputs["Base Color"], N.mix(N.m("MULTIPLY", fib, dk), c, lin("#FFFFFF"))); p.inputs["Roughness"].default_value = .92; N.put(p.inputs["Normal"], N.bump(N.m("ADD", N.m("MULTIPLY", n, .6), N.m("MULTIPLY", fib, .4)), .3, .02)); p.inputs["Subsurface Weight"].default_value = tr; p.inputs["Subsurface Radius"].default_value = (.06,.05,.04); return m
CREAM, NAVY, RED, GOLD, INK, WHITE, MOSS = paper("cream","#F1E2C3","#E6D2AC"), paper("navy","#0E2A86","#16379E",.0,.03), paper("red","#C5272D","#B01F28"), paper("gold","#E7AE3F","#D99A2C"), paper("ink","#0A1A5C","#0F2370",.0,.03), paper("white","#F8F1E2","#EFE5D0"), paper("moss","#2559A8","#1C4A94",.0,.04)
LIT = flat("lit","#FFC765",.6,0,0,5.5)
def out(f, a, d=26, s=1.7):   # springy 0..1
    u = np.clip((np.asarray(f, float)-a)/d, 0, 1); return 1+(s+1)*(u-1)**3+s*(u-1)**2
def soft(f, a, d): u = np.clip((np.asarray(f, float)-a)/d, 0, 1); return u*u*(3-2*u)
CLOSE = 742; cl = 1-soft(F, CLOSE, 34)*.0
# ---- desk and book ----
WOOD = planks("wood","#24130C","#4A2A19",1.5,1,.62,(.5,5,5),1.3); box((40,40,.4),WOOD,loc=(0,0,-.55))
hg = [null("hg", None, (0,0,.0)) for _ in (0,1)]; cover = [null("cv", hg[i], (0,0,-.26)) for i in (0,1)]; pages = [null("pg", hg[i], (0,0,-.22)) for i in (0,1)]; op = math.pi*(1-soft(F, 16, 44))
W_, H_ = 3.5, 4.9
for i, q in enumerate((-1,1)):
    box((W_+.18,H_+.3,.09), RED, loc=(q*(W_/2+.05),0,-.02), parent=cover[i], bevel=.03); [box((W_-.04*k,H_-.02*k,.035), CREAM, loc=(q*(W_/2-.02*k),0,.05+.036*k), parent=pages[i]) for k in range(5)]
    if q == -1: bake(hg[0], "rotation_euler", np.stack([F*0, op, F*0],1))
    a, b, c = W_*.5, H_*.5, .235; [box((w,h,.004), GOLD, loc=(q*a+x,y,c), parent=pages[i]) for x, y, w, h in ((0,b-.22,W_-.4,.025),(0,-b+.22,W_-.4,.025),(-W_/2+.2,0,.025,H_-.44),(W_/2-.2,0,.025,H_-.44))]
box((.3,H_+.3,.1), RED, loc=(0,0,-.29), bevel=.03)
# title on the closed cover (cover 0 lies face-down on top while shut)
ct = null("ct", cover[0], (-W_/2-.05,0,-.07)); ct.rotation_euler = (0,math.pi,0); [text(s, z, GOLD, extrude=.012, loc=(0,y,0), parent=ct) for s, z, y in (("THE PAPER",.42,1.2),("CASTLE",.58,.62))]; [box((w,h,.02), GOLD, loc=(x,y,0), parent=ct) for x, y, w, h in ((0,2.15,2.9,.05),(0,-2.15,2.9,.05),(-1.45,0,.05,4.35),(1.45,0,.05,4.35))]; st_ = [(math.cos(math.pi/2+i*math.pi/5)*(.5 if i % 2 == 0 else .2), math.sin(math.pi/2+i*math.pi/5)*(.5 if i % 2 == 0 else .2)-.75) for i in range(10)]; slab(st_, .02, GOLD, parent=ct)
# ---- helpers: every sheet folds up from a crease on the page ----
SH = []
def sheet(pts, mat, x, y, a, z=0, th=.022, side=1, d=26, holes=(), glowing=True, yaw=0):
    """a flat cut-out standing at depth y; lies flat until frame a, then springs up"""
    p = null("yaw", None, (x,y,.02+z)); p.rotation_euler = (0,0,yaw); e = null("fold", p); o = slab(pts, th, mat, parent=e, rot=Q90)
    if holes: cut(o, [slab(h, .3, mat, parent=e, rot=Q90) for h in holes])
    ang = (1-out(F, a, d))*math.pi/2*side; bake(e, "rotation_euler", np.stack([-ang, F*0, F*0],1)); vis = (F >= a-14).astype(float)*np.maximum(.02, soft(F, a-14, 12)); bake(p, "scale", np.repeat(vis[:,None],3,1))
    if holes and glowing: g = slab([(min(q[0] for h in holes for q in h)-.02,min(q[1] for h in holes for q in h)-.02),(max(q[0] for h in holes for q in h)+.02,min(q[1] for h in holes for q in h)-.02),(max(q[0] for h in holes for q in h)+.02,max(q[1] for h in holes for q in h)+.02),(min(q[0] for h in holes for q in h)-.02,max(q[1] for h in holes for q in h)+.02)], .004, LIT, parent=e, rot=Q90, loc=(0,.03,0)); bake(g, "scale", np.repeat((.001+(F >= LIGHT+R.randint(0,18)).astype(float))[:,None],3,1))
    SH.append(e); return e
def cren(w, h, n, t=.16): # wall with battlements
    p = [(-w/2,0),(w/2,0),(w/2,h)]; s = w/(2*n-1)
    for i in range(2*n-1): x = w/2-s*i; zz = h+t if i % 2 == 0 else h; p += [(x,zz),(x-s,zz)]
    return p+[(-w/2,h)]
arch = lambda x, z, w, h, n=8: [(x-w/2,z),(x+w/2,z)]+[(x+w/2*math.cos(t),z+h-w/2+w/2*math.sin(t)) for t in np.linspace(0,math.pi,n)]
def scal(w, h, n, sd, amp=.35): # hills
    q = random.Random(sd); a = [q.uniform(0,6) for _ in range(3)]; xs = np.linspace(-w/2,w/2,n); return [(-w/2,0),(w/2,0)]+[(x, h*(1-(abs(x)/(w/2))**2.4*.8)*(1+amp*.4*math.sin(x*2.1+a[0])+amp*.3*math.sin(x*4.7+a[1]))) for x in xs[::-1]]
SKY, HILL, WALL, TOWR, LIGHT, DRAG, RIB = 88, 124, 166, 204, 390, 480, 300
# ---- back to front ----
sheet([(-3.3,0),(3.3,0)]+[(3.3*math.cos(t),2.2+3.5*math.sin(t)) for t in np.linspace(0,math.pi,40)], NAVY, 0, 2.15, SKY, d=34)
moon = null("mn", None, (1.55,2.02,0)); mz = 1.0+3.45*out(F, SKY+26, 40, 1.2); bake(moon, "location", np.stack([F*0+1.55,F*0+2.02,mz],1)); bake(moon, "scale", np.repeat(np.maximum(.001,out(F, SKY+24, 30))[:,None],3,1)); MO = [(.62*math.cos(t),.62*math.sin(t)) for t in np.linspace(math.pi/3,math.pi*5/3,40)]; MI = [(.33+.539*math.cos(t),.539*math.sin(t)) for t in np.linspace(math.radians(92.2),math.radians(267.8),40)]
def moonf(bm): V = [(bm.verts.new((a[0],0,a[1])), bm.verts.new((b[0],0,b[1]))) for a, b in zip(MO,MI)]; [bm.faces.new((V[i][0],V[i+1][0],V[i+1][1],V[i][1])) for i in range(39)]
mesh("moon", moonf, GOLD, parent=moon).modifiers.new("s","SOLIDIFY").thickness = .03
for i in range(15):
    a = R.uniform(.12,math.pi-.12); r = R.uniform(1.4,3.1); x, z = r*math.cos(a), 2.3+r*math.sin(a)*1.02
    if (x-1.55)**2+(z-4.45)**2 < .7: continue
    s_ = R.uniform(.09,.17); e = null("st", None, (x,1.95,z)); slab([(math.cos(math.pi/2+k*math.pi/5)*s_*(1 if k % 2 == 0 else .42), math.sin(math.pi/2+k*math.pi/5)*s_*(1 if k % 2 == 0 else .42)) for k in range(10)], .02, GOLD if i % 3 else WHITE, parent=e, rot=Q90); a0 = SKY+44+i*3; bake(e, "scale", np.repeat(np.maximum(.001,out(F, a0, 18, 2.4))[:,None],3,1)); bake(e, "rotation_euler", np.stack([F*0,.25*np.sin(F*.05+i),F*0],1)); tube([(0,0,.02),(0,0,5.9-z)], .004, WHITE, parent=e) if i % 2 else None
sheet(scal(6.6,1.55,40,3), MOSS, 0, 1.75, HILL); sheet(scal(6.4,1.05,40,8), INK, .2, 1.42, HILL+10); 
def tower(x, y, w, h, a, body, roof, flag=True, win=1):
    hs = [arch(0, h*(.32+.3*k), w*.24, w*.5) for k in range(win)]; e = sheet(cren(w,h,3,.12), body, x, y, a, holes=hs); r = null("rf", e, (0,-.004,h+.10)); slab([(-w*.62,0),(w*.62,0),(w*.10,w*1.25),(0,w*1.5),(-w*.10,w*1.25)], .022, roof, parent=r, rot=Q90, loc=(0,-.03,0)); bake(r, "scale", np.stack([np.maximum(.001,out(F,a+16,18)),F*0+1,np.maximum(.001,out(F,a+16,18))],1))
    if flag: cyl(.008,.34,GOLD,loc=(0,-.03,w*1.5+.15),parent=r); k = null("fl", r, (0,-.03,w*1.5+.24)); slab([(0,-.08),(.3,-.03),(.2,.02),(.3,.07),(0,.09)], .012, RED, parent=k, rot=Q90); bake(k, "rotation_euler", np.stack([F*0,F*0,.45*np.sin(F*.17+x*3)],1))
    [slab([(-w*.5+w*.22*j,h*zz),(-w*.5+w*.22*j+w*.15,h*zz),(-w*.5+w*.22*j+w*.15,h*zz+.045),(-w*.5+w*.22*j,h*zz+.045)], .006, GOLD if body is not CREAM else WHITE, parent=e, rot=Q90, loc=(0,-.016,0)) for j, zz in ((0,.12),(3,.2),(1,.86),(3,.8))]
    return e
tower(0,1.05,.95,3.15,TOWR+18,CREAM,RED,win=2); tower(-.98,.92,.62,2.35,TOWR+8,WHITE,NAVY,win=2); tower(.98,.92,.62,2.35,TOWR+12,WHITE,NAVY,win=2); tower(-1.75,.62,.74,1.75,TOWR,CREAM,RED); tower(1.75,.62,.74,1.75,TOWR+4,CREAM,RED)
sheet(cren(3.0,1.25,8), CREAM, 0, .55, WALL, holes=[arch(x,.55,.16,.36) for x in (-1.15,-.72,.72,1.15)]); 
gt = sheet(cren(1.15,1.5,4), WHITE, 0, .30, WALL+14, holes=[arch(0,0.06,.52,.92)]); br = null("br", None, (0,.27,.05)); slab([(-.24,0),(.24,0),(.24,.95),(-.24,.95)], .025, GOLD, parent=br, bevel=.004); [box((.46,.012,.03),RED,loc=(0,.12+.17*i,.018),parent=br) for i in range(5)]; bake(br, "rotation_euler", np.stack([math.pi/2-math.pi*soft(F, RIB-34, 26),F*0,F*0],1)); bake(br, "scale", np.repeat((.001+(F >= WALL+30).astype(float))[:,None],3,1))
def pine(x, y, s, a, m): sheet([(-.05*s,0),(.05*s,0),(.05*s,.18*s),(.36*s,.18*s),(.17*s,.5*s),(.28*s,.5*s),(.12*s,.8*s),(.2*s,.8*s),(0,1.25*s),(-.2*s,.8*s),(-.12*s,.8*s),(-.28*s,.5*s),(-.17*s,.5*s),(-.36*s,.18*s),(-.05*s,.18*s)], m, x, y, a, d=20)
for i, (x, y, s) in enumerate(((-2.9,.9,1.15),(-2.45,.25,.9),(2.75,.75,1.1),(2.35,.1,.95),(-3.0,-.4,.75),(3.0,-.55,.8),(-1.35,-.05,.6),(1.4,-.1,.62))): pine(x, y, s, 256+i*5, (INK,MOSS,NAVY)[i % 3])
sheet(scal(2.5,.42,24,12), MOSS, -2.1, -1.0, 268); sheet(scal(2.4,.38,24,15), MOSS, 2.15, -1.15, 274)
# ---- red ribbon road: grows out of the gate and off the page ----
n = 150; pr = [(.95*math.sin(u*5.6)*u**.8, -.55-u*3.4, .16*math.sin(u*9)*u) for u in np.linspace(0,1,n)]; rb = []
def rf(bm):
    V = []
    for i, (x, y, z) in enumerate(pr): j = min(i, n-2); d = Vector(pr[j+1])-Vector(pr[j]); s = Vector((-d.y,d.x,0)).normalized()*.17; V.append((bm.verts.new((x-s.x,y-s.y,z+.05)), bm.verts.new((x+s.x,y+s.y,z+.05))))
    [bm.faces.new((V[i][0],V[i][1],V[i+1][1],V[i+1][0])) for i in range(n-1)]
rbn = mesh("rib", rf, RED, smooth=True); b_ = rbn.modifiers.new("b","BUILD"); b_.frame_start = RIB; b_.frame_duration = 58; rbn.modifiers.new("s","SOLIDIFY").thickness = .018
# paper knight rides the ribbon on a tiny horse
kn = null("kn", None); K = null("k2", kn); hs_ = [(-.30,.0),(-.24,0),(-.21,.20),(.12,.20),(.15,0),(.21,0),(.22,.24),(.27,.44),(.40,.40),(.42,.47),(.30,.58),(.22,.56),(.13,.38),(-.22,.38),(-.34,.24),(-.33,.10),(-.30,.26)]; slab(hs_, .02, WHITE, parent=K, rot=Q90); slab([(-.10,.34),(.08,.34),(.06,.62),(-.08,.62)], .024, NAVY, parent=K, rot=Q90, loc=(0,-.02,0)); slab([(.075*math.cos(t)-.01,.70+.085*math.sin(t)) for t in np.linspace(0,2*math.pi,14,endpoint=False)], .024, GOLD, parent=K, rot=Q90, loc=(0,-.02,0)); tube([(-.02,-.04,.4),(.42,-.04,.95)], .010, GOLD, parent=K); slab([(.40,.92),(.42,.97),(.20,1.06),(.24,.96),(.16,.90)], .012, RED, parent=K, rot=Q90, loc=(0,-.05,0))
kt = np.clip((F-374)/300, 0, 1); ki = .04+kt*.62; kp = np.stack([np.interp(ki, np.linspace(0,1,n), [q[a] for q in pr]) for a in range(3)],1); kp[:,2] += .06+.05*np.abs(np.sin(F*.24)); bake(kn, "location", kp); bake(kn, "scale", np.repeat((np.maximum(.001,out(F, 362, 18))*.95)[:,None],3,1)); bake(K, "rotation_euler", np.stack([F*0,.10*np.sin(F*.24*2),F*0-.35],1))
# ---- paper dragon: accordion body along a flight path ----
def dp(s): a = s; return np.stack([2.45*np.cos(a), .35-1.45*np.sin(a), 3.75+.45*np.sin(a*2+.6)+.25*np.sin(a*.7)], -1)
S0 = -2.6+(F-DRAG)*.0215; gone = np.where(F < DRAG, .001, np.maximum(.001,out(F, DRAG, 26))); NS = 26; loc = [dp(S0-.088*i) for i in range(NS)]
for i in range(NS):
    e = null("d", None); a, b = loc[i], dp(S0-.088*i+.03); d = b-a; yaw = np.unwrap(np.arctan2(d[:,1],d[:,0])); pit = np.arctan2(d[:,2],np.hypot(d[:,0],d[:,1])); bake(e,"location",a); bake(e,"rotation_euler",np.stack([F*0,-pit,yaw],1)); s = gone*(.62+1.0*math.sin(math.pi*min(1,(i+4)/(NS+3)))**.8 if i else 1.9); bake(e,"scale",np.repeat(s[:,None],3,1))
    if i == 0:
        slab([(-.16,-.05),(.10,-.11),(.36,-.05),(.40,.03),(.24,.10),(.14,.20),(-.02,.19),(-.16,.13)], .10, RED, parent=e, rot=Q90, bevel=.01); slab([(-.02,-.14),(.32,-.14),(.34,-.09),(.0,-.08)], .08, RED, parent=e, rot=Q90)
        [slab([(-.06,.15),(-.34,.40),(-.12,.33),(.04,.18)], .014, GOLD, parent=e, rot=Q90, loc=(0,q*.055,0)) for q in (-1,1)]; [slab([(.035*math.cos(t)+.13,.085+.035*math.sin(t)) for t in np.linspace(0,6.283,12,endpoint=False)], .012, WHITE, parent=e, rot=Q90, loc=(0,q*.056,0)) for q in (-1,1)]; [tube([(.32,q*.05,.03),(.46,q*.16,.12),(.38,q*.27,.02)], .008, GOLD, parent=e) for q in (-1,1)]
    else: slab([(.15*math.cos(t),.15*math.sin(t)) for t in np.linspace(0,6.283,10,endpoint=False)], .06, RED if i % 2 else GOLD, parent=e, rot=(math.pi/2,0,math.pi/2)); slab([(-.07,.13),(.05,.13),(-.03,.27)], .014, GOLD if i % 2 else RED, parent=e, rot=Q90)
    if i == 7:
        for q in (-1,1): w = null("w", e, (0,q*.1,.08)); slab([(-.12,0),(.18,0),(.42,.55),(.16,.42),(.10,.78),(-.10,.48),(-.32,.72),(-.30,.35)], .014, GOLD, parent=w, rot=(0,0,0 if q > 0 else 0)) if q > 0 else slab([(-.12,0),(.18,0),(.42,-.55),(.16,-.42),(.10,-.78),(-.10,-.48),(-.32,-.72),(-.30,-.35)], .014, GOLD, parent=w); bake(w,"rotation_euler",np.stack([q*(.35+.6*np.sin(F*.34)),F*0,F*0],1))
# clouds on threads
for i, (x, z, y, s) in enumerate(((-2.2,3.9,1.0,.8),(2.55,3.15,.7,.7),(-.6,5.1,1.6,.6))): e = null("cl", None); slab([(-.6,0),(.6,0)]+[(.6-.22+.22*math.cos(t),.2+.2*math.sin(t)) for t in np.linspace(-.6,1.7,7)]+[(.05+.33*math.cos(t),.3+.3*math.sin(t)) for t in np.linspace(.3,2.6,9)]+[(-.4+.22*math.cos(t),.2+.2*math.sin(t)) for t in np.linspace(1.3,3.8,7)], .02, WHITE, parent=e, rot=Q90); bake(e,"location",np.stack([x+.12*np.sin(F*.021+i*2),F*0+y,z+.05*np.sin(F*.04+i)],1)); bake(e,"scale",np.repeat((s*np.maximum(.001,out(F, 274+i*9, 22)))[:,None],3,1))
# paper confetti when it opens
for i in range(110):
    x0, y0 = R.gauss(0,.5), R.gauss(0,1.0); vx, vy, vz = R.gauss(0,.030), R.gauss(0,.018)-.004, R.uniform(.05,.15); t = np.maximum(F-R.randint(36,54),0).astype(float); dr = 1-np.exp(-t/26); z = .2+vz*26*dr*1.6-.011*t; o = box((R.uniform(.05,.12),R.uniform(.03,.08),.004),(RED,GOLD,CREAM,NAVY)[i % 4]); bake(o,"location",np.stack([x0+vx*30*dr+.1*np.sin(t*.07+i),y0+vy*30*dr,np.maximum(z,-.32)],1)); bake(o,"rotation_euler",np.stack([t*R.uniform(-.2,.2),t*R.uniform(-.2,.2),t*.05],1)*(z > -.32)[:,None]); bake(o,"scale",np.repeat(((t > 0)*np.clip((210-t)/30,.0,1)+.0001)[:,None],3,1))
# ---- light: soft lamp, cool rim, warm glow from inside ----
key = area((-4.5,-4.2,6.6),(0,.3,1.2),1.6,560,"#FFD6A0"); rim = area((5.4,3.6,5.2),(0,.6,1.8),2.2,430,"#7F9CFF"); area((0,-7,3.2),(0,0,1.6),4,150,"#FFE8CC"); rim.visible_glossy = False
for i in range(34): c = ("#FFB45E","#FF8E4A","#7FA2FF","#FFD9A0")[i % 4]; k = ball((.13,.13,.13), flat("bk"+str(i % 4),c,.5,0,0,(1.7,1.5,1.2,1.5)[i % 4]), loc=(R.uniform(-9,9),R.uniform(12,20),R.uniform(-.2,9.5))); k.visible_shadow = False; k.visible_diffuse = False
nt = 1-.62*soft(F, LIGHT-24, 34); bake(key.data,"energy",560*nt); gl = 0*F+soft(F, LIGHT, 26)
for x, y, z, e in ((0,.75,1.1,42),(-1.3,.78,.8,18),(1.3,.78,.8,18),(0,1.4,2.6,24),(0,.0,.5,14)): l = link(bpy.data.objects.new("g", bpy.data.lights.new("g","POINT"))); l.location = (x,y,z); l.data.color = lin("#FFB04E")[:3]; l.data.shadow_soft_size = .12; bake(l.data,"energy",e*gl*(1+.06*np.sin(F*.6+x)))
opn = link(bpy.data.objects.new("o", bpy.data.lights.new("o","POINT"))); opn.location = (0,0,.5); opn.data.color = lin("#FFC46A")[:3]; bake(opn.data,"energy",130*np.exp(-((F-54)/20.)**2))
# ---- cameras ----
def orbit(a, r, z): a = math.radians(a); return (r*math.sin(a), -r*math.cos(a), z)
shot("open",0,SKY,lambda u,f:(orbit(-14+20*ease(u),11.2-1.2*ease(u),7.6-2.0*ease(u)),(lerp(1.55,0,ease((f-14)/44)),.0,.2+.8*ease(u)),0,34),.35)
shot("rise",SKY,RIB-12,lambda u,f:(orbit(-22+34*u,11.7,3.6+.5*u),(0,.6,2.45),0,34),.35)
shot("road",RIB-12,LIGHT-26,lambda u,f:((1.9-1.6*u,-8.0+.5*u,1.7+.5*u),(0,-.6,1.55),0,33),.35)
shot("glow",LIGHT-26,DRAG,lambda u,f:(orbit(20-26*u,10.8-1.2*u,2.6+.4*u),(0,.6,2.25),0,34),.35)
shot("dragon",DRAG,620,lambda u,f:(orbit(-22+38*u,11.6,3.7-.6*u),(0,.6,2.75),0,34),.35)
shot("wide",620,END,lambda u,f:(orbit(16-20*u,11.8+.8*u,4.3+.5*u),(0,.3,2.5),0,34),.35)
CUTS = {0,SKY,RIB-12,LIGHT-26,DRAG,620}
def pre(f): sc.render.use_motion_blur = f not in CUTS and f+1 not in CUTS
sc.eevee.shadow_pool_size = "1024"; render(OUT, JOBS, pre)
