"""still.py REEL...: list every stretch of 6+ near-motionless frames in the finished files, measured inside the busiest quarter of the picture as well as overall"""
import subprocess, sys, os, numpy as np
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for r in sys.argv[1:]:
    raw = subprocess.run(["ffmpeg","-v","error","-i",f"{B}/{r}/{r}.mp4","-vf","scale=54:96","-pix_fmt","gray","-f","rawvideo","-"],capture_output=True).stdout; f = np.frombuffer(raw,np.uint8).reshape(-1,96,54).astype(float); D = np.abs(np.diff(f,axis=0)); d = D.mean((1,2)); loc = np.sort(D.reshape(len(D),-1),1)[:,-52:].mean(1); run = 0; out = []
    for i, x in enumerate(list(d)+[9]):
        if x < .25: run += 1
        else:
            if run >= 6: out.append(f"{(i-run)/30:.2f}-{i/30:.2f}s (busiest 1% changes by {loc[i-run:i].mean():.1f}/255)")
            run = 0
    print(r, out or "always moving")
