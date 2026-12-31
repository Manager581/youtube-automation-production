"""overview.py: one picture with a strong frame from each finished reel, numbered -> ALL_20.png"""
import os, subprocess, sys; K = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(K); sys.path.insert(0, K)
from PIL import Image, ImageDraw; import captions as C
AT = {"01":1.5,"02":.8,"03":1.6,"04":12,"05":.72,"06":1.5,"07":1.0,"08":1.0,"09":8.6,"10":14,"11":21.3,"12":11.2,"13":.6,"14":6.2,"15":.05,"16":10,"17":19,"18":23.5,"19":4.2,"20":1.5}
R = sorted(d for d in os.listdir(B) if d[:2].isdigit() and os.path.exists(f"{B}/{d}/{d}.mp4")); w, h, g, cap = 324, 576, 14, 0; S = Image.new("RGB", (10*(w+g)+g, 2*(h+g)+g), (16,18,26)); d = ImageDraw.Draw(S)
for r in R:
    i = int(r[:2])-1; raw = subprocess.run(["ffmpeg","-v","error","-ss",str(AT[r[:2]]),"-i",f"{B}/{r}/{r}.mp4","-frames:v","1","-vf",f"scale={w}:{h}","-pix_fmt","rgb24","-f","rawvideo","-"],capture_output=True).stdout; x, y = g+(i%10)*(w+g), g+(i//10)*(h+g); S.paste(Image.frombytes("RGB",(w,h),raw),(x,y)); d.rounded_rectangle((x+8,y+h-56,x+70,y+h-10),10,fill=(255,210,63)); d.text((x+39,y+h-33),str(i+1),font=C.font(34),fill=(16,18,26),anchor="mm")
S.save(f"{B}/ALL_20.png"); print(len(R), "reels", S.size)
