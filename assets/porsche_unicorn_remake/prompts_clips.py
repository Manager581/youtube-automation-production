# Motion prompts for the 911 Turbo remake clips. Each clip starts on its own still (image-to-video), so the approved look governs every frame.
# Same method as assets/gtr_remake/prompts_clips.py. The edit adds the speed ramps, turns and whips; the clips supply real camera travel and natural motion.
# The direction of travel follows the original's measured move in that shot (measured/camera.json), so the digital zoom has less to do.
RULES = ("One continuous photoreal shot, 9:16 vertical, 720p, 6 seconds, starting with the attached image as its exact first frame. Real footage from a car filmmaker with a mirrorless camera on a gimbal, natural speed, real physics, real weight. "
"No cuts, no text, no captions, no music, no new people or objects. The camera keeps the same tilt as the image. "
"The car is a real parked Porsche 911 Turbo in gloss jet black: its shape, wheels, crest, lamps and the plate text 911 TURBO never change, bend or melt. ")
MAN = "The man stays exactly the same person with the same face, beard, skin texture, cap and clothes, five fingers on each hand. "
TOY = "The pink unicorn is a stuffed fabric toy: it only moves the way the wind and gravity move a heavy plush toy, its face and stitched smile never move. "
CAR = " The car does not move."; WHEEL = " The car does not move, the wheel does not turn."
SEED = {"S17": "S17b", "S05": "S05b", "S08a": "S08a2"}      # shot -> still, where a later still replaced the first one
P = {
"S01w": "The camera flies low and fast straight toward the front wheel, like a drone rushing in, and ends very close with the wheel filling almost the whole width of the frame and its hub exactly in the centre. Leaves on the ground stream past underneath, the trees behind shift with real parallax." + WHEEL,
"S01c": "The camera creeps slowly closer to the hub of the front wheel, smooth and steady. The round rain beads sit still on the paint and on the tyre and only glint, no water runs, no streams, no lines and no streaks on the paint. Soft reflections of the trees slide over the black fender as the camera moves, a few leaves tremble on the ground." + WHEEL,      # second take: running water in take one looked like scratches in the paint
"S02": "The camera glides slowly forward at bumper height straight toward the plate. The headlights brighten to full beam and glow in the mist, fog drifts between the pines behind the car, a few leaves fall." + CAR,
"S03": "The camera slides slowly sideways to the right past the headlight, so that the trees behind move against the car. The headlight flares up bright, mist drifts through the gap between the trees, drops run down the hood." + CAR,
"S04": "The camera slides slowly sideways to the left, so that the trees behind move against the car. The headlight shines brightly, mist drifts, leaves fall and tumble over the ground." + CAR,
"S05": "The camera tracks slowly sideways to the right along the rear of the car at door height, the pine trunks behind move against the roof line. The red tail light strip glows brighter, mist drifts between the trees." + WHEEL,
"S06": "The camera tracks slowly sideways to the left along the front fender. Drops run down the windscreen and over the fender, reflections of the trees glide over the black paint, the branches behind move in the wind." + WHEEL,
"S07": "The camera glides slowly forward at plate height straight toward the tail. The red light strip comes on bright, thin pale exhaust vapour drifts from both oval tailpipes, fog rolls over the meadow behind." + CAR,
"S08a": "The camera glides forward and to the right toward the rear wheel, the pine trunks behind move against the roof. The red light strip glows, the branches sway in the wind, mist drifts." + WHEEL,
"S08b": "The camera creeps slowly closer to the hub of the rear wheel. Water drops fall from the wheel arch and run down the tyre and the red caliper, reflections of the trees slide over the fender." + WHEEL,
"S09a": "The camera sinks slowly forward toward the nose of the car. Both headlights brighten, mist drifts through the trees in the upper left, leaves tumble over the ground, drops run over the hood." + CAR,
"S09b": "Macro shot. The camera glides very slowly closer to the gold crest. Rain beads tremble in the wind, some join and run across the black hood, the reflection of the trees glides over the paint, a soft glint of light travels over the crest. The crest and the plate stay exactly as they are.",
"S10": "The camera pulls slowly back and up from the rear of the car. The red light strip glows brightly, thin pale exhaust vapour streams from both oval tailpipes, mist drifts, leaves tumble over the track." + CAR,
"S11": MAN + "The camera glides slowly forward and a little to the right, so the hills and clouds shift behind the car. The man on the hood gives a small nod, tips the brim of his cap with his raised hand and his half smile grows a little while he looks into the lens. The edge of his leather jacket and the dry grass move in the wind, clouds drift. He stays seated. The car does not move.",
"S12": TOY + "The camera glides slowly closer to the unicorn sitting in the open car window. The wind blows through its pink mane and the ribbon, its body sways a little with the gusts, the dry grass on the slope bends, clouds drift and warm sunlight flickers over the car." + WHEEL,
"S13a": "The camera glides slowly sideways along the front of the car and a little closer to the front wheel, the tree and the hills behind move against the hood. The headlight glows, dry grass moves in the wind, clouds drift." + WHEEL,
"S13b": "The camera sinks slowly and glides to the left around the nose of the car, so that the hills and the road move against it. The headlights glow, clouds drift, their shadows travel over the road, the dry grass bends in the wind." + WHEEL,
"S14": "The camera pulls slowly back from the rear wheel. The red tail light glows brightly, the bushes and the dry grass move in the wind, cloud reflections glide over the black fender." + WHEEL,
"S15": "The camera pulls slowly straight back and a little upward, away from the front of the car. Both doors stay open and do not move. Everything on the car keeps its size and its place, the hood stays plain glossy black around its small badge. The headlights glow brightly, clouds drift, their reflections glide over the hood, the dry grass bends in the wind." + CAR,      # second take: naming the crest as the camera's start made it swell to a giant sticker
"S16": "The camera pushes steadily forward and down toward the rear bumper of the car. Each side of the bumper has one single oval tailpipe, and it stays one single oval tailpipe. Thin pale exhaust vapour drifts from it, the red light strip glows brightly, clouds drift and are mirrored in the rear window." + CAR,      # second take: the oval tailpipe split into two round ones
"S17": MAN + TOY + "The camera pushes slowly and steadily straight forward toward the car. The man looks into the lens the whole time and keeps his cap on without touching it. His smile grows a little, he nods once and his arm pulls the unicorn gently closer to him. The wind moves the unicorn's mane and the ribbon, ripples run over the puddle in front, grey clouds drift. He stays seated." + CAR,
}
if __name__ == "__main__":
    import sys, os, subprocess
    if len(sys.argv) > 1: print(RULES + P[sys.argv[1]]); sys.exit()
    here = os.path.dirname(os.path.abspath(__file__)); os.makedirs(here + "/seeds", exist_ok=True)
    open(here + "/motionlist.txt", "w").write("RULES FOR EVERY CLIP\n" + RULES + "\n\nMOTION PER IMAGE\n" + "\n\n".join(f"{k}: {v}" for k, v in P.items() if k != "S11") + "\n")
    for k in P:
        s = f"{here}/stills/{SEED.get(k, k)}.png"; d = f"{here}/seeds/{k}.jpg"
        if os.path.exists(s) and (not os.path.exists(d) or os.path.getmtime(d) < os.path.getmtime(s)): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", s, "-q:v", "1", "-pix_fmt", "yuvj444p", d], check=True)
        elif not os.path.exists(s): print("missing still", s)
    print(len(P), {f: os.path.getsize(f"{here}/seeds/{f}") // 1024 for f in sorted(os.listdir(here + "/seeds"))})
