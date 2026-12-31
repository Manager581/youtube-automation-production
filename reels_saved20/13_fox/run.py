"""one walk, ten looks. 27 frames per walk cycle, 54 frames (4 beats) per look"""
HOOK, SEG = 81, 54; GRID = HOOK+10*SEG; END = GRID+108; CYC = 27
NAMES = ["Clay","Anime","Pixel art","Flat vector","Comic book","Movie 3D","Low poly","Watercolor","Bricks","Neon"]
HK = [5,1,0,7,8,4]                                   # looks flashed in the opening, 13.5 frames each
def style(f): return HK[min(5, int(f/13.5))] if f < HOOK else min(9, (f-HOOK)//SEG)
MODE = [0,1,1,1,1,0,0,2,2,2]                         # 0 lit, 1 toon, 2 flat
HOLD = [3,2,3,1,2,1,1,3,3,1]                         # stop-motion looks move on twos and threes
def held(f): s = style(f); a = HOOK+s*SEG if f >= HOOK else 0; return a+(f-a)//HOLD[s]*HOLD[s] if f >= HOOK else f
