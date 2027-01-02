// A cobbled street as a function of position. No pictures inside.
// One character = one number: 86 stones (place, outline, tilt, colour), the bed between them, weeds, pebbles, straws, leaves.
constant char S[]="nW(oi_Q#=(,4#I'_+t>|S~h{zr}Z~Bz+g#ULLYYVVVWRRS2w)7e`:$(.#F$`#x7~M|czxy~c|Iw2f'O#KH`db^TSRQQQ&s)'bX'($?#W,n>}T{k~}v}^~C})h%Q#;$GPV][YSRRRRR=O)F_]0##1#I$b&y:|O~dvwlyU~@o/]&G#GGH_XUUUULLLH:)Od]O#<+'+#A&X)p7}L~`wsp~`}Hu3d'RNJXUQTSSQRRbw)asW-%%=#Y*s;{M~`yrx{b~Ex+e'R#@#`QK_[WPPPKIHTq)tpY*$(<#U(o9{M{a~qurY~Hr8g&R#=$GPV]]YRRQRRRy8*HPRD#2-#=$Q%g,{A~W}jr~h}Sv?p+Z$VQUWXW^^^QRT|Y1]kTO$=)+.#C%_.r@wR~bruqzW~=u)c#UNH^[VUSSLMMnu21~YO%=&./#F%f6lHlZhlpx~~hxIt+c#RPNa]VTUVGHG-/1/rDY#H&7-'2#X&|7~DkUkcksl~Sz.k#VRHYWSPSSF?;O(1k]NK#7*#,#H%c)|=~Qzhx|w~^~At,`(UNU_[WSSSNOP9t1[gH=9+=#X(w:xKq]{n~}w~Vy:j,X-H#DGv`_YTSSHGGED2&bMg%S.@+.+#D%b)~=}Rzfxzw|[~?z#KMVec]TSRRTT]T2)~Kj#X,G,51#;$h6hGdXVihp~}|~S{%USNYWTQQSJE@1J8}_dR#;&-6#H%^.p:~Q}i}~uz`zJy5j%TRT`]XVTSMLJmh:'cac#M&<3*=$R#i1uE}Z~o{yg~Q{=w(TRQ_^ZYXWPON'i9W_WD#0)#;&S&m4}I~_}ty~dzLz4o%Y&VTFXXURSSKKJO29hTV8#%0#D(Y,o:~Q}h|{q|Y~Cy.e$N&RPOb`[TTUONNYQ:UZ^O(>4*8#K,`1tGx^|s~|m~V{@y+f#Pb^TUS[Z[EEE<[:NcYR#?)*,#=&S'l4|H~]zpr~b}Ix2g(RLIXUQTSSSSTdJ:^SU8#'.#C#Y#q2}J~b{wr}^~G|0g(P$[BMZWRMNNKMNFX:zUU9$&/#F%_(u:~R|i|}t~[|E{-h#P%USIda]SRQNMLxv;3[QP$=()+%D#](t=vP~duwr|Y~By*f#dKK_[WSSUNML*IBtpZB(/+#8#S%p7{J~]ypz{e~J{/i%U#bQO[XUPPPTRQW_CJ^W(*'B#Y/lAwU~k}}v~]wGx1d.N,<#EN[a_[TRQLNMe%CJeX<$(.#G%b&z;~Q~fzz{~`}Ex,g#Q'bRVZWSVVVNNNo`CW`W9#$&#>%W$p6{K}b~rqvW~A{+f&O#^=HZZWPPOKMNzjCthZe(O-;)%*#B'Z,t@tS}j~{t~X~<x#_dMXUPTQPNRU74CsvX-#$9#W't9~L|`xqk~[~?{#h'S&@$[MR][XSSSPPOD9C|lXC#0%#8$S%o4~H{]yqu~e}J}/l&W$VNR_[WOOQTRPNhE.V^O%6&#0$E$]*q;~Qvjy~p}Z{Ey0h#UJPYXUONL9<?FLM.XdG&.)$6#K&b)wA|[}t~}l~VyAx+a#dNSa^YSXZNOO}YLB`S6##,%F(a*|=~Qzh}{u}Z~Av,a&K#`LB[VQURPMOQY)Lu_[9'&1#H#`'v<zRyh~xr~[yEz-f&O#UTEWXURRSKJJ.1M:zW,%$@#a/t@~R|evwz~_}?v'c(P%>#`PJ_[WPPPKJId=MAhU/&#9)S.nBoVniy|~~e}I~,l%V%B#GPU[[XTSSQQP;:MQqU9+'.#K$i/~B|V{j|}x~Z~<u%a$L#]QVZZWTTTPPPqOMN}V*)#F$g0wB~S{e|uxzZ~;o-`&M$;#_OJ`[WPQRJIHO4MVVG#'$C'_2uDsV|h~wp~W{<l/X*F#4%UR[XXUQRSWVV#GUWcaa#L&;3*>$R#j3tF{[~pxye~P{;u&TRQ_^ZYYWPONcrV)V_[$C)+)#;$P&g/zF~`~vw~c|Lx7s#YDT^^YONMJJJlDU1VQ5&&3#J&b-wCxW~n~~s|[xEr/_'J#[S_XUPHGDVWYv-V/RU8#(/#D#Z#r4|L~d~xr}]~F|0g(O$ZALYWRMMNKLMAGV?XX6$#-%C'Z$q9xP{g~yq~Z{Cy.e%M#fMXZZXSSSLLKQgVS]X=&()%=#T*k2}G~[xpq~b{Kx5g*R#SIHXVRQPPQQQ89ViZZ;#),#@$U.h2zG{^~jou]~Iy4f.P(UWNWWVXXWPPP.KVXYR<#15%E#^(t>vQ~fvzs}Z~Bz*f$O$eKH_[WRSTLKIINVHRN:'(2#I%a&x;xP~eyyqzY~Bx-d'N#ZR;ca^JKKQNMZmWNPUY%?#(+#B$Y'p6~Q}k~~socwM}7s#TRKc_ZIIINMLgx^h^Pe$Q0<6&4#I/`.xAvR|i~}v|Y~>y#RYGTTQSRQ?AB?B^shQ1#%5#Q'm6yG~[}n~}p~Ty:j+V(D#UR7^]WVUT?BCr,_<dV,#%9#R-h=vO~c|vvx^~F{1h)R)@#QSJ^ZVZZYKJKHr_aU[J'3+#9'L#b1rE{_{v~~l{VqCr.b#PVR_]YQPPWWW,O_2VP4'&7'N#e*y>~Q|buqf{R~;m0Y,G#N`Ic`ZPQQR[b~$^9lD;&*+&N#u2~C}Tyfwwy~]~7p%_'M#[TY[VRTSTTQNS<`wq[A$0-#>%W*r9~L{awtv}d~Iz1h+T#NTYZWSSQRIJK5Wa7WQQ$=+)0%E#]%t7}M{b~uu~`zHu2g#UKW^[WZXWJMM^vaCVRD#1*%<$Q#h/xD|W~eoub}M~7l.W*M`Jc`ZPQQRZ`|vh2feM#7&-8#K)a-t?~Uzkz~ozYyEt2b$TQRa^YXVUKIG+lh%bY*##8$P%h7sKx`~t|{f~Nz8g0S(?%TGEYZXSRQKLMTQiQhXS#?'-2%I#c&{9wMv_~qs}a~E{-i#ZKSZZWVVUSSSJEghdSD+0+%:%U#o4yG|[zo~~uz[lId2V#SV?gc]TSQPQQ?hhb`X>'-2#G&`'x<zP~g~z}~e}Ly5i$S#FNU_YWWUTUTSrrhb_[8&%0$G#`'v={Syi~xq~ZyCy,e%N#UTEWXURRSKJIgrhQdRU$B*/1#F$a*y=tNl_|s~~i~Nw6i#UKiVVSTSSYXW5ci7VX<%#%#9&P#h)~B~Zyrur^~J}3o#T#V;Jca]QPOMQR_'iBNZA(*0'C%W#l)~B|[~ru|d~O|;o+X#eSP`]WQRRNOO5Or^c`Z#D'53&A#W(m3~Hz_zuv{`}J~4q#PJF^]W^[ZQRSJLqsZUO$:'*5#K'b,y@~T{j|~w|`|Gw1f#EGW_ZXVTSOPQk+rEcXN#:(&+#A%X)q8~L~`wto~^|Ev.c%RMHXUQTTTSSS}[r)TU8#%0#D(Y,p;~P}g|zq{Y~Cy.f#N%RPOb`[TTUONN+xrrZ_N(=2(9#M,a2uIx_~v~}l~U~?y*e#Pa]TUS[Z[EED?|rffZ=#)+%C#_*s>zR~hz}w~[|Bz)i%R$GVQ_]WSTUQSTu*s=UU;#',#C$[&s7~M|e|{w~_|G{0k#S$USIda[SRQNMLSas[VV;#',#C$[&s7~M|e|{v~_|G{0k$S%TSIda[TRRNML^^s;kPH$6$#)'E*e7xJy]pl~|p}P~2o#[$FKIYXTQRQTSSm@{dt[@#/,#>&Y+r;~M{awsv~d{Ix2f*T#NSYZWSSRSJKK%+{K[WO%8&%1%J#c(z<zR}j~|v~]wFx.f#BLRca^ONLZ^_`{{dlU$*#F$a6i@~T~h~z{~a|Dn2[)I$5#XMXXWT`][HKMJc|%PW+##6%K+a-vDz]~tz|h~Q~;s+Z&B&DVSddaPQQLNPT>|%jW%##B$d0xDlP~drkVov~c|Aj1Q3;.ESJa^WOIE[[].{{x_TQ&>-.:(P#h*}>|R~g~zu~_~Fv0f#IP]a^ZYXWOOPBj|XSXU#>((.#B&W'n4~L~e{ys~_|Hy4m$ENa`_Z]ZYQPOx8}@W_[#D)+(#:$P&g.zF~_~ux~d|Mx8s#YDT^^YONMJJJ:Q}-SSV)?'+)'@#W$o2~Hx`wtn~^|G~/l#HAVd`ZVUWLLK";
constant char B[]="<4/)-1;BHRRSPHC>:424ADJTWVRMJIG@77DEGTVTSOMLJFCAE<:QXTTNRRMEEDD<;OY[TR[ZVMKKICCPU]OO`][WTWPGGOOXOQWYX[acVLGJLW[VUTTV_^TKGLNSXVLKMMKJKIHNMILODAGF@=GRQOIACH=2AB:49HQOGFFG=1;60/4BKIADDD>3.%%)0<EF>BEBPJPUTTWZTPHFNPSMNTUPTWTSLJRSNLNPTPOQPQPNONJHJEGHFHIKLJNOKGEEMMJLJHGGJLJJHKRROMJHIKKJMMJMRUSGCHLPMHKMLIHKQIDGNNFFFHLLEKOLHHKD@DGIKKKROMNMKB?DJKMNRURMNOJA@FEEHOQQRPMI>>@>JEHOQQQOLI@BDALHLSTUTSLMGHJH";
constant char Wd[]="1gZgw{y?7u;&dmpM+XqjqvRCd`]78cx+6kcwWl/a/yGL`^WP3_,Q=)]p?d#QVMH7P39SZO}X8/M1DHpF0(R1Eip6[?{PR(?%X5(>fk%F<*1wM<Wd?2;";
constant char Pb[]="NRUF(XUQPL1,rsogON4.AYONWQ20#rrqYJ20-FHHTM-+PIHFWK21Kkf]VQ1.FjaTKR7,ZffbHS/-#gfbPU/,jlaYUU/,-ggeM[5/5ffeO^52PYWRLG61Kb[SMU2.FTME^O0/#^[XYN))#pplRV,+#gaTLN.(eUROHE+)PbYIWR.-#iaUTQ,,#mheST,,#pokFL,,#?=;HN.-#OOKjKOG#_PI7RK9#HJI>T@1Kg`VvN@?#b_X]P74-[XRJ=5/#rrnG3;1MbSJL5<1MOH@.V11#HII$VB4K[UNOq1/#WXUPz0/#TH:Ow//#PRNoR4/7e`^dK2-#`[T@&-,#db[D&.-#XZZ";
constant char Sw[]="H6J;NC3W8T>S8T:U<WxRzQ}SS]U[X]aPdRhQ";
constant char Lf[]="P_SW6NfO_1LfJa7NfRc/";
typedef float2 V;typedef float3 C;
struct Su{float h;C c;float r,t;};                       // height mm, colour, roughness, how deep light sinks in (mm)
float dg(constant char*s,int i){int c=s[i]-35;return float(c>57?c-1:c)/90;}
float dd(constant char*s,int i){return (dg(s,i)*91+dg(s,i+1))*90/8280;}
V dv(constant char*s,int i){return V(dg(s,i),dg(s,i+1));}
C dc(constant char*s,int i){return C(dg(s,i),dg(s,i+1),dg(s,i+2));}
C lin(C c){return pow(max(c,0),2.2);}
V rot(V p,float a){float c=cos(a),s=sin(a);return V(c*p.x+s*p.y,c*p.y-s*p.x);}
uint3 hs(uint3 v){v=v*1664525u+1013904223u;v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;v^=v>>16u;v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;return v;}
C rnd(V c,uint s){return C(hs(uint3(uint2(int2(c)),s))>>8)/16777216;}
float gr(V i,V f,V o,uint s){return dot(rnd(i+o,s).xy*2-1,f-o);}
float nz(V p,uint s){V i=floor(p),f=p-i,u=f*f*f*(f*(f*6-15)+10);return 1.5*mix(mix(gr(i,f,V(0),s),gr(i,f,V(1,0),s),u.x),mix(gr(i,f,V(0,1),s),gr(i,f,V(1),s),u.x),u.y);}
float vis(float w,float px){return smoothstep(1.2,3.,w/px);}   // how much of a detail of size w survives when a pixel covers px
float fb(V p,float w,float g,int n,uint s,float px){float a=1,v=0;for(;n-->0;){float k=vis(w,px);if(k<=0)break;v+=a*k*nz(p/w,s++);a*=g;w*=.49;p=V(.8*p.x-.6*p.y,.6*p.x+.8*p.y);}return v;}
float smin(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
// nearest stone: distance to its outline (negative inside), number, offset from its middle, which copy of the tile
struct St{float d;int i;V o,k;};
St stone(V p){St r={99,0,0,0};
 for(int i=0;i<86;i++){constant char*s=S+i*46;V b=150*dv(s,4),o=p-2000*V(dd(s,0),dd(s,2)),k=round(o/2000);o-=k*2000;V f=abs(o)-b;if(max(f.x,f.y)>min(r.d,40.))continue;
  float d=1e9,g=1;V e=(dv(s,32)*2-1)*b;
  for(int j=0;j<14;j++){V a=(dv(s,6+j*2)*2-1)*b,l=e-a,w=o-a,x=w-l*saturate(dot(w,l)/dot(l,l));d=min(d,dot(x,x));bool3 q(o.y>=a.y,o.y<e.y,l.x*w.y>l.y*w.x);if(all(q)||!any(q))g=-g;e=a;}
  d=g*sqrt(d);if(d<r.d)r={d,i,o,k};}
 return r;}
float cub(constant char*s,V p){V q=p/2000*14,i=floor(q),f=q-i,u=f*f*(3-2*f);int2 a=(int2(i)%14+14)%14,b=(a+1)%14;return mix(mix(dg(s,a.y*14+a.x),dg(s,a.y*14+b.x),u.x),mix(dg(s,b.y*14+a.x),dg(s,b.y*14+b.x),u.x),u.y);}
C mineral(C a,C b){float u=a.x;
 C c=u<.50?C(.42,.355,.265):u<.66?C(.27,.245,.21):u<.75?C(.38,.215,.11):u<.84?C(.13,.14,.15):u<.93?C(.62,.57,.48):u<.96?C(.055,.05,.05):C(.34,.16,.11);
 return c*(.48+.76*b.x)*(1+(b.yzx-.5)*.16);}
// the top of one rock lying at o (in radii), worn round with a few flat faces; 0 = missed
float top(V o,C m,C n,float cut){float a=atan2(o.y,o.x),l=length(o)/(1+.10*sin(2*a+m.x*6.3)+.06*sin(3*a+m.y*6.3)+.035*sin(5*a+m.z*6.3));if(l>=1)return 0;
 float z=sqrt(1-pow(l,2.7));for(int i=0;i<4;i++){float w=m.y*6.3+i*1.8+n[i%3]*1.4;z=smin(z,1.02-cut*(.1+.35*fract(n.x*7+i*.37))-dot(o,V(cos(w),sin(w)))*(.12+.55*fract(n.z*5+i*.61)),.12);}return max(z,.01);}
// one size of grain: a grid where some cells own a rock, lying on the bed (or riding on what is there)
void rocks(V p,float s,float fill,float big,uint sd,float bed,float px,thread Su&u){float v=vis(s*.55,px);if(v<=0||fill<=0)return;V q=p/s,c=floor(q);Su g=u;
 for(int k=0;k<9;k++){V e=c+V(k%3-1,k/3-1);C a=rnd(e,sd);if(a.z>fill)continue;C b=rnd(e,sd+1),m=rnd(e,sd+2),n=rnd(e,sd+3);float R=mix(.24+.12*big,.57,mix(b.y*b.y,b.y,big));
  V o=rot(q-e-.5-(a.xy-.5)*.94,b.x*6.3)/(R*V(1,mix(.64,1.,b.z)));if(dot(o,o)>1.5)continue;float z=top(o,m,n,1);if(z<=0)continue;
  float r=R*s,h=bed+r*(mix(.6,1.05,n.x)*z-.5+.75*(n.y-.25))+r*.045*fb(p+e*7,r*.8,.58,5,sd+4,px);
  if(h>g.h){g.h=h;C t=rnd(e,sd+5);g.c=mineral(t,rnd(e,sd+6))*(1+.20*fb(p+e*9,r*1.1,.62,5,sd+7,px));g.r=.42+.45*t.y;g.t=t.x<.5||(t.x>.84&&t.x<.9)?r*.9:0;}}
 u.h=mix(u.h,g.h,v);u.c=mix(u.c,g.c,v);u.r=mix(u.r,g.r,v);u.t=mix(u.t,g.t,v);}
// a leaf from a to b, w wide: bent, toothed, with a pale rib
void leaf(V p,V a,V b,float w,float bed,C id,float px,thread Su&u){V l=b-a,q=p-a;float L=length(l),x=dot(q,l)/(L*L);if(x<0||x>1)return;float y=(q.x*l.y-q.y*l.x)/L+(id.x-.5)*L*.9*x*(1-x),
 e=w*pow(sin(3.1416*pow(x,.8)),.8)*(.80+.20*abs(fract(x*4.5+(y>0?.5:.1))*2-1)),v=abs(y)/max(e,.01);if(v>1)return;float h=bed+.6+L*(.03+.06*id.y)*sin(2.6*x)+w*.22*v;if(h<u.h)return;
 u.h=h;u.c=mix(C(.20,.30,.07),C(.085,.17,.022)*(1+.3*fb(p,3,.6,4,500,px)),smoothstep(.04,.16,v+.02))*(.7+.7*id.z);u.r=.5;u.t=1.1;}
Su street(V p,float px){
 V w=V(fb(p,34,.40,8,11,px),fb(p,34,.40,8,31,px))*4;St s=stone(p+w);constant char*r=S+s.i*46;float t=-s.d;bool home=all(s.k==0);C id=rnd(s.k*97+s.i,5);
 // the bed: earth and sand, banked against the stones here, hollow there; then grains from 11 mm down to dust
 float n1=fb(p,62,.55,5,61,px),bed=cub(B,p)*30-12.7+1.7*fb(p,42,.5,7,51,px)+smoothstep(-24.,2.,t)*(2.6+7*n1),lum=(cub(B+196,p)*100+60)/107,gap=smoothstep(-13.,1.,t);
 C mean=lin(C(116,107,93)/255)*lum*(1+.55*n1)*(1+.60*fb(p,7,.82,8,71,px))*mix(1,.50,gap*saturate(.7-2*n1));
 Su u;u.h=bed+.34*fb(p,5,.62,8,81,px)-.06;u.r=.95;u.t=0;u.c=mix(mean,C(.088,.068,.048)*(1+.5*fb(p,1.5,.7,6,72,px)),vis(.30,px));
 float z=11;for(int k=0;k<11;k++,z*=.61)rocks(p+k*37.7,z,k<1?.035:k<2?.07:k<3?.14:k<4?.30:.86-.35*gap,k<4?0.:.8,100+k*10,bed-(k<4?0.:.10*z),px,u);
 V tp=p-V(773,1605);bool near_=max(abs(tp.x),abs(tp.y))<200;
 if(near_)for(int i=0;i<43;i++){constant char*a=Pb+i*8;V o=tp-(dv(a,0)-.5)*380,R=20*dv(a,2)*1.06;if(dot(o,o)>R.x*R.x*1.6)continue;C m=rnd(V(i,3),7),n=rnd(V(i,4),7);
  float h=top(rot(o,dg(a,4)*3.1416)/R,m,n,.35);if(h>0){h=bed+R.y*(.92*h-.22)+R.y*.030*fb(p,R.y*1.2,.6,8,200+i,px);if(h>u.h){u.h=h;u.c=lin(dc(a,5)*(1+.10*fb(p,R.y*1.1,.74,8,300+i,px)));u.r=.62+.25*m.y;u.t=m.z<.35?R.y*.5:0;}}}
 if(near_){rocks(p+41,.62,.035,0,440,u.h,px,u);rocks(p+83,.30,.07,0,450,u.h,px,u);}
 if(t>-9){
 // the stone: flat worn top, rounded shoulder, steep side
 C q=dc(r,37)+(dc(r,40)-.5)*.47*s.o.x/100+(dc(r,43)-.5)*.47*s.o.y/100;if(!home)q=mix(q,dc(S+int(id.x*86)*46,37),.75);
 float ro=fb(p,17,.6,7,91,px),hh=5.5+.72*(dg(r,34)*60-17.7)+(dg(r,35)-.5)*30*s.o.x/100+(dg(r,36)-.5)*30*s.o.y/100;
 hh+=1+1.6*fb(p,80,.50,11,92,px)-3.5*pow(saturate(1-t/42),2)-(5+4*ro)*pow(saturate(1-t/15),2.3)-20*pow(saturate(1-(t+1.5)/5.5),2);
 V ps=p+V(.7,.6)*hh,dr=rot(ps,id.y*3.14);float st=id.z<.45?fb(V(dr.x*.05,dr.y),4,.62,6,93,px):0;hh+=.10*st;
 V pc=floor(p/13);C pr=rnd(pc,94);float pit=0;{V o=rot(p/13-pc-.25-.5*pr.xy,pr.x*6)/(V(.05+.14*pr.y*pr.y,.04+.07*pr.x));pit=pr.z<.06?smoothstep(1.2,.1,length(o)+.8*ro)*vis(2,px):0;}hh-=.8*pit;
 float mo=fb(ps,70,.74,9,95,px);C c=lin(q*(1+.11*mo+.055*st+.05*fb(ps,52,.6,4,103,px)*C(1,0,-1.3)));float gv=vis(.40,px);if(gv>0){V g=ps/.40,i=floor(g),b=0;float m=9;for(int k=0;k<9;k++){V e=i+V(k%3-1,k/3-1);V o=g-e-rnd(e,96).xy;float l=dot(o,o);if(l<m){m=l;b=e;}}
  C a=rnd(b,97);hh+=gv*.05*(1-m)*(.4+a.y);c*=1+gv*((a.x-.5)*.26+(a.x>.97?.7:0)-(a.y>.965?.5:0));}
 c=mix(c,C(.30,.25,.18),.34*saturate(.15+1.1*fb(ps,48,.62,7,98,px)));c*=mix(1,.40,pit)*mix(.34,1.,smoothstep(-2.,11.,t+5*ro))*(1-.25*saturate(-.3+1.5*fb(ps,30,.66,7,101,px)));
 hh+=.15*fb(p,11,.68,11,99,px);
 if(hh>u.h){Su a={hh,c,.60+.2*id.y,0};
  float sa=smoothstep(4.,10.,t)*saturate(.50*exp(-max(t-1,0.)/6)+.015+.30*max(0.,fb(p,46,.6,5,77,px)-.25));rocks(p+300,4.2,sa*.10+.004,0,390,hh,px,a);rocks(p+700,2.4,sa*.12+.012,0,395,hh,px,a);rocks(p+500,1.5,sa*.35,0,400,hh,px,a);rocks(p+900,.8,sa*.6,0,410,hh,px,a);rocks(p+1300,.42,sa*.8,0,420,hh,px,a);rocks(p+1700,.2,sa,0,430,hh,px,a);u=a;}}
 if(near_){for(int i=0;i<6;i++){constant char*a=Sw+i*6;V A=(dv(a,0)-.5)*380,M=(dv(a,2)-.5)*380,E=(dv(a,4)-.5)*380,l=A;float d=99,f=0;for(int j=1;j<15;j++){float x=j/14.;V n=mix(mix(A,M,x),mix(M,E,x),x),e=n-l,o=tp-l;float y=saturate(dot(o,e)/dot(e,e)),k=length(o-e*y);if(k<d){d=k;f=x;}l=n;}
   float R=.50*(1.1-f*.6);if(d<R){float h=max(bed,t>0?u.h-.6:bed)+1.6+sqrt(R*R-d*d)+2*sin(f*3);if(h>u.h){u.h=h;u.c=C(.58,.46,.28)*(1+.3*fb(p,1,.7,5,510,px));u.r=.5;u.t=.5;}}}
  for(int i=0;i<4;i++){constant char*a=Lf+i*5;leaf(tp,(dv(a,0)-.5)*380,(dv(a,2)-.5)*380,dg(a,4)*20,bed+1,rnd(V(i,9),11),px,u);}}
 // weeds: a few leaves from one root
 if(t<26&&px<9)for(int i=0;i<23;i++){constant char*a=Wd+i*5;V o=p-2000*V(dd(a,0),dd(a,2));o-=2000*round(o/2000);float R=60*dg(a,4);if(dot(o,o)<R*R)for(int k=0;k<9;k++){C j=rnd(V(i,k),12);float A=k*.72+j.x;V e=V(cos(A),sin(A));leaf(o,e*R*.05,e*R*(.35+.45*j.y),R*(.045+.05*j.z),bed+1,rnd(V(k,i),13),px,u);}}
 return u;}
