"""Reel 18: a robot wakes up in a workshop, tests itself, finds the beat, then spots the camera."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../kit"))
import bl; from rig import *
END = 750; OUT, JOBS = start(END, exposure=.25); sc = bl.sc; world("#1B2740", .35); R = random.Random(12); F = np.arange(END+1); LAMP = 84
WHT, ACC, DRK, MET = flat("w","#F0F1F3",.28,0,.7), flat("a","#FF7A1F",.35,0,.6), flat("k","#14171D",.3,.3), flat("m","#9AA3AF",.25,1); GLW = glow("eye","#62E6FF",16)
b = Biped("r"); bot = robot(b, WHT, ACC, DRK, GLW, MET)
k = Keys(x=0,y=0,z=.57,lean=20,nod=34,hl=(-.2,.34,.6),hr=(.2,.34,.6),fl=(-.15,.42,0),fr=(.15,.42,0),gl=.5,gr=.5)
k.at(60,"s",nod=30); k.at(84,"s"); k.at(106,"back",nod=-2,lean=6); k.at(116,"s"); k.at(130,"back",look=-42,twist=-10,nod=2); k.at(144,"s"); k.at(160,"back",look=40,twist=12); k.at(174,"s"); k.at(188,"back",look=0,twist=0,nod=4)
k.at(200,"s",hr=(.2,.34,.6)); k.at(218,"out",hr=(.13,.4,1.24),gr=0,nod=10,look=8,lean=8,tilt=-8); k.at(232,"s"); k.at(248,"s",gr=1); k.at(256,"s"); k.at(272,"s",gr=0,tilt=8); k.at(282,"in",gr=1); k.at(288,"out",gr=0); k.at(294,"in",gr=1); k.at(300,"out",gr=0,tilt=0); k.at(312,"s",hr=(.24,.32,.64),look=0,gr=.4)
k.at(326,"s",lean=42,y=.12,nod=-24,z=.6,hl=(-.3,.42,.62),hr=(.3,.42,.62)); k.at(350,"out",z=.95,y=.42,lean=-6,nod=0,hl=(-.58,.16,1.16),hr=(.58,.16,1.12)); k.at(364,"s",side=11,x=.05,hl=(-.66,.1,1.42),hr=(.56,.12,.94)); k.at(380,"s",side=-9,x=-.04,hl=(-.56,.12,.96),hr=(.66,.1,1.38)); k.at(394,"s",side=3,x=0,z=.92); k.at(410,"s",side=0,lean=0,hl=(-.32,.1,.9),hr=(.32,.1,.9),nod=-3); k.at(432,"s",nod=5,tilt=6)
for i in range(8):   # the dance: one pose per beat, 15 frames each
    f = 435+15*i; q = 1 if i % 2 else -1; up, dn = (-.42,.26,1.62), (-.4,.24,1.06); P = dict(side=10*q,x=.07*q,z=.85,hip=0,tilt=-8*q,nod=-2,look=12*q,gl=0,gr=0)
    P["hl"] = up if q > 0 else dn; P["hr"] = (-dn[0],dn[1],dn[2]) if q > 0 else (-up[0],up[1],up[2]); k.at(f+4,"out",**P); k.at(f+11,"s",z=.93)
k.at(560,"s"); k.at(566,"out",look=0,side=0,tilt=0,nod=0,x=0); k.at(588,"s",z=.93); k.at(600,"s",tilt=14); k.at(612,"s"); k.at(628,"out",y=.62,z=.86,lean=22,nod=-24,tilt=0,hl=(-.36,.2,.92),hr=(.36,.2,.92),fl=(-.14,.6,0),fr=None); k.at(652,"s",tilt=-9)
k.at(668,"back",y=.46,z=.93,lean=-7,nod=0,tilt=0,hl=(-.335,.0,1.0),hr=(.335,.0,1.0),gl=.8,gr=.8,fl=(-.2,.02,0),fr=(.2,.02,0)); k.at(684,"s",nod=8); k.at(692,"s",nod=-4); k.at(706,"s",tilt=11); k.at(750,"s",tilt=13)
def sample(f):
    p = k.sample(f); p["z"] += .003*math.sin(f*.12); p["lean"] += .8*math.sin(f*.12); return p
b.bake(sample, END)
# eyes: power flicker, blinks, glances, happy arcs at the end
on_ = np.ones(END+1); on_[5:22] = .0; on_[22:25] = .8; on_[25:29] = .05; on_[29:31] = 1; on_[31:40] = .08; on_[40:END+1] = 1; on_[40:52] = np.linspace(.4,1,12); bl_ = np.ones(END+1)
for f in (70,112,150,196,240,310,398,592,606,642): bl_[f:f+5] = [.5,.08,.05,.4,.8]
bl_[40:62] = np.linspace(.3,1,22); gz = np.array([np.clip(sample(int(f))["look"]*.0005, -.02, .02) for f in F]); wide = np.where((F >= 566) & (F < 660), 1.25, 1.0); happy = F >= 672
for i, e in enumerate(bot["eyes"]):
    q = -1 if i == 0 else 1; bake(e,"location",np.stack([q*.055+gz, F*0+.171, F*0+.172],1)); bake(e,"scale",np.stack([wide*(1-happy),F*0+1,bl_*wide*(1-happy)],1)); bake(e,"color",np.stack([F*0+1,F*0+1,F*0+1,on_],1))
    a = tube([(.036*math.cos(t),0,.03*math.sin(t)) for t in np.linspace(.15,math.pi-.15,14)], .0085, GLW, parent=b.e["head"], loc=(q*.057,.178,.158)); bake(a,"scale",happy[:,None]*np.ones((1,3)))
bake(bot["core"],"color",np.stack([F*0+1,F*0+1,F*0+1,on_*(.75+.25*np.sin(F*.2))],1))
# ---- workshop ----
def planks(name, c1, c2, w, ax, rough=.6):
    m, N, p, o = material(name); P = N.n("ShaderNodeNewGeometry").outputs["Position"]; s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], P); u = N.m("DIVIDE", s.outputs[ax], w); c = N.n("ShaderNodeTexWhiteNoise", noise_dimensions="1D"); N.put(c.inputs["W"], N.m("FLOOR", u)); mp = N.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1,8,8) if ax else (8,1 if name == "floor" else 8,1); N.put(mp.inputs[0], P); n = N.noise(mp.outputs[0], 2.2, 7, .6); gap = N.m("GREATER_THAN", N.m("ABSOLUTE", N.m("SUBTRACT", N.m("FRACT", u), .5)), .485)
    N.put(p.inputs["Base Color"], N.mix(gap, N.mix(N.m("ADD", N.m("MULTIPLY", n, .7), N.m("MULTIPLY", c.outputs["Value"], .35)), lin(c1), lin(c2)), lin("#0C0907"))); p.inputs["Roughness"].default_value = rough; N.put(p.inputs["Normal"], N.bump(N.m("SUBTRACT", n, N.m("MULTIPLY", gap, 2)), .25, .01)); return m
box((14,14,.1), planks("floor","#3A2A20","#6B4A34",.24,0,.42), loc=(0,0,-.05)); box((14,.1,6), planks("wall","#25323C","#3E5262",.32,0), loc=(0,-2.4,3))
PEG = flat("peg","#B98A5A",.8); box((2.6,.05,1.5),PEG,loc=(.5,-2.32,2.15)); TL = [flat(f"t{i}",c,.35,mt) for i,(c,mt) in enumerate((("#D8432B",0),("#C9CED6",1),("#F0B429",0),("#2C7DA0",0),("#1D1F24",0)))]
for i in range(9):
    x = -.65+i*.29; h = R.uniform(.35,.6); cyl(.022,h,R.choice(TL),loc=(x,-2.27,2.15+R.uniform(-.1,.15)),smooth=True); box((R.uniform(.08,.17),.04,R.uniform(.06,.12)),TL[1],loc=(x,-2.26,2.15+h/2+.05),bevel=.01)
SHF = flat("shelf","#6B4327",.6); box((3.4,.36,.05),SHF,loc=(-.2,-2.2,1.12)); 
for i in range(9): w = R.uniform(.18,.34); box((w,.26,R.uniform(.16,.34)),R.choice(TL),loc=(-1.7+i*.37,-2.18,1.26),bevel=.012)
CRT = planks("crate","#8A5C34","#C08850",.15,2); box((.62,.5,.46),CRT,loc=(0,-.08,.23),bevel=.012); box((.7,.6,.62),CRT,loc=(-1.45,-1.3,.31),rot=(0,0,.3),bevel=.012); box((.5,.45,.4),CRT,loc=(-1.4,-1.35,.82),rot=(0,0,-.2),bevel=.012)
box((1.2,.6,.05),SHF,loc=(1.55,-1.5,.82)); [box((.06,.06,.8),SHF,loc=(1.55+q*.52,-1.5+a*.22,.4)) for q in (-1,1) for a in (-1,1)]
m, N, p, o = material("screen"); P = N.n("ShaderNodeTexCoord").outputs["Object"]; s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], P); row = N.m("MULTIPLY", s.outputs[2], 34); cr = N.n("ShaderNodeTexWhiteNoise", noise_dimensions="1D"); N.put(cr.inputs["W"], N.m("FLOOR", row)); ln = N.m("MULTIPLY", N.m("LESS_THAN", N.m("FRACT", row), .5), N.m("LESS_THAN", N.m("ADD", s.outputs[0], .32), N.m("MULTIPLY", cr.outputs["Value"], .6))); p.inputs["Base Color"].default_value = (.01,.01,.015,1); N.put(p.inputs["Emission Color"], N.mix(cr.outputs["Value"], lin("#5BFFB0"), lin("#5FC8FF"))); N.put(p.inputs["Emission Strength"], N.m("MULTIPLY", ln, 3)); box((.74,.05,.46),DRK,loc=(1.5,-1.6,1.2),rot=(0,0,-.3),bevel=.015); box((.68,.02,.4),m,loc=(1.508,-1.57,1.2),rot=(0,0,-.3)); box((.08,.08,.2),DRK,loc=(1.5,-1.62,.93))
for q in range(3): tube([(-.1+.1*q,-.33,.2)]+[(-.1+.1*q-.35*u*(q+1)+.1*math.sin(u*6+q),-.4-1.1*u,.025+.12*math.exp(-u*9)) for u in np.linspace(.05,1,20)], .014, TL[(0,4,2)[q]])
WIN = flat("win","#6FA8FF",.5,0,0,2.4); box((1.1,.04,1.5),WIN,loc=(-1.75,-2.34,2.35)); [box((.05,.06,1.6),SHF,loc=(-1.75+q*.55,-2.31,2.35)) for q in (-1,0,1)]; [box((1.2,.06,.05),SHF,loc=(-1.75,-2.31,2.35+q*.75)) for q in (-1,0,1)]
cyl(.012,1.6,DRK,loc=(.15,.1,3.9)); shd = cyl(.3,.24,TL[0],r2=.07,loc=(.15,.1,3.0),smooth=True,caps=False); BLB = glow("bulb","#FFD9A0",40); bulb = ball((.07,.07,.09),BLB,loc=(.15,.1,2.93)); lampk = np.where(F < LAMP, 0, 1.0); lampk[LAMP+3:LAMP+6] = .1; lampk[LAMP+9:LAMP+11] = .3; bake(bulb,"color",np.stack([F*0+1,F*0+1,F*0+1,lampk],1))
sp = link(bpy.data.objects.new("lamp", bpy.data.lights.new("lamp","SPOT"))); sp.location = (.15,.25,2.9); sp.data.spot_size = 1.9; sp.data.spot_blend = .7; sp.data.color = lin("#FFCF94")[:3]; sp.data.shadow_soft_size = .14; bake(sp.data,"energy",lampk*330)
keyl = area((-1.6,2.6,2.3),(0,.2,1.1),1.1,1,"#FFE4C4"); bake(keyl.data,"energy",6+lampk*85); area((-2.6,-1.4,2.6),(0,0,1.2),1.1,75,"#6FA8FF"); area((2.3,-1.2,1.4),(0,0,1.1),.7,46,"#59E6C0"); area((.8,2.2,.5),(0,.1,1.2),.8,9,"#62E6FF")
# ---- cameras ----
def hd(f): return b.track["head"][min(max(f,0),END)]
shot("wake",0,80,lambda u,f:((.34-.22*u,1.62-.22*u,1.0+.04*u),(hd(f).x,hd(f).y+.08,hd(f).z+.14),-4+4*u,50),2.4)
shot("look",80,200,lambda u,f:((-.5+.25*u,2.75-.3*u,1.3),(0,.1,1.16),0,42),3.5)
shot("hand",200,312,lambda u,f:((.42-.18*u,1.42-.06*u,1.40),(.11,.3,1.30),2,44),2.4)
shot("stand",312,432,lambda u,f:((.75-.35*u,3.5,.72+.12*u),(0,.25,.82+.2*ease(u*2)),0,33),5)
shot("dance",432,560,lambda u,f:((-.35+.7*u,3.35-.35*u,1.02),(0,.3,1.02+.02*math.sin((f-435)/15*math.pi*2)),1.5*math.sin((f-435)/30*math.pi*2),33),5)
shot("seen",560,660,lambda u,f:((0,2.5-.4*ease(u*1.4),1.5),(0,.4,1.62),0,34),3)
shot("cook",660,END,lambda u,f:((.2-.18*u,2.5-.2*u,1.3),(0,.42,1.47),0,36),4)
if __name__ == "__main__": render(OUT, JOBS)
