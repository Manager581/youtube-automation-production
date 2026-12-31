"""plan.py: titles, captions and Instagram slots for the 20 reels; links the finished files into publish/files under their titles"""
import json, os, sys; from datetime import datetime, timedelta
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = f"{B}/publish"
R = [("01_speedboat","This boat never speeds up","The boat's speed never changes. Only the camera does. Which move feels fastest?","#Blender3D #Cinematography #CameraMovement #MadeWithCode"),
("02_heavyhit","How to make a hit feel heavy","One hammer, one hit, a few small tricks that add weight. Which one did the most?","#Animation #GameDev #Blender3D #MadeWithCode"),
("03_blocks","How small is this video's code","The code that makes this video, next to the video itself, counted in blocks.","#Coding #Blender3D #Python #MadeWithCode"),
("04_boatgame","A boat game in 7 layers","Start with a boat. Add one layer at a time. An animation styled like a game.","#GameDev #Blender3D #GameArt #MadeWithCode"),
("05_robotfight","Two robots fight, built in 5 stages","Skeleton, blocks, models, light, impact. Same fight every time.","#Animation #Robots #Blender3D #MadeWithCode"),
("06_lantern","Blender can't look real","A lantern in the snow, made in Blender with code. Does it pass?","#Blender3D #3DArt #Lighting #MadeWithCode"),
("07_watch","What's inside a watch","A watch comes apart, piece by piece.","#Watch #Blender3D #HowItWorks #MadeWithCode"),
("08_lighthouse","One lighthouse, 8 steps of light","Same lighthouse, eight lighting steps. Would you sail in this?","#Lighting #Blender3D #3DArt #MadeWithCode"),
("09_samurai","You asked AI for a samurai game","A hero, an enemy and a duel. An animation styled like a game. Would you play it?","#Samurai #GameArt #Blender3D #MadeWithCode"),
("10_neoncity","A neon city switches on","One street, one layer at a time.","#Cyberpunk #Blender3D #3DArt #MadeWithCode"),
("11_spaceshooter","You asked Claude for a space shooter","A ship, asteroids and a boss. An animation styled like a game. Would you play it?","#SpaceShooter #GameArt #Blender3D #MadeWithCode"),
("12_rally","A desert rally, made with code","Dunes, dust and one big jump. An animation styled like a game.","#Rally #GameArt #Blender3D #MadeWithCode"),
("13_fox","One fox, 10 animation styles","Same fox, ten looks. Which one is your favourite?","#Animation #ArtStyle #CharacterDesign #MadeWithCode"),
("14_keyhole","Through a keyhole, into a clock","One camera move, from the door to the gears.","#Cinematography #Blender3D #3DArt #MadeWithCode"),
("15_lines","Same scene in 10, 100 and 1,000 lines","What do more lines of code buy you? Look closely.","#Coding #Python #Blender3D #MadeWithCode"),
("16_fps","Same street, 2.5x faster","Five fixes, each one measured on one laptop. The second one did the most.","#GameDev #Optimization #Blender3D #MadeWithCode"),
("17_papercastle","A paper castle pops out of a book","Open the book. Mind the dragon.","#PaperArt #Blender3D #Animation #MadeWithCode"),
("18_robot","A robot wakes up","Did I cook?","#Robot #Blender3D #Animation #MadeWithCode"),
("19_storytelling","Storytelling in 4 steps","Someone wants something. Then what?","#Storytelling #Animation #Filmmaking #MadeWithCode"),
("20_hammer_feather","Hammer or feather, which lands first","Drop them in air, then without it.","#Physics #Gravity #Science #MadeWithCode")]
start = datetime(2026,12,31,12,30); os.makedirs(f"{P}/files", exist_ok=True); out = []
for i, (r, t, c, h) in enumerate(R):
    src, dst = f"{B}/{r}/{r}.mp4", f"{P}/files/{i+1:02d} {t}.mp4"
    if os.path.exists(dst) and not os.path.samefile(src, dst): os.remove(dst)
    if not os.path.exists(dst): os.link(src, dst)
    out.append(dict(n=i+1, reel=r, file=dst, title=t, caption=f"{c}\n\n{h}", ig=(start+timedelta(hours=3*i)).strftime("%Y-%m-%d %H:%M")))
json.dump(out, open(f"{P}/plan.json","w"), indent=1); print(*(f"{o['n']:2d} {o['ig']}  {o['title']}" for o in out), sep="\n")
