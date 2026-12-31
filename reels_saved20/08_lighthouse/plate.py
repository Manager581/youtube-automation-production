from wipes import make
from PIL import Image
N, SEG, _plate = make([(0,75,8),(75,150,0)]+[(150+75*i, 225+75*i, i+1) for i in range(7)]+[(675,870,8)], hard=(1,))
# slow push toward the tower through the dark steps, easing back out as the light arrives; the jump at 75 lands on the hard cut
Z = [(0,1.0),(74.99,1.07),(75,1.0),(150,1.06),(300,1.27),(450,1.13),(675,1.0),(870,1.10)]
def zoom(f):
    i = max(k for k in range(len(Z)-1) if Z[k][0] <= f); (a, p), (b, q) = Z[i], Z[i+1]
    def slope(k):   # smooth joins (Hermite), flat at the ends and at the cut
        if k in (0, 1, 2, len(Z)-1): return (Z[1][1]-1)/75 if k < 2 else (Z[3][1]-1)/75 if k == 2 else 0
        return (Z[k+1][1]-Z[k-1][1])/(Z[k+1][0]-Z[k-1][0])
    h = b-a; u = (f-a)/h; return (2*u**3-3*u*u+1)*p+(u**3-2*u*u+u)*h*slope(i)+(-2*u**3+3*u*u)*q+(u**3-u*u)*h*slope(i+1)
def lift(f): e = lambda u: (lambda v: v*v*(3-2*v))(min(1,max(0,u))); return .62*e((f-160)/16)*(1-e((f-284)/16))   # the two darkest steps, brightened for phone screens
def plate(reel, f):
    im = _plate(reel, f).convert("RGB"); g = 1+lift(f); im = im.point(lambda v: int(min(255, v*g+.5))) if g > 1.004 else im; z = zoom(f); w, h = 1080/z, 1920/z; x, y = 545*(1-1/z), 1060*(1-1/z)
    return im.resize((1080,1920), Image.LANCZOS, box=(x, y, min(1080,x+w), min(1920,y+h))) if z > 1.0005 else im
