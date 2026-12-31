"""Reel 07: a mechanical watch lifts apart along its axis, one named layer at a time, then snaps back together and keeps ticking."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../kit"))
import bl; from bl import *
END = 780; OUT, JOBS = start(END, exposure=.25); sc = bl.sc; W = world("#241A14", .5)
STEEL, GOLD, BRASS, BLUED, RUBY = flat("steel","#CDD1D6",.18,1), flat("gold","#F0B65A",.2,1), flat("brass","#D8A24A",.3,1), flat("blued","#1F4FD8",.2,.9), flat("ruby","#D01848",.12,0,1,.25); LUME = flat("lume","#EAF7E4",.5,0,0,.25); PLATE = flat("plate","#8F959C",.34,1)
m, N, p, o = material("dial"); tc = N.n("ShaderNodeTexCoord").outputs["Object"]; gr = N.n("ShaderNodeTexGradient", gradient_type="RADIAL"); N.put(gr.inputs[0], tc); ray = N.noise(N.m("MULTIPLY", gr.outputs[0], 90), 3, 2); r = N.n("ShaderNodeVectorMath", operation="LENGTH"); N.put(r.inputs[0], tc); N.put(p.inputs["Base Color"], N.mix(N.rng(r.outputs["Value"], .3, 1.9), lin("#13795B"), lin("#052A22"))); N.put(p.inputs["Roughness"], N.rng(ray, .3, .7, .22, .42)); p.inputs["Metallic"].default_value = .75; DIAL = m
m, N, p, o = material("leather"); tc = N.n("ShaderNodeTexCoord").outputs["Object"]; v = N.n("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 9; N.put(v.inputs["Vector"], tc); p.inputs["Base Color"].default_value = lin("#7A3E1D"); p.inputs["Roughness"].default_value = .55; N.put(p.inputs["Normal"], N.bump(v.outputs["Distance"], .35, .05)); LEATHER = m
ROOT = link(bpy.data.objects.new("root", None)); parts = {}
def part(name, z, out): e = link(bpy.data.objects.new(name, None), ROOT); parts[name] = (e, z, out); return e
def ring(ro, ri, h, mat, seg=128, bev=.02, **k):
    def f(bm):
        a = [[bm.verts.new((r_*math.cos(t), r_*math.sin(t), z)) for t in np.linspace(0, 2*np.pi, seg, endpoint=False)] for r_, z in ((ro,-h/2),(ro,h/2),(ri,h/2),(ri,-h/2))]
        for i in range(4):
            for j in range(seg): bm.faces.new((a[i][j], a[i][(j+1)%seg], a[(i+1)%4][(j+1)%seg], a[(i+1)%4][j]))
    return mesh("ring", f, mat, smooth=True, bevel=bev, **k)
def gear(teeth, r, h, mat, spokes=5, hub=.12, **k):
    e = link(bpy.data.objects.new("gear", None), k["parent"]); e.location = k.get("loc", (0,0,0)); d = 2*r/teeth
    def f(bm):
        pr = []
        for i in range(teeth):
            for q, rr in ((0,r-d*.55),(.28,r-d*.5),(.4,r+d*.45),(.6,r+d*.45),(.72,r-d*.5)): t = 2*math.pi*(i+q)/teeth; pr.append((rr*math.cos(t), rr*math.sin(t)))
        n = len(pr); ri = r*.8; a = [[bm.verts.new((x,y,z)) for x, y in pr] for z in (-h/2,h/2)]; b = [[bm.verts.new((ri*math.cos(2*math.pi*i/n), ri*math.sin(2*math.pi*i/n), z)) for i in range(n)] for z in (-h/2,h/2)]
        for i in range(n): j = (i+1)%n; bm.faces.new((a[0][i],a[0][j],a[1][j],a[1][i])); bm.faces.new((a[1][i],a[1][j],b[1][j],b[1][i])); bm.faces.new((b[0][i],b[0][j],a[0][j],a[0][i])); bm.faces.new((b[1][i],b[1][j],b[0][j],b[0][i]))
    mesh("teeth", f, mat, parent=e)
    for i in range(spokes): t = 2*math.pi*i/spokes; box((r*.8,.07,h*.8), mat, loc=(r*.42*math.cos(t),r*.42*math.sin(t),0), rot=(0,0,t), parent=e)
    cyl(hub, h*1.6, mat, parent=e, smooth=True); cyl(hub*.5, h*2.6, STEEL, parent=e, smooth=True); return e
# ---- layers, top to bottom: (rest height, exploded height) ----
E = part("crystal", .62, 7.2)
def dome(bm):
    a = [[bm.verts.new((rr*math.cos(t), rr*math.sin(t), .16*(1-(rr/1.86)**2)+zz)) for t in np.linspace(0,2*np.pi,96,endpoint=False)] for rr, zz in [(1.86,-.12)]+[(1.86*(1-i/14),0) for i in range(14)]]
    for x, y in zip(a, a[1:]):
        for j in range(96): bm.faces.new((x[j],x[(j+1)%96],y[(j+1)%96],y[j]))
    bm.faces.new(a[-1])
mesh("dome", dome, glass("sapphire","#E8F6FF",.8,.05), parent=E, smooth=True)
E = part("bezel", .5, 6.0); ring(2.16,1.84,.26,GOLD,parent=E,bev=.05); [box((.03,.12,.03),STEEL,loc=(2.0*math.cos(a),2.0*math.sin(a),.135),rot=(0,0,a-math.pi/2),parent=E) for a in np.linspace(0,2*np.pi,60,endpoint=False)]
E = part("hands", .34, 4.9); hh, mh, sh = (link(bpy.data.objects.new(n, None), E) for n in ("h","m","s"))
def hand(par, L, w, mat, z, tail=.25, lume=True):
    def f(bm):
        o_ = [(-w*.35,-tail),(w*.35,-tail),(w*.5,L*.25),(w*.5,L*.78),(0,L),(-w*.5,L*.78),(-w*.5,L*.25)]; a = [[bm.verts.new((x,y,z+k)) for x, y in o_] for k in (0,.035)]; bm.faces.new(a[1]); bm.faces.new(a[0][::-1]); [bm.faces.new((a[0][i],a[0][(i+1)%7],a[1][(i+1)%7],a[1][i])) for i in range(7)]
    mesh("hand", f, mat, parent=par); (box((w*.42,L*.42,.012),LUME,loc=(0,L*.52,z+.04),parent=par) if lume else 0)
hand(hh,1.0,.2,GOLD,0); hand(mh,1.5,.15,GOLD,.06); hand(sh,1.62,.035,flat("sec","#FF5A2A",.3,0,0,.5),.12,.5,False); cyl(.1,.2,GOLD,loc=(0,0,.08),parent=E,smooth=True)
E = part("dial", .2, 3.8); cyl(1.84,.06,DIAL,parent=E,seg=128)
for i in range(12): a = i*math.pi/6; box((.09 if i % 3 else .15,.36,.06),GOLD,loc=(1.48*math.sin(a),1.48*math.cos(a),.055),rot=(0,0,-a),parent=E,bevel=.012)
for i in range(60): a = i*math.pi/30; box((.014,.07,.01),LUME,loc=(1.75*math.sin(a),1.75*math.cos(a),.035),rot=(0,0,-a),parent=E)
text("JB",.26,GOLD,loc=(0,.72,.035),parent=E,extrude=.012); text("automatic",.12,LUME,loc=(0,-.62,.033),parent=E,extrude=.004)
E = part("train", -.05, 2.55); G1 = gear(64,.82,.06,BRASS,loc=(-.55,.45,0),parent=E); G2 = gear(48,.6,.06,BRASS,loc=(.62,.86,.05),parent=E,spokes=4); G3 = gear(56,.7,.06,BRASS,loc=(.72,-.42,0),parent=E); G4 = gear(24,.32,.08,STEEL,loc=(-.12,-.62,.06),parent=E,spokes=3); G5 = gear(20,.27,.08,STEEL,loc=(-.98,-.72,0),parent=E,spokes=3)
E = part("spring", -.3, 1.3); ring(1.0,.93,.3,GOLD,parent=E)
cu = bpy.data.curves.new("spiral","CURVE"); cu.dimensions = "3D"; cu.extrude = .11; cu.bevel_depth = .006; cu.materials.append(BLUED); sp = cu.splines.new("POLY"); n_ = 700; sp.points.add(n_-1)
for i in range(n_): t = i/(n_-1); a = t*2*math.pi*9; rr = .14+.76*t; sp.points[i].co = (rr*math.cos(a), rr*math.sin(a), 0, 1)
link(bpy.data.objects.new("spiral", cu), E); cyl(.13,.34,STEEL,parent=E,smooth=True); [cyl(.05,.3,PLATE,loc=(1.35*math.cos(a),1.35*math.sin(a),0),parent=E) for a in (.5,2.6,4.7)]
E = part("balance", -.55, .1); BW = link(bpy.data.objects.new("bw", None), E); ring(.95,.82,.09,GOLD,parent=BW); [box((1.7,.09,.05),GOLD,rot=(0,0,a),parent=BW) for a in (0,math.pi/2)]; [cyl(.055,.11,STEEL,loc=(.98*math.cos(a),.98*math.sin(a),0),rot=(0,math.pi/2,a),parent=BW,seg=20) for a in np.linspace(.4,6.68,10,endpoint=False)]; cyl(.09,.3,RUBY,parent=BW,smooth=True)
hs = bpy.data.curves.new("hair","CURVE"); hs.dimensions = "3D"; hs.bevel_depth = .01; hs.materials.append(BLUED); sp = hs.splines.new("POLY"); sp.points.add(399)
for i in range(400): t = i/399; a = t*2*math.pi*7; rr = .1+.42*t; sp.points[i].co = (rr*math.cos(a), rr*math.sin(a), .1, 1)
link(bpy.data.objects.new("hair", hs), BW)
E = part("case", -.35, -1.9); ring(2.2,1.9,1.0,STEEL,parent=E,bev=.07); cyl(1.92,.06,PLATE,loc=(0,0,-.4),parent=E,seg=96)
for i in range(14): a = R_ = i*.449+.2; cyl(.06,.05,(RUBY if i % 3 == 0 else STEEL),loc=((.6+.95*((i*7)%5)/5)*math.cos(a),(.6+.95*((i*7)%5)/5)*math.sin(a),-.35),parent=E,seg=20)
for sx in (-1,1):
    for sy in (-1,1): box((.34,.95,.5),STEEL,loc=(sx*1.12,sy*2.2,-.18),rot=(sy*-.28,0,0),parent=E,bevel=.09)
CR = link(bpy.data.objects.new("crown", None), E); CR.location = (2.42,0,0); gear(26,.27,.3,GOLD,loc=(0,0,0),parent=CR,spokes=0,hub=.22).rotation_euler = (0,math.pi/2,0)
for sy in (-1,1):
    def strap(bm):
        P = []; 
        for i in range(40): s_ = i/39*5.2; a = min(s_/3.0, 1.55); y = 2.25+3.0*math.sin(a); z = -.25-3.0*(1-math.cos(a))-max(0, s_-4.65); w = .92-.05*s_; nx = (math.sin(a), math.cos(a)); P.append([bm.verts.new((x, sy*(y+nx[0]*h), z+nx[1]*h)) for x, h in ((-w,-.09),(w,-.09),(w,.07),(w*.6,.12),(-w*.6,.12),(-w,.07))])
        for a_, b_ in zip(P, P[1:]): [bm.faces.new((a_[i],a_[(i+1)%6],b_[(i+1)%6],b_[i])) for i in range(6)]
        bm.faces.new(P[0]); bm.faces.new(P[-1])
    mesh("strap", strap, LEATHER, parent=E, bevel=.03)
E = part("rotor", -.95, -3.3)
def half(bm):
    A_ = np.linspace(0, math.pi, 49); a = [[bm.verts.new((r_*math.cos(t), r_*math.sin(t), z)) for t in A_] for r_, z in ((1.75,-.05),(1.75,.09),(1.3,.09),(1.3,.03),(.25,.03),(.25,-.05))]
    for i in range(6): [bm.faces.new((a[i][j],a[i][j+1],a[(i+1)%6][j+1],a[(i+1)%6][j])) for j in range(48)]
    bm.faces.new([a[i][0] for i in range(6)][::-1]); bm.faces.new([a[i][-1] for i in range(6)])
RO = link(bpy.data.objects.new("ro", None), E); mesh("half", half, flat("rotor","#F2BE6A",.45,.45,.3,.22), parent=RO, bevel=.015); ring(.32,.12,.16,STEEL,parent=RO)
# ---- motion ----
order = ["crystal","bezel","hands","dial","train","spring","balance","case","rotor"]
def split(name, f):
    i = order.index(name); u = ease((f-78-i*2.5)/46); v = ease((f-632-(8-i)*4)/20); return u*(1-v)
SEQ = ["crystal","hands","dial","train","spring","balance","rotor","case"]
def room(name, f):   # clear space above and below the part being named
    if not 150 <= f < 650: return 0
    k = order.index(name); at = lambda j: 0 if j < 0 or j > 7 else 1.0*np.sign(order.index(SEQ[j])-k); j = min((f-150)//60, 8); return float(lerp(at(j-1), at(j), ease((f-150-j*60)/16)))
for f in range(-1, END+1):
    t = f/30
    for n_, (e, z0, z1) in parts.items(): e.location = (0,0,lerp(z0, z1, split(n_, f))+room(n_, f)); e.keyframe_insert("location", frame=f)
    beat = math.floor(t*8)/8; sh.rotation_euler = (0,0,-(math.radians(6)*(beat+20))); mh.rotation_euler = (0,0,-math.radians(50+t*.1)); hh.rotation_euler = (0,0,math.radians(55)); BW.rotation_euler = (0,0,math.radians(130)*math.sin(2*math.pi*4*t)); RO.rotation_euler = (0,0,t*1.6)
    for q, s_ in ((G1,.25),(G2,-.25*64/48),(G3,.3),(G4,-.3*56/24),(G5,-.25*64/20)): q.rotation_euler = (0,0,s_*t); q.keyframe_insert("rotation_euler", frame=f)
    tl = 1-ease((f-58)/44)*(1-ease((f-690)/40)); ROOT.rotation_euler = (math.radians(62)*tl,0,math.radians(-20)+2*math.pi*min(f,712)/712); [q.keyframe_insert("rotation_euler", frame=f) for q in (sh,mh,hh,BW,RO,ROOT)]
m, N, p, o = material("bg"); P = N.n("ShaderNodeNewGeometry").outputs["Position"]; s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], P); c = N.mix(N.rng(s.outputs[2], -14, 16), lin("#C4604E"), lin("#2C143C")); N.put(p.inputs["Base Color"], (0,0,0,1)); N.put(p.inputs["Emission Color"], c); p.inputs["Emission Strength"].default_value = .55; p.inputs["Roughness"].default_value = 1; cyl(48,260,m,caps=False,smooth=True)
area((-6,-7,10),(0,0,1),5,1500,"#FFE4C4",7); area((8,-3,4),(0,0,1),2.5,800,"#A9C8FF",10); area((0,9,8),(0,0,2),6,1100,"#FFB070"); area((0,-11,-3),(0,0,-1),6,900,"#FFE2C0"); area((3,-5,-9),(0,0,-3.5),4,500,"#FFD0A0")
FOC = [("crystal",6.6),("hands",4.9),("dial",3.8),("train",2.55),("spring",1.3),("balance",.1),("rotor",-3.3),("case",-1.9)]
shot("hook",0,75,lambda u,f:((-1.4+1.2*u,-8.6+1.6*u,2.6-.5*u),(0,0,.15),0,48),4)
shot("wide",75,150,lambda u,f:((3.5-2*u,-17-6*ease(u),6.5+1.5*u),(0,0,.3+1.5*ease(u)),0,42))
def tour(u, f):
    i = min(7, (f-150)//60); q = ease(((f-150)-i*60)/16) if f >= 150 else 1; i = max(i, 0); z1 = FOC[i][1]; z0 = FOC[max(i-1,0)][1]; z = lerp(z0, z1, q); a = -.5+f*.0022; r = 9.2 if i < 7 else lerp(9.2, 12, q); return (r*math.sin(a), -r*math.cos(a), z+4.4), (0,0,z+.45), 0, 40, math.hypot(r, 4)
shot("tour",150,630,tour,5)
shot("snap",630,700,lambda u,f:((-4+3*u,-22+7*ease(u*1.3),7-1.5*u),(0,0,1.6-1.6*ease(u*1.3)),0,42))
shot("end",700,780,lambda u,f:((1.6-1.3*u,-8.8+1.0*u,2.8-.6*u),(0,0,.15),0,46),4)
render(OUT, JOBS)
