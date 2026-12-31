"""Reel 20: hammer vs feather, with air and without. Real free fall: h = g t^2 / 2 over a 2.0 m drop."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../kit"))
import bl; from bl import *
END = 720; OUT, JOBS = start(END, exposure=.1); sc = bl.sc; world("#4A5A6A", .6)
STEEL, BRASS, WOOD, DARK, PAD = flat("steel","#C9CED4",.22,1), flat("brass","#D9A441",.25,1), flat("wood","#A8642F",.5,0,.3), flat("dark","#1B1E23",.35,.6), flat("pad","#2A2E35",.9)
m, N, p, o = material("floor"); P = N.n("ShaderNodeNewGeometry").outputs["Position"]; n = N.noise(P, 2.2, 8, .6); N.put(p.inputs["Base Color"], N.mix(n, lin("#2A2D32"), lin("#4A4E55"))); N.put(p.inputs["Roughness"], N.rng(n, .3, .7, .25, .6)); FLOOR = m
m, N, p, o = material("wall"); P = N.n("ShaderNodeNewGeometry").outputs["Position"]; s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], P); N.put(p.inputs["Base Color"], N.mix(N.rng(s.outputs[2], -.5, 4), lin("#3FA0B8"), lin("#1C5570"))); p.inputs["Roughness"].default_value = .85; WALL = m
box((14,14,.1), FLOOR, loc=(0,0,-.65)); box((20,.1,16), WALL, loc=(0,3.4,7))
# chamber
cyl(.74,.5,DARK,loc=(0,0,-.35),bevel=.03); cyl(.68,.09,STEEL,loc=(0,0,-.06),bevel=.015); cyl(.55,.03,PAD,loc=(0,0,0)); cyl(.68,.1,STEEL,loc=(0,0,2.75),bevel=.015); cyl(.3,.12,DARK,loc=(0,0,2.86),bevel=.02)
cyl(.58,2.72,glass("tube",face=.02),loc=(0,0,1.34),caps=False,seg=128,smooth=True)
for i in range(8): a = i*math.pi/4+.39; [cyl(.024,.05,BRASS,loc=(.63*math.cos(a),.63*math.sin(a),z),seg=6) for z in (2.82,.0)]
for x, z in ((-.22,2.5),(.2,2.1)): cyl(.012,2.78-z,STEEL,loc=(x,0,(2.78+z)/2),smooth=True); box((.08,.06,.05),DARK,loc=(x,0,z+.01),bevel=.008)
cyl(.045,1.4,STEEL,loc=(1.3,.1,-.18),rot=(0,math.pi/2,0)); 
# gauge
G = link(bpy.data.objects.new("gauge", None)); G.location = (0,-.78,-.33); G.rotation_euler = (math.radians(78),0,0)
cyl(.2,.07,BRASS,parent=G,bevel=.01); cyl(.18,.075,flat("face","#F3F0E6",.6),parent=G); BLK, RED = flat("ink","#14161A",.6), flat("red","#E2231A",.4,0,0,.4)
for i in range(11): a = math.radians(225-27*i); box((.028,.006,.004),BLK,loc=(.15*math.cos(a),.15*math.sin(a),.04),rot=(0,0,a),parent=G)
text("0",.045,BLK,loc=(-.085,-.085,.041),parent=G); text("1000",.034,BLK,loc=(.082,-.085,.041),parent=G); text("mbar",.032,BLK,loc=(0,.055,.041),parent=G)
ND = link(bpy.data.objects.new("needle", None), G); ND.location = (0,0,.048); box((.15,.011,.005),RED,loc=(.055,0,0),parent=ND); cyl(.018,.012,BLK,parent=ND)
def ang(mb): return math.radians(225-270*mb/1000)
# hammer
HM = link(bpy.data.objects.new("hammer", None)); cyl(.017,.3,WOOD,loc=(0,0,.02),r2=.013,parent=HM,smooth=True); cyl(.02,.1,DARK,loc=(0,0,.1),parent=HM,smooth=True)
box((.075,.05,.05),STEEL,loc=(0,0,-.13),parent=HM,bevel=.008); cyl(.03,.05,STEEL,loc=(-.06,0,-.13),rot=(0,math.pi/2,0),parent=HM,bevel=.005); cyl(.026,.075,STEEL,r2=.004,loc=(.07,0,-.13),rot=(0,math.pi/2,0),parent=HM)
# feather: quill + individual barbs
FE = link(bpy.data.objects.new("feather", None)); R = random.Random(5); m, N, p, o = material("feather"); at = N.n("ShaderNodeNewGeometry"); tc = N.n("ShaderNodeTexCoord"); s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], tc.outputs["Object"]); N.put(p.inputs["Base Color"], N.mix(N.rng(s.outputs[0], .02, .15), lin("#FFFFFF"), lin("#FF7A2F"))); p.inputs["Roughness"].default_value = .7; p.inputs["Emission Color"].default_value = (1,.95,.9,1); p.inputs["Emission Strength"].default_value = .12
bow = lambda x: .55*x*x
def barbs(bm):
    for i in range(150):
        x = -.085+.225*i/149; w = .043*math.sin(math.pi*min(1, (i+9)/165)**.75)**.8
        for sd in (-1, 1):
            if R.random() < .035: continue
            L = w*R.uniform(.88, 1.06)*(1 if sd > 0 else .8); dx = L*.75; z = R.uniform(-.0015,.0015); q = [(x,0,bow(x)),(x+.0024,0,bow(x+.0024)),(x+dx*.6+.002,sd*L*.65,bow(x+dx*.6)+.006+z),(x+dx,sd*L,bow(x+dx)+.008+z)]; bm.faces.new([bm.verts.new(v) for v in q])
mesh("barbs", barbs, m, parent=FE)
def quill(bm):
    ring = []
    for i in range(24): x = -.15+.29*i/23; r = .0032*(1-i/26); ring.append([bm.verts.new((x, r*math.cos(k*math.pi/3), bow(x)+r*math.sin(k*math.pi/3))) for k in range(6)])
    for a, b in zip(ring, ring[1:]):
        for k in range(6): bm.faces.new((a[k], a[(k+1)%6], b[(k+1)%6], b[k]))
mesh("quill", quill, flat("quill","#F2E3C6",.4), parent=FE)
# ---- physics ----
H = HF = 2.0; T0 = math.sqrt(2*H/9.81)
def fall(t, bounce):   # hammer: height above rest after t seconds of free fall
    if t <= 0: return H
    if t < T0: return H-4.905*t*t
    v = 9.81*T0*bounce; k = t-T0; return max(0, v*k-4.905*k*k) if k < 2*v/9.81 else 0
def drift(t):          # feather in air: ~0.95 m/s terminal, side-slip with matching bank
    if t <= 0: return HF, 0, 0
    z = max(.0, HF-.95*(t-.12*(1-math.exp(-t/.12)))); A = min(1, t*2)*(1 if z > 0 else 0); return z, .06*math.sin(t*4.6)*A, -.55*math.cos(t*4.6)*A
def state(f):
    """phase, seconds since release"""
    if f < 90: return "air", -1
    if f < 240: return "air", (f-105)/30/2
    if f < 330: return "vac", -1
    if f < 420: return "vac", (f-345)/30/2
    if f < 550: return "vac", (f-428)/30/6
    return "vac", 9
RH, RF = .255, .045; HM.scale = FE.scale = (1.5,1.5,1.5)
for f in range(-1, END+1):
    ph, t = state(f); HM.location = (-.22, 0, RH+fall(t, .12)); HM.rotation_euler = (0, math.radians(0), .5)
    if ph == "air": z, x, b = drift(t); FE.location = (.17+x-(.02 if z > 0 else 0), 0, RF+z); FE.rotation_euler = (.35 if z > 0 else .1, b, .35+.25*math.sin(t*2) if t > 0 else .35)
    else: FE.location = (.17, 0, RF+fall(t, .06)); FE.rotation_euler = (.35, 0, .35)
    if f >= 330 or f < 240: pass
    mb = 1000 if f < 252 else 1000*(1-ease((f-252)/62)) if f < 330 else 0; ND.rotation_euler = (0,0,ang(mb)+(math.radians(1.2)*math.sin(f*1.9) if 252 < f < 318 else 0))
    for ob, ch in ((HM,"location"),(FE,"location"),(FE,"rotation_euler"),(ND,"rotation_euler")): ob.keyframe_insert(ch, frame=f)
# ---- light + cameras ----
area((-2.6,-2.4,3.4),(0,0,1.4),1.2,230,"#FFE9CF",2.6,spec=.12); area((2.8,-.6,2.6),(0,0,1.4),.5,170,"#BFE3FF",3.2,spec=.2); area((0,2.6,3.6),(0,1.6,0),2.6,260,"#9FE4FF",spec=.2); area((.0,-1.2,4.4),(0,0,1.2),.8,80,spec=.4)
shot("hook",0,90,lambda u,f:((-.8+.5*u,-2.75+.4*u,2.45-.05*u),(0,0,2.2),0,38),2.8)
shot("air",90,240,lambda u,f:((.35-.5*u,-5.3,1.75),(0,0,1.5),0,39))
shot("gauge",240,330,lambda u,f:((.28-.2*u,-2.1+.35*u,.12),(0,-.78,-.29),0,56),2.8)
shot("vac",330,420,lambda u,f:((-.35+.3*u,-5.3,1.75),(0,0,1.5),0,39))
def follow(u, f): z = RH+fall(state(f)[1], 0); return (.9-1.5*u,-2.5,z+.15),(0,0,max(z*.97,.12)),0,36
shot("replay",420,550,follow,4)
shot("fact",550,660,lambda u,f:((-1.6+.9*u,-4.6-.5*u,.9+.6*u),(0,0,1.5),0,35))
shot("outro",660,720,lambda u,f:((.5,-2.5-.25*u,.8),(0,0,.12),0,40),2.8)
render(OUT, JOBS)
