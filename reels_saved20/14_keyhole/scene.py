"""Reel 14: one unbroken camera move: through a keyhole, across a room, into a clock, and back out."""
import sys, os; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "../kit"), os.path.dirname(os.path.abspath(__file__))]
import bl; from extra import *; from run import *
OUT, JOBS = start(END, exposure=.45); sc = bl.sc; world("#16203A", .28); R = random.Random(23); F = np.arange(END+1); Q90 = (math.pi/2,0,0)
BRASS, BR2, STEEL, BLUED, IVORY, BLK, GOLD = flat("brass","#D9A348",.24,1), flat("br2","#B9812F",.34,1), flat("steel","#CDD1D6",.18,1), flat("blued","#23409A",.2,.9), flat("ivory","#D9CBAA",.5,0,.3), flat("blk","#17130F",.45), flat("gold","#E8BC62",.2,1); RUBY = flat("ruby","#D01848",.12,0,1,.4)
# ---- door with a real hole in it ----
DOOR = planks("door","#4A1F12","#8E4526",2.6,0,.38,(9,9,.8),1.0); FRM = planks("frm","#3A180E","#6E3219",9,2,.42,(1.2,1.2,1.2),1.6)
def keycut(y, d):
    c = cyl(.07,d,BLK,loc=(0,y,10.0),rot=Q90,seg=40); w = slab([(-.034,-.03),(.034,-.03),(.052,-.24),(-.052,-.24)], d, BLK, loc=(0,y,10.0), rot=Q90); return [c, w]
cut(box((9,.42,21),DOOR,loc=(0,.0,10.5)), keycut(0,1.2)); esc = loft([(-.62,.02,.03,0),(-.58,.12,.03,0),(-.4,.2,.035,0),(0,.23,.04,0),(.3,.2,.035,0),(.5,.12,.03,0),(.56,.02,.03,0)], BRASS, axis="z", loc=(0,-.225,9.95), pw=5); cut(esc, keycut(-.22,.5)); ringmesh(.088,.072,.03,GOLD,seg=64,bev=.004,loc=(0,-.268,10.0),rot=Q90)
[cyl(.022,.02,STEEL,loc=(0,-.27,z),rot=Q90,seg=24) for z in (10.36,9.5)]
cyl(.09,.6,BRASS,loc=(0,-.5,11.3),rot=Q90,smooth=True); ball((.34,.26,.34),BRASS,loc=(0,-.85,11.3)); cyl(.3,.06,BR2,loc=(0,-.24,11.3),rot=Q90,bevel=.02)
for x, z, w, h in ((-2.4,15.6,2.9,7.4),(2.4,15.6,2.9,7.4),(-2.4,5,2.9,6.4),(2.4,5,2.9,6.4)):
    for a, b, c, d in ((x,z+h/2,w,.16),(x,z-h/2,w,.16),(x-w/2,z,.16,h),(x+w/2,z,.16,h)): box((c,.14,d),DOOR,loc=(a,-.24,b),bevel=.04)
[box((1.3,1.0,22),FRM,loc=(q*5.15,.1,11),bevel=.08) for q in (-1,1)]; box((12,1.0,1.3),FRM,loc=(0,.1,21.6),bevel=.08); WL0 = flat("hall","#3C4A56",.85); [box((14,.6,30),WL0,loc=(q*12.7,.1,14)) for q in (-1,1)]
# ---- the room ----
FLR = planks("floor","#3B2415","#7A4C2C",2.0,0,.35,(5,.5,5),1.0); box((44,38,.2),FLR,loc=(0,18.6,-.1))
m, N, p, o = material("paper"); P = N.n("ShaderNodeNewGeometry").outputs["Position"]; s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], P); st = N.m("LESS_THAN", N.m("FRACT", N.m("DIVIDE", N.m("ADD", s.outputs[0], s.outputs[1]), 1.6)), .5); N.put(p.inputs["Base Color"], N.mix(N.rng(s.outputs[2], 7.9, 8.0), lin("#33190F"), N.mix(st, lin("#1F4A40"), lin("#285A4E")))); p.inputs["Roughness"].default_value = .8; PAP = m
box((44,.4,30),PAP,loc=(0,36.9,14)); [box((.4,38,30),PAP,loc=(q*17.6,18.6,14)) for q in (-1,1)]; box((44,38,.3),flat("ceil","#B8AE9C",.9),loc=(0,18.6,28)); box((44,.12,.35),FRM,loc=(0,36.65,8.1)); [box((.12,38,.35),FRM,loc=(q*17.3,18.6,8.1)) for q in (-1,1)]
RUG = flat("rug","#4E1016",.95); box((13,17,.08),RUG,loc=(0,19,.05)); box((11.8,15.8,.09),flat("rug2","#C89B4C",.95),loc=(0,19,.052)); box((11.2,15.2,.1),RUG,loc=(0,19,.054))
BK = [flat(f"bk{i}",c,.7) for i, c in enumerate(("#6E2B22","#2C4A66","#7A6A3A","#3C5B3E","#8A5A33","#4A2F4F"))]
for q in (-1,1):   # bookcases either side of the clock
    x = q*8.8; box((8.6,2.4,.3),FRM,loc=(x,35.4,.2)); [box((.35,2.4,21),FRM,loc=(x+k*4.3,35.4,10.5)) for k in (-1,1)]
    for z in np.arange(3.2,21.5,3.6):
        box((8.6,2.4,.25),FRM,loc=(x,35.4,z)); u = x-3.9
        while u < x+3.7: w = R.uniform(.28,.7); h = R.uniform(1.9,2.9); (box((w*.93,1.6,h),R.choice(BK),loc=(u+w/2,35.2,z+.13+h/2),bevel=.03) if R.random() < .92 else None); u += w
DSK = planks("desk","#3A1B0E","#7C4022",1.4,1,.3,(.6,6,6),1.2); box((9,4.6,.35),DSK,loc=(-1.5,16.5,7.6),bevel=.06); [box((.5,.5,7.4),DSK,loc=(-1.5+a*4.1,16.5+b*1.9,3.7)) for a in (-1,1) for b in (-1,1)]
for i in range(6): box((2.1,1.5,.012),IVORY,loc=(-1.0+R.uniform(-.6,.6),16.2+R.uniform(-.5,.5),7.79+.012*i),rot=(0,0,R.uniform(-.5,.5)))
[box((R.uniform(1.5,1.9),R.uniform(1.1,1.3),.32),BK[i],loc=(2.0,17.2,7.95+.33*i),rot=(0,0,R.uniform(-.3,.3)),bevel=.03) for i in range(4)]
cyl(.5,.12,BRASS,loc=(-3.4,17,7.84),bevel=.03); cyl(.17,1.5,IVORY,loc=(-3.4,17,8.6),smooth=True); FLM = glow("flame","#FFC46A",26,"#FF7A1F"); fl = ball((.1,.1,.26),FLM,loc=(-3.4,17,9.62)); fl.visible_shadow = False; k_ = 1+.12*np.sin(F*1.3)+.09*np.sin(F*2.9+1); bake(fl,"scale",np.stack([2-k_,2-k_,k_],1)); cl = link(bpy.data.objects.new("cl", bpy.data.lights.new("cl","POINT"))); cl.location = (-3.4,17,9.9); cl.data.color = lin("#FFB662")[:3]; cl.data.shadow_soft_size = .15; bake(cl.data,"energy",4200*k_)
WN = flat("win","#8FB4FF",.5,0,0,3.2); box((.1,7,12),WN,loc=(17.35,22,14)); [box((.3,.22,12),FRM,loc=(17.2,22+q*3.5,14)) for q in (-1,0,1)]; [box((.3,7,.22),FRM,loc=(17.2,22,14+q*3)) for q in (-2,-1,0,1,2)]
sp = area((16.4,22,15),(-2,24,3),7,16000,"#8FB4FF",11); BEAM = glow("beam","#A9C4FF",3)
for q in range(2): bm_ = slab([(0,-1.6),(0,1.6),(22,2.2),(22,-2.2)], .01, BEAM, loc=(17,20.4+3.4*q,15.5), rot=(0,math.pi*.86,0)); bm_.color = (1,1,1,.015); bm_.visible_shadow = False
fg = area((-16.6,20,3.2),(0,20,4),4,9000,"#FF8A3A",3); 
# ---- the clock ----
CZ, FY = 15.0, 33.0; CS = planks("case","#3E1B0D","#8A4722",5,2,.28,(5,5,.6),1.2); box((.3,3.2,13),CS,loc=(-2.35,34.7,5.6)); box((.3,3.2,13),CS,loc=(2.35,34.7,5.6)); box((5.4,3.8,1.3),CS,loc=(0,34.6,.65),bevel=.1); box((5.2,3.6,.3),CS,loc=(0,34.6,12.3),bevel=.08); [box((.3,3.4,5.6),CS,loc=(q*2.35,34.7,15.1)) for q in (-1,1)]; box((5.4,3.8,.35),CS,loc=(0,34.6,18.0),bevel=.1); [cyl(.16,5.2,BRASS,loc=(q*2.32,32.95,15.1),smooth=True) for q in (-1,1)]
for q in (-1,1): loft([(0,.2,.2,0),(.25,.32,.32,0),(.5,.2,.2,0),(.9,.03,.03,0)], BRASS, axis="z", loc=(q*2.2,33.4,18.2), pw=2)
arc = [(2.6*math.cos(t),1.5*math.sin(t)) for t in np.linspace(0,math.pi,24)]; slab(arc, .4, CS, loc=(0,33.3,18.15), rot=Q90, bevel=.04)
cut(box((4.6,.16,5.5),CS,loc=(0,33.14,15.1)), [cyl(1.86,.6,BLK,loc=(0,33.14,CZ),rot=Q90,seg=96)]); [box((.32,.3,11.2),CS,loc=(q*1.95,33.2,6.5),bevel=.04) for q in (-1,1)]; [box((4.2,.3,.32),CS,loc=(0,33.2,z),bevel=.04) for z in (1.2,11.9)]; box((4.6,.1,18),flat("inside","#2A130A",.7),loc=(0,36.2,9)); 
HOLES = [(.55,-.55),(-.55,-.55)]; dial = cyl(1.8,.05,IVORY,loc=(0,33.04,CZ),rot=Q90,seg=160); cut(dial, [cyl(.17,.4,BLK,loc=(x,33.04,CZ+z),rot=Q90,seg=48) for x, z in HOLES]); [ringmesh(.215,.168,.05,GOLD,seg=64,bev=.008,loc=(x,33.0,CZ+z),rot=Q90) for x, z in HOLES]; ringmesh(1.98,1.76,.16,BRASS,seg=160,bev=.03,loc=(0,32.99,CZ),rot=Q90)
for i, t in enumerate("XII I II III IV V VI VII VIII IX X XI".split()): a = math.pi/2-2*math.pi*i/12; text(t,.36,BLK,extrude=.004,loc=(1.32*math.cos(a),33.008,CZ+1.32*math.sin(a)),rot=(math.pi/2,-(a-math.pi/2),0))
for i in range(60): a = 2*math.pi*i/60; box((.075 if i % 5 else .12,.012,.014 if i % 5 else .034),BLK,loc=(1.64*math.cos(a),33.01,CZ+1.64*math.sin(a)),rot=(0,-a,0))
def hand(L, w, y, ang, tail=.25):
    e = null("hand", None, (0,y,CZ)); e.rotation_euler = (math.pi/2,0,0); q = null("h", e); slab([(-tail,-w*.5),(0,-w),(L*.68,-w*.55),(L*.76,-w*1.7),(L*.86,-w*.7),(L,0),(L*.86,w*.7),(L*.76,w*1.7),(L*.68,w*.55),(0,w),(-tail,w*.5)], .018, BLUED, parent=q, bevel=.004); cyl(.07,.03,BLUED,parent=q); return q
mn = hand(1.52,.032,32.86,0); bake(mn,"rotation_euler",np.stack([F*0,F*0,math.pi/2-np.floor(F/30)*math.radians(.1)-math.radians(50*6)],1)); hr = hand(1.0,.045,32.92,0); hr.rotation_euler = (0,0,math.pi/2-math.radians(1.83*30)); cyl(.045,.24,GOLD,loc=(0,32.92,CZ),rot=Q90,smooth=True)
# ---- movement: wheels turn on Y, one tick a second ----
T_ = F/30; tk = np.floor(T_)+np.clip((T_-np.floor(T_))/.09,0,1)-1; MV = null("mv", None, (0,0,CZ)); MV.rotation_euler = (math.pi/2,0,0)   # local x = x, local y = z, local z = -y
def wheel(t, r, x, z, y, per, mat=BRASS, sp=5, h=.06): g = gear(t, r, h, mat, sp, .14, STEEL, parent=MV, loc=(x,z,-y)); bake(g,"rotation_euler",np.stack([F*0,F*0,tk*math.radians(per)],1)); return g
wheel(72,.86,-.78,-.62,33.86,2.0); wheel(60,.68,.88,.38,34.24,-2.6,BR2); wheel(14,.17,-.78,-.62,34.1,2.0,STEEL,0,.22); wheel(48,.5,-.55,.95,34.46,4.5); wheel(12,.14,.88,.38,34.46,-2.6,STEEL,0,.2); wheel(40,.42,.95,-.75,34.6,5.0); wheel(90,1.05,.35,-.35,34.95,-1.2,BR2); wheel(36,.36,-1.35,.35,34.75,-6); wheel(12,.13,-.55,.95,34.7,4.5,STEEL,0,.18)
esc = null("esc", MV, (.1,1.5,-34.6)); pt = []
for i in range(30): a = 2*math.pi*i/30; pt += [(.36*math.cos(a),.36*math.sin(a)),(.47*math.cos(a+.10),.47*math.sin(a+.10)),(.455*math.cos(a+.125),.455*math.sin(a+.125)),(.36*math.cos(a+.15),.36*math.sin(a+.15))]
cut(slab(pt, .045, GOLD, parent=esc), [ringmesh(.31,.07,.4,GOLD,parent=esc)]); [box((.62,.045,.04),GOLD,rot=(0,0,k*math.pi/3),parent=esc) for k in range(3)]; cyl(.075,.09,GOLD,parent=esc,smooth=True); cyl(.03,.5,STEEL,parent=esc,smooth=True); cyl(.045,.02,RUBY,loc=(0,0,.12),parent=esc,smooth=True); bake(esc,"rotation_euler",np.stack([F*0,F*0,-tk*math.radians(6)],1))
sw = np.sin(np.pi*(T_-.5)); an = null("anchor", MV, (.1,2.08,-34.6)); bake(an,"rotation_euler",np.stack([F*0,F*0,math.radians(5)*np.clip(sw*2.2,-1,1)],1)); ARM = [(-.42,-.34),(-.36,-.40),(-.30,-.22),(-.12,-.07),(.12,-.07),(.30,-.22),(.36,-.40),(.42,-.34),(.38,-.12),(.14,.07),(-.14,.07),(-.38,-.12)]; slab(ARM, .05, BLUED, parent=an, bevel=.006); cyl(.06,.4,STEEL,parent=an,smooth=True); cyl(.05,.02,RUBY,loc=(0,0,.05),parent=an,smooth=True); [box((.03,.09,.055),RUBY,loc=(q*.375,-.34,0),rot=(0,0,q*.5),parent=an) for q in (-1,1)]
m, N, p, o = material("plate"); tc = N.n("ShaderNodeTexCoord").outputs["Object"]; vo = N.n("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 5; vo.inputs["Randomness"].default_value = 0; N.put(vo.inputs["Vector"], tc); N.put(p.inputs["Base Color"], N.mix(vo.outputs["Distance"], lin("#E3B45C"), lin("#A87328"))); N.put(p.inputs["Roughness"], N.m("ADD", .18, N.m("MULTIPLY", vo.outputs["Distance"], .5))); p.inputs["Metallic"].default_value = 1; box((3.9,.08,4.6),m,loc=(0,35.35,15.2),bevel=.02); [cyl(.09,2.3,BRASS,loc=(q*1.75,34.2,CZ+z),rot=Q90,smooth=True) for q in (-1,1) for z in (-1.75,2.1)]
[cyl(.055,.03,RUBY,loc=(x,35.29,CZ+z),rot=Q90,smooth=True) for x, z in ((-.78,-.62),(.88,.38),(-.55,.95),(.95,-.75),(.35,-.35),(-1.35,.35))]
pn = null("pend", None, (.1,34.95,17.0)); bake(pn,"rotation_euler",np.stack([F*0,math.radians(4.2)*sw,F*0],1)); cyl(.05,10.4,GOLD,loc=(0,0,-5.4),parent=pn,smooth=True); cyl(.95,.22,BRASS,loc=(0,0,-10.6),rot=Q90,parent=pn,bevel=.06); [cyl(.3,2.8,BRASS,loc=(q*1.1,34.4,7.4+q*.8),smooth=True) for q in (-1,1)]
# ---- light ----
area((-2.6,-3.6,12.2),(0,0,10),1.6,330,"#FFC98A"); area((3.4,-5,14),(0,0,10.5),2.5,160,"#8FB0FF"); area((3.5,27.5,20),(0,33,14.5),3,1150,"#FFD9A6"); 
for x, y, z, e, c in ((-1.6,33.3,16.6,20,"#FFD9A0"),(1.7,33.5,16.4,20,"#FFE7C4"),(1.5,33.4,13.6,30,"#FFC27A"),(-1.6,34.9,13.6,30,"#8FC2FF"),(-.2,33.25,17.1,9,"#FFF0D6")): l = area((x,y,z),(0,34.7,15.4),.7,e,c)
area((0,33.4,9.6),(0,34.9,6),1,60,"#FFD0A0")
# ---- the one shot ----
if JOBS == "clear":   # real distance from the lens to the nearest surface, in every direction
    out = []; g = (1+5**.5)/2; D_ = [Vector((math.cos(2*math.pi*i/g)*math.sqrt(1-z*z), math.sin(2*math.pi*i/g)*math.sqrt(1-z*z), z)) for i in range(160) for z in [1-2*(i+.5)/160]]
    skip = [o_ for o_ in sc.objects if o_.type == "MESH" and o_.active_material and o_.active_material.name in ("beam","flame")]; [setattr(o_,"hide_viewport",True) for o_ in skip]
    for f in range(END):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); P = Vector(path(clock(f))[:3]); best = 99
        for d in D_:
            h = sc.ray_cast(dg, P, d, distance=60)
            if h[0]: best = min(best, (h[1]-P).length)
        out.append(round(best*100, 1))
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"clear.json"),"w")); print("CLEAR min", min(out), "at", out.index(min(out)))
else:
    def fly(u, f): p = path(clock(max(f,0))); e, l = Vector(p[:3]), Vector(p[3:6]); w = .006*min(1,(l-e).length); return e+Vector((w*math.sin(f*.11),0,w*math.sin(f*.083))), l, 1.2*math.sin(f*.03), p[6], (l-e).length*(1 if 60 < clock(max(f,0)) else 1)
    shot("fly",0,END,fly,4.0); sc.eevee.shadow_pool_size = "1024"; render(OUT, JOBS)
