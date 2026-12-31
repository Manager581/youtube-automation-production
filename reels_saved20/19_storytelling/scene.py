"""Reel 19: a story in four steps, told by a small round hero on a glowing road."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../kit"))
import bl; from extra import *
END = 750; OUT, JOBS = start(END, exposure=.1); sc = bl.sc; world("#05060A", .6); R = random.Random(9); F = np.arange(END+1); Q90 = (math.pi/2,0,0); G = np.array(lin("#FFB300")[:3]); Wc = np.array([.86,.9,1.0])
WANT, PROB, CHOI, LEAP, LAND, OUTR = 78, 210, 340, 480, 540, 620
def K(*k): return np.interp(F, [a for a, b in k], [b for a, b in k])
def smooth(a, n=5): k = np.ones(n)/n; return np.convolve(np.pad(a,(n//2,n//2),"edge"), k, "valid")
def soft(a, d): u = np.clip((F-a)/d, 0, 1); return u*u*(3-2*u)
def spring(a, d=20, s=1.8): u = np.clip((F-a)/d, 0, 1); return np.where(F < a, .001, np.maximum(.001, 1+(s+1)*(u-1)**3+s*(u-1)**2))
xr = lambda y: 1.7*np.sin(np.asarray(y)*.42)
# one glowing material whose colour and strength live on each object
def ecm(name, k): m, N, p, o = material(name); oi = N.n("ShaderNodeObjectInfo"); e = N.n("ShaderNodeEmission"); N.put(e.inputs[0], oi.outputs["Color"]); N.put(e.inputs[1], N.m("MULTIPLY", oi.outputs["Alpha"], k)); N.t.links.new(e.outputs[0], o.inputs[0]); return m
EC = ecm("ec", 4.0); CLAY = flat("clay","#E9EBF0",.6); DARK = flat("dark","#14161D",.35,.2); BLK = flat("blk","#050507",.25)
m, N, p, o = material("skin"); oi = N.n("ShaderNodeObjectInfo"); N.put(p.inputs["Base Color"], oi.outputs["Color"]); p.inputs["Roughness"].default_value = .45; p.inputs["Subsurface Weight"].default_value = .2; N.put(p.inputs["Emission Color"], oi.outputs["Color"]); N.put(p.inputs["Emission Strength"], N.m("MULTIPLY", oi.outputs["Alpha"], 1.0)); SKIN = m
def col(o, w, a): bake(o, "color", np.concatenate([Wc[None]*(1-w[:,None])+G[None]*w[:,None], a[:,None]],1))
# ---- hero path ----
Y = smooth(K((0,1),(80,1),(118,3.6),(176,3.6),(210,4.8),(250,10.3),(262,11.05),(272,10.9),(422,10.9),(452,8.3),(461,8.1),(480,11.1),(LAND,16.9),(556,17.5),(619,17.5)), 5); Y[OUTR:] = 2+(F[OUTR:]-OUTR)*.155
spd = np.abs(np.gradient(Y)); mov = np.clip(spd/.05, 0, 1); mov[(F >= LEAP-1) & (F <= LAND)] = 0; X = xr(Y)
para = lambda a, b, h: np.where((F >= a) & (F <= b), 4*h*((F-a)/(b-a))*(1-(F-a)/(b-a)), 0)
Z = mov*.26*np.abs(np.sin(F*math.pi/9))+para(128,146,.95)+para(150,168,1.1)+para(LEAP,LAND,2.5)+sum(para(a,a+15,.5) for a in (566,584,602))+para(12,26,.35)+para(30,44,.35)
hit = lambda a, g=1: g*np.where(F >= a, np.exp(-(F-a)/4.)*np.cos((F-a)*.75), 0); sq = 1+np.clip(np.abs(np.gradient(Z))*.9,0,.22)-.20*sum(hit(a) for a in (146,168,264,26,44))-.34*hit(LAND)-.15*sum(hit(a) for a in (581,599,617))-.22*(soft(452,9)-soft(462,6))
yaw = np.arctan2(-np.gradient(xr(Y)+Y*0, np.maximum(1e-6,np.arange(END+1)))*0-1.7*.42*np.cos(Y*.42), 1)*.9; EY = np.radians(smooth(K((0,180),(56,180),(68,0),(346,0),(358,145),(386,145),(398,0),(544,0),(560,-70),(619,-70),(620,0),(750,0)),7)); wd = soft(LAND-3, 8)
D = null("dot"); bake(D,"location",np.stack([X,Y,Z+.13],1)); bake(D,"rotation_euler",np.stack([F*0-.16*mov,F*0,yaw+EY],1)); BD = null("bd", D); big = 1+.22*soft(LAND,14); bake(BD,"scale",np.stack([big/np.sqrt(sq),big/np.sqrt(sq),big*sq],1))
body = ball((.46,.44,.47),SKIN,loc=(0,0,.56),parent=BD); col(body, wd, .16+.22*wd); 
lx, lz = smooth(K((0,0),(100,0),(108,.05),(346,0),(750,0))), smooth(K((0,0),(104,0),(112,.07),(172,.07),(180,.02),(262,-.05),(300,.05),(346,.05),(356,0),(396,.07),(LEAP,.07),(LAND,0),(750,.02)))
bl_ = np.ones(END+1); [bl_.__setitem__(slice(a,a+4), [.55,.08,.08,.55]) for a in (22,70,140,205,290,330,352,376,410,440,556,590,640,700)]; wide = 1+.35*(soft(246,6)-soft(300,12))+.2*(soft(392,8)-soft(470,8))
for q in (-1,1):
    e = null("eye", BD); bake(e,"location",np.stack([q*.155+lx,F*0+.385,.62+lz],1)); bake(e,"scale",np.stack([wide,F*0+1,bl_*wide],1)); ball((.062,.05,.095),BLK,parent=e); g = ball((.02,.02,.026),EC,loc=(.02,.045,.035),parent=e); g.color = (1,1,1,.6)
    f_ = null("ft", D); ph = F*math.pi/9+(0 if q < 0 else math.pi/2); bake(f_,"location",np.stack([F*0+q*.17,mov*.17*np.sin(ph*2),.06+mov*.09*np.maximum(0,np.cos(ph*2))-0*F],1)); ball((.12,.17,.085),CLAY if q else CLAY,loc=(0,.04,0),parent=f_)
# ---- star ----
sp = [(math.cos(math.pi/2+i*math.pi/5)*(.46 if i % 2 == 0 else .21), math.sin(math.pi/2+i*math.pi/5)*(.46 if i % 2 == 0 else .21)) for i in range(10)]; ST = null("star"); so = slab(sp, .14, EC, parent=ST, rot=Q90, bevel=.03); so.color = (*G,.42); so.visible_shadow = False
sy = K((0,23),(77,23),(78,6.1),(172,6.1),(200,13),(209,14),(210,11),(250,18.4),(500,18.4),(536,16.2),(750,16.2)); sz = K((0,3.2),(77,3.2),(78,2.15),(172,2.15),(200,3.6),(210,2.3),(250,2.3),(500,2.3),(536,1.2)); sx = xr(sy); fly = soft(500,36); fly = fly*fly; sx = sx*(1-fly)+X*fly; sy = sy*(1-fly)+Y*fly; sz = sz*(1-fly)+(Z+.7)*fly; ss = np.where(F < WANT, 1.5, spring(108))*(1-soft(530,9))+.0005
P_ = np.stack([sx,sy,sz+.12*np.sin(F*.13)],1); bake(ST,"location",P_); bake(ST,"rotation_euler",np.stack([F*0,.12*np.sin(F*.1),np.radians(np.where(F < WANT, 0, np.where(F < PROB, -50, np.where(F < CHOI, 0, 90))))+.42*np.sin(F*.09)],1)); bake(ST,"scale",np.repeat(ss[:,None],3,1)); L = link(bpy.data.objects.new("sl", bpy.data.lights.new("sl","POINT"))); L.data.color = tuple(G); L.data.shadow_soft_size = .3; bake(L,"location",np.where((F >= LAND-4)[:,None], np.stack([X,Y,Z+1.7],1), P_)); bake(L.data,"energy",np.where(F >= LAND-4, 60+300*np.exp(-np.maximum(F-LAND,0)/9.), 95*np.minimum(ss,1)))
# ---- road of tiles; the middle collapses and comes back as light ----
for i in range(62):
    y = .0+i*.5; a = math.atan2(-1.7*.42*math.cos(y*.42), 1); e = null("t", None, (float(xr(y)),y,0)); gap = 11.7 < y < 16.2; gw = np.clip((F-LAND-abs(y-17)*3.2)/10, 0, 1); pul = .55*np.exp(-((F-6-y*1.9)/7.)**2)+.8*np.exp(-((F-OUTR-8-y*3.2)/9.)**2)
    parts = [box((1.7,.47,.12),DARK,parent=e,bevel=.02), box((.07,.47,.135),EC,loc=(-.82,0,0),parent=e), box((.07,.47,.135),EC,loc=(.82,0,0),parent=e)]+([box((.07,.30,.128),EC,parent=e)] if i % 2 == 0 else []); [col(o, gw, (.34+pul)*(1-gw)+(.30+.30*pul)*gw) for o in parts[1:]]
    if gap:
        t0 = 246+(y-11.7)*4.5+R.uniform(0,5); t = np.maximum(F-t0,0); back = soft(LAND+4+(16.2-y)*4, 18); fall = np.minimum(.011*t*t, 14); z = -fall*(1-back); rx, ry = R.uniform(-.05,.05), R.uniform(-.04,.04); sh = np.where((F > t0-14) & (F < t0), .03*np.sin(F*3.1+i), 0); bake(e,"location",np.stack([float(xr(y))+0*F,y+0*F,z+sh],1)); bake(e,"rotation_euler",np.stack([rx*np.minimum(t,40)*(1-back),ry*np.minimum(t,40)*(1-back),a+0*F],1)); bake(e,"scale",np.repeat(np.where((t > 36) & (back <= 0), .001, 1.0)[:,None],3,1))
    else: e.rotation_euler = (0,0,a)
for i in range(46):   # crumbs from the collapse
    y = R.uniform(11.5,16.2); s = R.uniform(.05,.16); t = np.maximum(F-(248+(y-11.7)*4.5+R.uniform(0,14)),0); o = box((s,s*R.uniform(.6,1.4),s*.7),CLAY); bake(o,"location",np.stack([float(xr(y))+R.uniform(-.8,.8)+R.gauss(0,.02)*t,y+R.gauss(0,.012)*t,.1+R.uniform(.02,.07)*t-.006*t*t],1)); bake(o,"rotation_euler",t[:,None]*np.array([[R.uniform(-.2,.2) for _ in range(3)]])); bake(o,"scale",np.repeat(((t > 0) & (t < 60))[:,None]*1.0+.0001,3,1))
# ---- numbers beside the road, only in the wide shots ----
for i, (y, q) in enumerate(((3.6,-1),(8.8,1),(14.0,-1),(20.0,1))):
    e = null("n", None, (float(xr(y))+q*2.05,y,0)); o = text(str(i+1), 2.0, EC, extrude=.07, loc=(0,0,.75), rot=Q90, parent=e); w = np.where(F < OUTR, 0, soft(OUTR+14+i*12, 8)); on = np.where(F < WANT, spring(2+i*7,12), np.where(F >= OUTR, 1, .001)); bake(e,"scale",np.repeat(on[:,None],3,1)); col(o, w, .34-.04*w)
# ---- home ----
H = null("home", None, (float(xr(6.6))-1.75,6.7,.0)); bake(H,"scale",np.repeat((spring(342,18)*np.where(F < LEAP,1,.001))[:,None],3,1)); box((1.5,1.3,1.15),CLAY,loc=(0,0,.57),parent=H,bevel=.03); 
for q in (-1,1): box((1.12,1.55,.1),DARK,loc=(q*.42,0,1.47),rot=(0,q*.72,0),parent=H,bevel=.02)
slab([(-.75,1.14),(.75,1.14),(0,1.78)], 1.28, CLAY, parent=H, rot=Q90); box((.2,.2,.6),CLAY,loc=(.45,.1,1.75),parent=H)
for x, z, w, h in ((-.38,.68,.32,.34),(.38,.68,.32,.34),(0,.36,.30,.66)): o = box((w,.03,h),EC,loc=(x,.66,z),parent=H); o.color = (1,.86,.66,.55)
for i in range(3): t = ((F+i*22) % 66)/66; o = ball((.12,.12,.12),CLAY,parent=H); bake(o,"location",np.stack([.45+.15*np.sin(t*5+i),F*0+.1,2.1+t*1.1],1)); bake(o,"scale",np.repeat((np.sin(math.pi*t)*(.6+t))[:,None]+.001,3,1))
hl = link(bpy.data.objects.new("hl", bpy.data.lights.new("hl","POINT"))); hl.location = (float(xr(6.6))-1.6,8.1,.8); hl.data.color = (1,.75,.5); bake(hl.data,"energy",26*(soft(346,14)-soft(LEAP-4,4)))
# ---- landing burst ----
for k in range(3): r = ringmesh(1,.955-.012*k,.02,EC,seg=96,loc=(0,0,0)); t = np.clip((F-LAND-k*5)/34,0,1); bake(r,"location",np.stack([F*0+float(xr(16.9)),F*0+16.9,F*0+.12],1)); bake(r,"scale",np.stack([.001+t**.6*(7-k),.001+t**.6*(7-k),F*0+1],1)*np.where((t > 0)&(t < 1),1,.0001)[:,None]); col(r, F*0+1., .5*(1-t)**1.5)
for i in range(90):
    d = np.array([R.gauss(0,1),R.gauss(0,1),abs(R.gauss(0,1))]); d /= np.linalg.norm(d); t = np.where((F >= LAND-2)&(F < OUTR), F-LAND+2, 0); o = slab([(q[0]*.16,q[1]*.16) for q in sp], .02, EC); u = 1-np.exp(-t/16); s_ = R.uniform(.6,1.6); bake(o,"location",np.array([float(xr(16.9)),16.9,.7])+d*(R.uniform(1,4)*u)[:,None]+np.array([0,0,1])*(-.0016*t*t)[:,None]); bake(o,"rotation_euler",t[:,None]*np.array([[.1,.13,.07]])+i); bake(o,"scale",np.repeat((np.where(t > 0,1,0)*s_*np.clip(1-t/(40+i*.4),0,1)+.0001)[:,None],3,1)); col(o, F*0+(i % 3 > 0), F*0+(.36 if i % 3 else .6))
# ---- drifting dust so depth reads in the dark ----
def dustf(bm):
    for _ in range(900):
        c = Vector((R.uniform(-16,16),R.uniform(-8,42),R.uniform(-9,12))); s = R.uniform(.012,.035)
        if abs(c.x) < 3 and -.6 < c.z < 5 : continue
        v = [bm.verts.new(c+Vector(q)*s) for q in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))]; [bm.faces.new((v[a],v[b],v[c_])) for a in (0,1) for b in (2,3) for c_ in (4,5)]
ds = mesh("dust", dustf, EC); ds.color = (.7,.8,1,.35); bake(ds,"location",np.stack([.3*np.sin(F*.01),F*-.004,F*.0016],1)); GR = null("grid"); [setattr(box((.012,60,.012),EC,loc=(x,14,-3.2),parent=GR),"color",(.5,.6,1,.05)) for x in np.arange(-18,18.1,2)]; [setattr(box((36,.012,.012),EC,loc=(0,y,-3.2),parent=GR),"color",(.5,.6,1,.05)) for y in np.arange(-6,42,2)]
sun = link(bpy.data.objects.new("sun", bpy.data.lights.new("sun","SUN"))); sun.data.energy = 2.3; sun.data.angle = .3; sun.data.color = (.86,.92,1); sun.rotation_euler = (.75,.35,0); r2 = link(bpy.data.objects.new("s2", bpy.data.lights.new("s2","SUN"))); r2.data.energy = .9; r2.data.color = (.6,.75,1); r2.rotation_euler = (-1.0,-.6,0)
# ---- cameras ----
YS = smooth(Y, 21); a_ = lambda arr, f: float(arr[min(max(f,0),END)])
shot("hook",0,WANT,lambda u,f:((.2,-7.4+1.5*ease(u),5.9-.5*u),(.1,5.6,.35),0,28))
def want(u, f): return (3.9-.7*u,8.6-.5*u,1.75),(.80-.1*u,4.45,1.42),0,24.5
shot("want",WANT,PROB,want,2.0)
def prob(u, f): k = ease((f-244)/34); y = a_(YS,f); return (lerp(6.4,1.3,k),lerp(y-1.0,4.9-.3*u,k),lerp(1.9,3.5,k)),(lerp(.2,-.55,k),lerp(y+.9,14.2,k),lerp(1.0,.55,k)),0,lerp(29,27,k)
shot("prob",PROB,CHOI,prob)
shot("choice",CHOI,LEAP,lambda u,f:((-.15-.5*u,14.7,1.55),(-1.30+.1*u,9.6,1.28),0,33),1.6)
def leap(u, f): k = ease((f-LAND-2)/40); X1 = float(xr(17.5)); return (lerp(11.6-.5*u,X1+4.6,k),lerp(13.6,15.4,k),lerp(1.7,1.6,k)),(lerp(-.6,X1,k),lerp(14.2,17.5,k),lerp(1.75,1.5,k)),0,lerp(29,31,k)
shot("leap",LEAP,OUTR,leap)
shot("out",OUTR,END,lambda u,f:((.2,-6.2-2.2*ease(u),5.6+1.5*ease(u)),(.1,6.0+.8*u,.3),0,28))
CUTS = {0,WANT,PROB,CHOI,LEAP,OUTR}
def pre(f): sc.render.use_motion_blur = f not in CUTS and f+1 not in CUTS
sc.eevee.shadow_pool_size = "1024"; render(OUT, JOBS, pre)
