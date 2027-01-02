// trace.metal: camera, sun, sky and shadows. Shared by both halves of the picture; knows nothing about cobblestones.
struct Slice{float tx,ox,oy;int n,wrap,top;float zmax,pad;};                    // one height map: mm per texel, corner, size
struct Frame{float4 a,b,pan;float4 sun,sunC,sky0,sky1;float2 slider,res;uint2 off;uint s0,ns;int nCode,mode;float fov,lens,expo,zref,haze,pad;};
constant float2 HOME=float2(766.8,1597.8);                                         // dive spot on the scan, mm
constexpr sampler li(coord::pixel,address::clamp_to_edge,filter::linear);
// ---------- baking the code side into height maps ----------
kernel void bake(texture2d<float,access::write> H[[texture(0)]],texture2d<float,access::write> C_[[texture(1)]],texture2d<float,access::write> T[[texture(2)]],constant Slice&s[[buffer(0)]],constant uint2&off[[buffer(1)]],uint2 g[[thread_position_in_grid]]){
 uint2 i=g+off;if(any(i>=uint(s.n)))return;V p=HOME+V(s.ox,s.oy)+V(i)*s.tx;Su m=street(p,s.tx*1.15);C c=m.c;float r=m.r,t=m.t;
 for(int k=0;k<3;k++){Su q=street(p+s.tx*(k==0?V(.37,.12):k==1?V(-.12,.37):V(-.25,-.37)),s.tx*1.15);c+=q.c;r+=q.r;t+=q.t;}
 H.write(float4(m.h),i);C_.write(float4(sqrt(saturate(c*.25)),r*.25),i);T.write(float4(t*.25),i);}
kernel void max0(texture2d<float> H[[texture(0)]],texture2d<float,access::write> M[[texture(1)]],constant Slice&s[[buffer(0)]],uint2 g[[thread_position_in_grid]]){
 uint2 a=s.wrap?(g+1)&uint(s.n-1):min(g+1,uint(s.n-1));M.write(float4(max(max(H.read(g).x,H.read(uint2(a.x,g.y)).x),max(H.read(uint2(g.x,a.y)).x,H.read(a).x))),g);}
kernel void maxn(texture2d<float> A[[texture(0)]],texture2d<float,access::write> M[[texture(1)]],uint2 g[[thread_position_in_grid]]){
 uint2 a=g*2;M.write(float4(max(max(A.read(a).x,A.read(a+uint2(1,0)).x),max(A.read(a+uint2(0,1)).x,A.read(a+1).x))),g);}
kernel void zmax(texture2d<float> A[[texture(0)]],device float*o[[buffer(0)]],uint2 g[[thread_position_in_grid]]){o[g.y*A.get_width()+g.x]=A.read(g).x;}
// ---------- rays ----------
typedef array<texture2d<float>,10> TA;
float hread(texture2d<float> H,constant Slice&s,int2 i){i=s.wrap?i&(s.n-1):clamp(i,0,s.n-1);return H.read(uint2(i)).x;}
float bil(texture2d<float> H,constant Slice&s,V q){V i=floor(q),f=q-i;int2 a=int2(i);return mix(mix(hread(H,s,a),hread(H,s,a+int2(1,0)),f.x),mix(hread(H,s,a+int2(0,1)),hread(H,s,a+1),f.x),f.y);}
float4 bil4(texture2d<float> T,constant Slice&s,V q){V i=floor(q),f=q-i;int2 a=int2(i),b=a+1;if(s.wrap){a&=s.n-1;b&=s.n-1;}else{a=clamp(a,0,s.n-1);b=clamp(b,0,s.n-1);}
 return mix(mix(T.read(uint2(a)),T.read(uint2(b.x,a.y)),f.x),mix(T.read(uint2(a.x,b.y)),T.read(uint2(b)),f.x),f.y);}
// walks a pyramid of maxima; returns distance, -1 = escaped upward, -2 = left this map (t says where)
float march(texture2d<float> H,texture2d<float> M,constant Slice&s,float3 o,float3 d,thread float&t,int m){
 V q0=(V(o.x,-o.y)-V(s.ox,s.oy))/s.tx,dq=V(d.x,-d.y)/s.tx;dq=select(dq,V(1e-7),abs(dq)<1e-7);V inv=1/dq;float eps=2e-3/max(abs(dq.x),abs(dq.y));
 if(o.z+d.z*t>s.zmax){if(d.z>=0)return -1;t=max(t,(s.zmax-o.z)/d.z);}
 for(int i=0;i<420;i++){V q=q0+dq*t;float z=o.z+d.z*t;if(d.z>0&&z>s.zmax)return -1;
  if(!s.wrap&&(any(q<1)||any(q>float(s.n-2))))return -2;
  float cs=float(1<<m);V c=floor(q/cs),te2=((c+step(0,dq))*cs-q0)*inv;float te=max(min(te2.x,te2.y),t)+eps;int2 ci=int2(c);if(s.wrap)ci&=(s.n>>m)-1;
  float hm=M.read(uint2(ci),m).x,ze=o.z+d.z*te;
  if(min(z,ze)>hm){t=te;m=min(m+1,s.top);continue;}
  if(m>0){if(z>hm&&d.z<0)t=max(t,(hm-o.z)/d.z);m--;continue;}
  float h00=hread(H,s,int2(c)),h10=hread(H,s,int2(c)+int2(1,0)),h01=hread(H,s,int2(c)+int2(0,1)),h11=hread(H,s,int2(c)+1);
  V f=q-c,g=q0+dq*te-c;float f0=z-mix(mix(h00,h10,f.x),mix(h01,h11,f.x),f.y),f1=ze-mix(mix(h00,h10,g.x),mix(h01,h11,g.x),g.y);
  if(f0<=0)return t;
  if(f1<=0){float a=t,b=te;for(int k=0;k<4;k++){float x=mix(a,b,clamp(f0/(f0-f1),.05,.95));V u=q0+dq*x-c;float fx=o.z+d.z*x-mix(mix(h00,h10,u.x),mix(h01,h11,u.x),u.y);if(fx>0){a=x;f0=fx;}else{b=x;f1=fx;}}return mix(a,b,f0/(f0-f1));}
  t=te;m=min(m+1,s.top);}
 return -1;}
// follows a ray from map to map (coarser ones reach further)
float cast(TA H,TA M,constant Slice*L,thread int&k,int last,float3 o,float3 d,float t,int m){for(;;){float r=march(H[k],M[k],L[k],o,d,t,m);if(r!=-2)return r;if(k>=last)return -1;k++;}}
float3 sky(float3 d,constant Frame&F){float u=saturate(d.z);float3 c=mix(F.sky1.xyz,F.sky0.xyz,pow(u,.45));float g=max(dot(d,F.sun.xyz),0.);return c+F.sunC.xyz*(.05*pow(g,5.)+.10*pow(g,40.));}
float3 grad(texture2d<float> H,constant Slice&s,V q){float x=bil(H,s,q+V(.8,0))-bil(H,s,q-V(.8,0)),y=bil(H,s,q+V(0,.8))-bil(H,s,q-V(0,.8));return normalize(float3(-x,y,1.6*s.tx));}
V r2(uint i,uint3 h,uint k){return fract(V(h.xy>>8)/16777216.+V(h.z>>12&255,h.z>>20)*.00390625*float(k)+float(i)*(k&1?V(.7548776662,.5698402910):V(.5698402910,.7548776662))*(1.+0*float(k))+V(.5,.25)*float(k));}
float3 hemi(float3 n,V u){float a=u.x*6.2831853,r=sqrt(u.y);float3 t=normalize(abs(n.z)<.9?cross(n,float3(0,0,1)):cross(n,float3(1,0,0))),b=cross(n,t);return normalize(t*(r*cos(a))+b*(r*sin(a))+n*sqrt(max(0.,1-u.y)));}
struct Mat{float3 a,n;float r,t;};
Mat look(TA H,TA C_,TA N,constant Slice*L,int k,bool code,float3 P){V q=(V(P.x,-P.y)-V(L[k].ox,L[k].oy))/L[k].tx;float4 c=bil4(C_[k],L[k],q);Mat m;m.a=c.xyz*c.xyz;m.r=c.w;m.t=0;
 if(code){m.n=grad(H[k],L[k],q);m.t=bil4(N[k],L[k],q).x;}else{float2 x=bil4(N[k],L[k],q).xy*2-1;m.n=normalize(float3(x,sqrt(max(.02,1-dot(x,x)))));}return m;}
float ggx(float3 n,float3 v,float3 l,float r){float3 h=normalize(v+l);float a=max(r*r,.03),nh=saturate(dot(n,h)),nl=saturate(dot(n,l)),nv=saturate(dot(n,v))+1e-3,vh=saturate(dot(v,h)),q=nh*nh*(a*a-1)+1,D=a*a/(3.14159*q*q),k=a*.5,G=1/((nl*(1-k)+k)*(nv*(1-k)+k)*4);return D*G*(.04+.96*pow(1-vh,5.))*nl*3.14159;}
kernel void trace(TA H[[texture(0)]],TA M[[texture(10)]],TA C_[[texture(20)]],TA N[[texture(30)]],device float4*acc[[buffer(0)]],constant Frame&F[[buffer(1)]],constant Slice*L[[buffer(2)]],uint2 g[[thread_position_in_grid]]){
 uint2 px=g+F.off;if(px.x>=uint(F.res.x)||px.y>=uint(F.res.y))return;uint3 hh=hs(uint3(px,77));float4 sum=0;float th=tan(F.fov*.5);
 for(uint i=F.s0;i<F.s0+F.ns;i++){
  V u0=r2(i,hh,0),u1=r2(i,hh,1),u2=r2(i,hh,2),u3=r2(i,hh,3),u4=r2(i,hh,4),u5=r2(i,hh,5);
  float4 cm=mix(F.a,F.b,u1.x);V T=mix(F.pan.xy,F.pan.zw,u1.x),sp=V(px)+u0;float w=exp2(cm.x),D=w*.5/th,cy=cos(cm.y),sy=sin(cm.y),cp=cos(cm.z),spp=sin(cm.z);
  float3 fw(sy*cp,cy*cp,-spp),rt(cy,-sy,0),up=cross(rt,fw),tg(T.x,-T.y,cm.w),o=tg-fw*D;V n2=(sp/F.res*2-1)*V(1,-F.res.y/F.res.x)*th;float3 d=fw+rt*n2.x+up*n2.y;
  if(F.lens>0){float a=u5.x*6.2831853,r=sqrt(u5.y)*F.lens*w;float3 f=o+d*D;o+=(rt*cos(a)+up*sin(a))*r;d=f-o;}d=normalize(d);
  bool code=F.mode==1||(F.mode!=2&&sp.x>mix(F.slider.x,F.slider.y,u1.x));
  float tg0=max((cm.w-o.z)/min(d.z,-1e-3),0.),fp=tg0*2*th/F.res.x;V gp=V(o.x,-o.y)+V(d.x,-d.y)*tg0;
  int k,last;if(code){last=F.nCode-1;k=clamp(int(floor(log2(.55*fp/L[0].tx)+u1.y)),0,last);while(k<last){float half_=L[k].tx*L[k].n*.5;V c=abs(gp-V(L[k].ox,L[k].oy)-half_);if(max(c.x,c.y)<half_*.94)break;k++;}}
  else{last=F.nCode+5;k=F.nCode+clamp(int(floor(log2(.55*fp/L[F.nCode].tx)+u1.y)),0,5);}
  float t=cast(H,M,L,k,last,o,d,0,3);float3 Lo;
  if(t<0)Lo=sky(d,F);else{
   float3 P=o+d*t;Mat m=look(H,C_,N,L,k,code,P);float3 n=m.n;if(dot(n,-d)<.02)n=normalize(n-d*(dot(n,d)+.03));float e=L[k].tx*.35+1e-4;
   if(F.mode==3)Lo=m.a;else if(F.mode==4)Lo=n*.5+.5;else{
   float a=u2.x*6.2831853,r=sqrt(u2.y)*F.sun.w;float3 s=F.sun.xyz,sx=normalize(cross(s,float3(0,0,1))),l=normalize(s+(sx*cos(a)+cross(sx,s)*sin(a))*r);float nl=dot(n,l);int q;Lo=0;
   if(nl>0){q=k;if(cast(H,M,L,q,last,P+n*e+float3(0,0,e),l,0,0)<0)Lo+=F.sunC.xyz*(m.a*nl+ggx(n,-d,l,m.r));}
   if(m.t>0){q=k;float3 P2=P-n*m.t*.3+l*m.t*1.9;if(cast(H,M,L,q,last,P2,l,0,0)<0)Lo+=F.sunC.xyz*pow(m.a,.55)*.30*(.45+.55*saturate(.5-.5*nl));}
   float3 b=hemi(n,u3);q=k;float tb=cast(H,M,L,q,last,P+n*e+float3(0,0,e),b,0,0);
   if(tb<0)Lo+=m.a*sky(b,F);else{float3 Q=P+n*e+b*tb;Mat m2=look(H,C_,N,L,q,code,Q);float n2l=dot(m2.n,s);float3 L2=m2.a*mix(F.sky1.xyz,F.sky0.xyz,.6)*.45;int q2=q;
    if(n2l>0&&cast(H,M,L,q2,last,Q+m2.n*e+float3(0,0,e),s,0,0)<0)L2+=m2.a*n2l*F.sunC.xyz;Lo+=m.a*L2;}
   float3 rf=reflect(d,n);if(rf.z>0)Lo+=sky(rf,F)*(.04+.5*pow(1-saturate(dot(n,-d)),5.))*(1-m.r)*(1-m.r)*.8;
   Lo=mix(Lo,F.sky1.xyz*1.05,1-exp(-t*F.haze));}}
  sum+=float4(min(Lo,12),1);}
 acc[px.y*uint(F.res.x)+px.x]+=sum;}
// ---------- picture ----------
float3 film(float3 x){x=max(x,0);return saturate((x*(2.43*x+.03))/(x*(2.35*x+.62)+.14));}
kernel void develop(device float4*acc[[buffer(0)]],device ushort*out[[buffer(1)]],constant Frame&F[[buffer(2)]],uint2 g[[thread_position_in_grid]]){uint i=g.y*uint(F.res.x)+g.x;float3 c=acc[i].xyz/max(acc[i].w,1.)*F.expo;
 if(F.mode<3){c=film(c*.72);}c=pow(saturate(c),1/2.2);for(int k=0;k<3;k++)out[i*3+k]=ushort(c[k]*65535+.5);}
