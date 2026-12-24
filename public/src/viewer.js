// Look-around view: a rendered panorama with live water poured into it.
// The picture's own transparency is the open sky. A companion map holds R = height of the surface seen, finest around the three water lines, G = nearness on an even scale (255 at 1.2 m, 1 at 700 m, 0 for open air), B = leaves.
const LAT = 65 * Math.PI / 180;
const VS = `#version 300 es
in vec2 p; out vec2 q; void main(){ q=p; gl_Position=vec4(p,0.,1.); }`;
const FS = `#version 300 es
precision highp float;
in vec2 q; out vec4 o;
uniform mat3 cam; uniform vec2 tf; uniform float time, mixAB, sharp, expo;
uniform sampler2D pa, da, pb, db, ca, cb, wv, sa, sb, ma, mb;
uniform vec3 ea, eb; uniform vec4 wa, wb;      // eye; water: level, wind, light, on
uniform vec3 sunA, sunB; uniform vec2 px; uniform vec4 ta, tb; // hour, wet up to, how wet, motes
const float PI=3.14159265, LAT=${LAT.toFixed(6)};
vec2 uvOf(vec3 d){ return vec2(.5+atan(d.x,d.y)/(2.*PI), clamp(.5-asin(clamp(d.z,-1.,1.))/(2.*LAT),.001,.999)); }
float hgt(float r){ float c=r*255.; return c<32.?-8.+c*.109375:c<77.?-4.5+(c-32.)/45.:c<105.?-3.5+(c-77.)*.107143:c<150.?-.5+(c-105.)/45.:c<178.?.5+(c-150.)*.107143:c<223.?3.5+(c-178.)/45.:4.5+(c-223.)*.109375; }
vec3 lin(vec3 c){ return pow(max(c,0.),vec3(2.2)); }
float hash(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float vnoise(vec2 x){ vec2 i=floor(x),f=fract(x),u=f*f*(3.-2.*f); return mix(mix(hash(i),hash(i+vec2(1,0)),u.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),u.x),u.y); }
vec3 tile(vec2 p, float size, float foot){ return textureLod(wv,p/size,max(0.,log2(foot*256./size))).rgb; }
vec2 waves(vec2 p, float foot){ mat2 r=mat2(.83,.56,-.56,.83); vec2 q=r*p; float t=time;
  return (tile(p+vec2(.31,.17)*t,9.3,foot).rg-.5)*1.25+(tile(q*vec2(1.,.8)-vec2(.22,-.33)*t,3.7,foot).rg-.5)*r*1.05+(tile(r*q+vec2(-.12,.26)*t,1.45,foot).rg-.5)*.75; }
vec3 pick(sampler2D t, vec3 d){ return lin(textureLod(t,uvOf(d),0.).rgb); }
float nearness(float g){ return g<.002?0.:.83333*exp((g-1.)*6.3687); }   // 1 / distance
float inv(sampler2D t, vec3 d){ vec4 c=textureLod(t,uvOf(d),0.); return c.g<.45?0.:.83333*exp((c.r/c.g-1.)*6.3687); }   // broad shapes only: ropes and ledges would make mirrored things jump
// The companion map is coarser than the picture. Where something near stands against something far, each of the four nearest readings
// is trusted by how well the picture's colour there matches the colour here, so that edges follow the picture and never the map's own squares.
void ground(sampler2D aux, sampler2D pano, vec2 uv, vec4 here, out vec4 h, out vec4 k, out vec4 q, out vec4 w, out float gap){
  ivec2 n=textureSize(aux,0); vec2 s=vec2(n), p=uv*s-.5, b=floor(p), f=p-b; w=vec4((1.-f.x)*(1.-f.y),f.x*(1.-f.y),(1.-f.x)*f.y,f.x*f.y);
  for(int i=0;i<4;i++){ ivec2 c=ivec2(b)+ivec2(i&1,i>>1); c.x=(c.x+n.x)%n.x; c.y=clamp(c.y,0,n.y-1); vec4 t=texelFetch(aux,c,0); h[i]=hgt(t.r); k[i]=nearness(t.g); q[i]=nearness(t.a<.002?t.g:t.a); }
  float ka=max(max(k.x,k.y),max(k.z,k.w)), kb=min(min(k.x,k.y),min(k.z,k.w)); gap=max(max(h.x,h.y),max(h.z,h.w))-min(min(h.x,h.y),min(h.z,h.w));
  if(gap>.45||ka>kb*1.3+.012){ w+=.03; for(int i=0;i<4;i++){ vec4 e=textureLod(pano,(b+vec2(i&1,i>>1)+.5)/s,0.)-here; w[i]*=exp(-dot(e,e)*38.)+.0005; if(k[i]<.002&&here.a>.02) w[i]*=.001; } } else gap=0.;
  w/=w.x+w.y+w.z+w.w; }
// Catmull-Rom in five reads keeps edges clean when a picture is stretched, and a fine grain fixed to the stone stands in for what is smaller than a pixel of it.
vec3 crisp(sampler2D t, vec2 uv){ vec2 P=uv/px, c=floor(P-.5)+.5, f=P-c; vec2 a=f*(-.85+f*(1.70-.85*f)), b=1.+f*f*(-2.15+1.15*f), e=f*(.85+f*(1.30-1.15*f)), g=f*f*(-.85+.85*f), m=b+e; vec2 A=(c-1.)*px, M=(c+e/m)*px, G=(c+2.)*px;
  vec4 r=vec4(textureLod(t,M,0.).rgb,1.)*m.x*m.y+vec4(textureLod(t,vec2(M.x,A.y),0.).rgb,1.)*m.x*a.y+vec4(textureLod(t,vec2(A.x,M.y),0.).rgb,1.)*a.x*m.y+vec4(textureLod(t,vec2(G.x,M.y),0.).rgb,1.)*g.x*m.y+vec4(textureLod(t,vec2(M.x,G.y),0.).rgb,1.)*m.x*g.y;
  return clamp(r.rgb/r.a,0.,1.); }
float grain(vec2 uv){ vec2 p=uv/px; return (vnoise(p*1.35)-.5)*.6+(vnoise(p.yx*2.7+7.)-.5)*.4; }
// Clouds: R sunlight, G skylight, A cover, wrapped round the sky. Two copies slide past each other, so they drift and never jump.
vec4 cloud(sampler2D t, vec3 d){ vec2 u=vec2(atan(d.y,d.x)/(2.*PI)+.5,1.-pow(clamp(d.z,0.,1.),.7142857)); float a=fract(time/150.), b=fract(a+.5);
  return mix(textureLod(t,u+vec2((a-.5)*.022,0.),0.),textureLod(t,u+vec2((b-.5)*.022,0.),0.),abs(2.*a-1.)); }
vec3 sky(vec3 c, sampler2D t, vec3 d, float day, float hour, vec3 sun){
  if(d.z<=0.) return c; vec4 k=cloud(t,d); float s=k.r*k.r*2.6, g=k.g*k.g, low=exp(-d.z*7.);
  vec3 sc=mix(vec3(1.18,.60,.32),mix(vec3(1.02,.97,.90),vec3(1.12,.90,.64),hour),day), am=mix(vec3(.26,.25,.36),vec3(.40,.50,.64),day);
  vec3 l=sc*s*.80+am*(.10+g)*mix(.66,.92,day); l=mix(l,c*1.05+.02,low*.55); return mix(c,min(l,1.25),k.a*.96); }
float open(sampler2D pano, vec2 uv){ return 1.-textureLod(pano,uv,0.).a; }
vec3 base(sampler2D sk, vec3 d){ d.z=max(d.z,.002); return lin(textureLod(sk,uvOf(normalize(d)),0.).rgb); }
vec3 airlight(vec3 d, vec3 sun, float day, float hour){ float s=max(dot(d,sun),0.); vec3 a=mix(vec3(.30,.27,.36),mix(vec3(.56,.69,.80),vec3(.66,.66,.62),hour),day), g=mix(vec3(1.10,.52,.24),mix(vec3(.92,.86,.74),vec3(1.1,.80,.50),hour),day); return a+g*(pow(s,3.)*.28+pow(s,14.)*.40); }
vec3 air(vec3 c, vec3 E, vec3 d, float D, vec4 W, vec3 sun, float day, float hour){
  float calm=1.-smoothstep(.02,.5,W.y), z0=E.z-W.x, k=d.z*D, H=9., h=2.1; D=min(D,900.);
  float hi=exp(-max(z0,0.)/H)*(abs(k)<.01?1.:(1.-exp(-k/H))*H/k), lo=exp(-max(z0,0.)/h)*(abs(k)<.01?1.:(1.-exp(-clamp(k,-60.,200.)/h))*h/k);
  vec3 a=E+d*min(D*.35,30.), b=E+d*min(D*.8,95.); vec2 v=time*vec2(.42,.23); float n=vnoise((a.xy+v)*.055)*.45+vnoise((b.xy+v)*.030+7.)*.55; n=smoothstep(.34,.80,n);
  float ta=D*hi*mix(.0016,.0030,1.-day)+max(0.,D-60.)*.0030, tb=D*lo*n*mix(.0040,.0170,max(calm,.35*(1.-day)))*mix(.55,1.,day), t=ta+tb;
  vec3 al=airlight(d,sun,day,hour); float g=dot(al,vec3(.3,.5,.2)); vec3 low=mix(g*vec3(.60,.74,1.),al,max(day,smoothstep(40.,260.,D)));   /* at dusk the mist close by lies in shade and takes the blue of the sky */
  return mix(c,mix(al,low,tb/max(t,1e-6)),(1.-exp(-t))*.92); }
vec3 scene(sampler2D pano, sampler2D aux, sampler2D cl, sampler2D sk, sampler2D broad, vec3 E, vec4 W, vec4 T4, vec3 sun, vec3 d){
  vec2 uv=uvOf(d); bool live=W.w>.5; vec4 A=live?textureLod(aux,uv,0.):vec4(0.,1.,0.,0.); float day=smoothstep(.5,.9,W.z);
  if(live&&A.b>.02){ float ph=uv.x*310.+uv.y*170.; uv+=A.b*(.25+.75*W.y)*vec2(sin(time*1.55+ph)+.5*sin(time*2.7+ph*1.7),.8*cos(time*1.25+ph*1.3))*vec2(.00042,.0009); }
  vec3 dry=lin(crisp(pano,uv)); vec4 here=textureLod(pano,uv,0.); float al=live?here.a:1.; float gr=1.+grain(uv)*sharp;
  if(!live) return dry*gr;
  vec4 hh,kk,ka,ww; float gap; ground(aux,pano,uv,here,hh,kk,ka,ww,gap); float Da=1./max(dot(ka,ww),.0009);   // ropes and nets take the haze of what stands behind them
  float D=1./max(dot(kk,ww),.0009); if(d.z<-.0005) Da=min(Da,max(D,(W.x-E.z)/d.z)); vec3 S=E+d*D; float sz=dot(hh,ww), L=W.x, open_=d.z>-.0005?1.-al:0.;
  dry*=gr; vec3 up=vec3(0.); if(open_>0.) up=sky(base(sk,d),cl,d,day,T4.x,sun);
  // shadows of clouds pass over whatever stands in the sun
  float lum=dot(dry,vec3(.3,.5,.2)); if(day>0.&&al>0.){ float k=smoothstep(.50,.72,vnoise(S.xy*.017+time*vec2(.020,.011))*.7+vnoise(S.xy*.05+time*vec2(.05,.02))*.3); dry*=1.-day*k*smoothstep(.10,.42,lum)*vec3(.46,.40,.30); }
  // stone the tide has just left stays dark, and a lip of damp follows the edge
  { float ed=(vnoise(S.xy*1.7+S.z)*.5+vnoise(S.xy*7.)*.2-.35); float wet=max(T4.z*smoothstep(T4.y+.10,T4.y-.30,sz+ed*.9),smoothstep(L+.34,L+.03,sz+ed*.5)*.9)*step(sz,7.9); float g=dot(dry,vec3(.3,.5,.2)); dry=mix(dry,mix(vec3(g),dry,1.35)*vec3(.50,.52,.55),wet*.92);
    float gl=pow(1.-clamp(-d.z,0.,1.),5.)*wet*step(d.z,-.02)*smoothstep(4.,12.,D); if(gl>.01){ vec2 h=vec2(0.,.005); float fl=(1.-smoothstep(.15,.6,abs(hgt(textureLod(aux,uv+h,0.).r)-sz)/(D*.0113)))*step(gap,.01); dry+=pick(pano,normalize(vec3(d.xy+(vnoise(S.xy*3.)-.5)*.05,-d.z+.02)))*gl*fl*.6; } }
  dry=air(dry,E,d,Da,W,sun,day,T4.x); if(open_>0.) dry=mix(dry,mix(up,air(up,E,d,900.,W,sun,day,T4.x),exp(-max(d.z,0.)*9.)),open_);
  if(d.z>-.0005) return dry;
  float t=(L-E.z)/d.z; vec3 P=E+d*t; float foot=t*.0019/max(.05,-d.z);
  float lap=(sin(time*.9+P.x*.35+P.y*.22)*.6+sin(time*.53-P.x*.21+P.y*.4)*.4)*.045*W.y, dv=L+lap-sz;
  float soft_=min(.02+foot*.25,.22), under=smoothstep(-.6*soft_,soft_,dv);
  if(gap>0.){ vec4 un=smoothstep(vec4(-.03),vec4(.05),L+lap-hh); under=dot(un,ww); under=smoothstep(.12,.88,under); float m=dot(un,ww); if(m>.001) sz=dot(un*hh,ww)/m; dv=L+lap-sz; }
  under=mix(1.,under,al); if(under<=0.) return dry; if(al<.5){ sz=-8.; dv=L-sz; }
  /* what the ebb leaves behind lies in still pools */ float deepsea=smoothstep(-5.3,-4.2,L); vec2 g=waves(P.xy,foot)*(.035+.30*W.y)*mix(.35,1.,deepsea)/(1.+foot*5.); vec3 n=normalize(vec3(-g,1.));
  float path=max(0.,L-sz)/max(.10,-d.z);
  vec2 ruv=uv+g*vec2(.007,.014)*min(1.,path*.35)*smoothstep(60.,2.,t); vec4 bq=textureLod(pano,ruv,W.y*1.2); float clear_=bq.a*smoothstep(L+.10,L-.06,hgt(textureLod(aux,ruv,0.).r)); vec3 below=lin(bq.rgb);   // what stands above the water is not seen through it
  vec3 B=tile(P.xy+d.xy*min(path,6.)+vec2(.10,.07)*time,3.1,foot), C2=tile(P.yx*1.1-vec2(.08,.11)*time,3.9,foot); float cau=min(B.b,C2.b)*4.6-.35; below*=1.+day*cau*exp(-path*.16)*smoothstep(.0,.5,dv)*smoothstep(40.,8.,t);
  vec3 deep=mix(vec3(.022,.046,.074),mix(vec3(.010,.088,.105),vec3(.030,.085,.085),T4.x),day);
  vec3 Tr=exp(-path*vec3(.46,.155,.135)*mix(3.2,1.,day)-(1.-day)*vec3(.9,.55,.35)*smoothstep(0.,.5,path))*clear_; vec3 body=below*Tr*vec3(.86,.97,.97)+deep*(1.-Tr);
  vec3 r=reflect(d,n); r.z=abs(r.z)+.002; r=normalize(r);
  // Where a reflection lands is found as if the water were calm, so it cannot flicker; the waves then only bend and soften the look at it.
  vec3 c0=normalize(vec3(d.xy,-d.z+.002)); float s=.35, last=0., land=160., hid=0.; bool hit=false;
  for(int i=0;i<19;i++){ vec3 h=P+c0*s-E; float dd=length(h), k=inv(broad,h/dd); if(k>.0014&&dd*k>1.012&&dd*nearness(textureLod(aux,uvOf(h/dd),0.).g)>.8){ if(dd-1./k<(s-last)*1.6+.6+dd*.06){ hit=true; break; } if(hid<=0.) hid=1./k>14.?s:-1.; } last=s; s*=1.38; }
  if(hit){ float a=last,b=s; for(int i=0;i<6;i++){ float m=.5*(a+b); vec3 h=P+c0*m-E; float dd=length(h); if(dd*inv(broad,h/dd)>1.012) b=m; else a=m; } land=b; } else if(hid!=0.) land=hid>0.?hid:30.;
  vec3 H=P+r*land-E; float hd=length(H); vec3 hn=H/hd; vec2 hu=uvOf(hn); vec2 gx=dFdx(hu), gy=dFdy(hu); gx.x-=floor(gx.x+.5); gy.x-=floor(gy.x+.5); vec2 ps=vec2(textureSize(pano,0)); float lod=clamp(max(.5*log2(max(dot(gx*ps,gx*ps),dot(gy*ps,gy*ps))+1e-6)+.2,W.y*(.6+1.1*log2(1.+foot*7.))),0.,5.); vec4 rq=textureLod(pano,hu,lod);
  float veil=smoothstep(1.4,2.2,hd*max(inv(broad,hn),nearness(textureLod(aux,hu,0.).g))); if(veil>0.){ vec4 fr=textureLod(pano,hu,5.5); fr.a*=smoothstep(.02,.10,textureLod(broad,hu,0.).b); rq=mix(rq,fr,veil); }   // something close by stands in front of what is mirrored: take the open sky if that is what is behind it
  vec3 refl=mix(sky(base(sk,r),cl,r,day,T4.x,sun),lin(rq.rgb),rq.a);
  float sg=.13*W.y+.004, cv=clamp(dot(-d,n),0.,1.); float F=.02+.98*pow(1.-cv,5.*exp(-2.2*sg))/(1.+14.*pow(sg,1.5));
  vec3 c=mix(body,refl,clamp(F,0.,1.));
  { float sp=max(0.,dot(r,sun)); c+=(1.-rq.a)*mix(vec3(1.,.55,.28),vec3(1.,.93,.8),day)*(pow(sp,900.)*5.+pow(sp,90.)*.22)*(.25+.75*W.y); }
  float lace=min(tile(P.xy+vec2(.05,.03)*time,1.9,foot).b+.10,1.)*1.3, edge=smoothstep(.30,.0,abs(dv)); float fm=edge*smoothstep(.62-edge*.42,.95-edge*.30,lace+.35*vnoise(P.xy*1.3+time*.2))*(.15+.85*W.y)*smoothstep(48.,9.,t)*step(gap,.01)*deepsea; c=mix(c,mix(vec3(.55,.45,.45),vec3(.80,.86,.85),day),fm*mix(.34,.75,day));
  float far=(1.-exp(-t/420.))*mix(smoothstep(25.,220.,t),1.,day); vec3 hz=base(sk,vec3(d.xy,.012)); c=mix(c,hz,far*.85); c=air(c,E,d,t,W,sun,day,T4.x);
  return mix(dry,c,under);
}
vec3 grade(vec3 c, vec4 T4, vec4 W, sampler2D pano, sampler2D cl, vec3 sun, vec3 d){
  if(W.w<.5) return c; float day=smoothstep(.5,.9,W.z); c=mix(c,c*vec3(1.13,.97,.80),T4.x*day*.85);
  vec2 su=uvOf(sun); float vis=open(pano,su)*.6+open(pano,su+vec2(.006,-.006))*.4; vis*=1.-.7*cloud(cl,sun).a;
  float s=max(dot(d,sun),0.); vec3 g=mix(vec3(1.,.50,.22),mix(vec3(1.,.95,.86),vec3(1.,.82,.58),T4.x),day)*(pow(s,5.)*.075+pow(s,28.)*.16+pow(s,240.)*.40)*vis; c+=g*(1.-c*.6);
  if(s>.2){ vec2 a=uvOf(d), v=su-a; v.x-=floor(v.x+.5); v*=min(1.,.20/length(v)); float j=hash(q*431.+fract(time)*.37), o=0.; for(int i=0;i<9;i++) o+=open(pano,a+v*(float(i)+j)/9.); o/=9.;
    c+=mix(vec3(1.,.48,.20),mix(vec3(1.,.93,.80),vec3(1.,.78,.52),T4.x),day)*smoothstep(.0,.9,o)*pow(s,3.)*mix(.17,.25,1.-W.y)*(1.-c*.7); }
  return c; }
void main(){
  vec3 d=normalize(cam*vec3(q.x*tf.x,q.y*tf.y,1.));
  vec3 c=vec3(0.);
  if(mixAB<.999) c+=grade(scene(pa,da,ca,sa,ma,ea,wa,ta,sunA,d),ta,wa,pa,ca,sunA,d)*(1.-mixAB);
  if(mixAB>.001) c+=grade(scene(pb,db,cb,sb,mb,eb,wb,tb,sunB,d),tb,wb,pb,cb,sunB,d)*mixAB;
  c*=expo; float v=dot(q,q); c*=1.-.17*v;
  c=pow(max(c,0.),vec3(1./2.2)); c=clamp(c,0.,1.); c=mix(c,c*c*(3.-2.*c),.22); c+=(hash(q*917.+fract(time))-.5)*.010;
  o=vec4(c,1.);
}`;

const BF = `#version 300 es
precision highp float; uniform sampler2D aux; uniform int step_; out vec4 o;
void main(){ ivec2 n=textureSize(aux,0), p=ivec2(gl_FragCoord.xy); float g=0., k=0., t=0.;
  if(step_>2){ vec4 v=texelFetch(aux,p,0); float a=step_==3?1.:0.; for(int y=-2;y<=2;y++) for(int x=-2;x<=2;x++){ vec4 q=texelFetch(aux,ivec2((p.x+x+n.x)%n.x,clamp(p.y+y,0,n.y-1)),0); a=step_==3?min(a,q.g):max(a,q.a); } o=vec4(v.rgb,a); return; }   // full size: how near things are once everything thin is left out, kept beside the rest
  if(step_==0){ ivec2 c=p*8+4; for(int y=-7;y<=7;y+=2) for(int x=-7;x<=7;x+=2){ float w=(8.-abs(float(x)))*(8.-abs(float(y))), v=texelFetch(aux,ivec2((c.x+x+n.x)%n.x,clamp(c.y+y,0,n.y-1)),0).g; t+=w; if(v>.002){ g+=v*w; k+=w; } } o=k>t*.5?vec4(g/k,1.,0.,1.):vec4(0.,0.,0.,1.); return; }
  // first what is thinner than a few steps is taken away (nearest gives way to what is behind it), then the solid shapes grow back to their size
  float a=step_==1?2.:0., b=2.; for(int y=-3;y<=3;y++) for(int x=-3;x<=3;x++){ vec4 v=texelFetch(aux,ivec2((p.x+x+n.x)%n.x,clamp(p.y+y,0,n.y-1)),0); float q=v.g>.5?v.r:0.; a=step_==1?min(a,q):max(a,q); }
  // and what most likely lies behind all that: the first farther thing to be seen to either side, in the reading from before anything was taken away
  if(step_==1) b=texelFetch(aux,p,0).g>.5?texelFetch(aux,p,0).r:0.; else for(int x=1;x<=20&&b>1.5;x++) for(int e=-1;e<=1;e+=2){ float v=texelFetch(aux,ivec2((p.x+x*e+n.x)%n.x,p.y),0).b, w=texelFetch(aux,ivec2((p.x+(x+1)*e+n.x)%n.x,p.y),0).b; if(max(v,w)<a-.10) b=min(b,w); }
  if(b>1.5) b=a; o=a>.002?vec4(a,1.,b,1.):vec4(0.,0.,b,1.); }`;

// Leaves and petals carried on the wind: a few points, each finding its own way through the air.
const PV = `#version 300 es
precision highp float; uniform mat3 cam; uniform vec2 tf; uniform vec3 eye; uniform float time, high, gust; uniform sampler2D aux; out vec4 c; out float turn; const float PI=3.14159265, LAT=${LAT.toFixed(6)};
float h(float n){ return fract(sin(n*91.345)*47453.5453); }
void main(){ float i=float(gl_VertexID), a=h(i), b=h(i+37.), e=h(i+71.), sp=.35+.5*a; vec3 S=vec3(17.,17.,5.2);
  vec3 p=vec3(a*17.,b*17.,e*5.2)+vec3(.74,.55,0.)*time*sp*(1.+gust)+vec3(sin(time*.9+i)*.5,cos(time*.7+i*2.)*.5,-time*(.16+.14*b)+sin(time*1.7+i*3.)*.16);
  p=mod(p-eye*vec3(1.,1.,0.),S)-vec3(8.5,8.5,1.45); float D=length(p); vec3 d=p/D; vec3 v=vec3(dot(d,cam[0]),dot(d,cam[1]),dot(d,cam[2]));
  vec2 uv=vec2(.5+atan(d.x,d.y)/(2.*PI),clamp(.5-asin(d.z)/(2.*LAT),.001,.999)); float g=textureLod(aux,uv,0.).g, k=g<.002?0.:.83333*exp((g-1.)*6.3687); bool hid=v.z<.05||D*k>1.||D<1.1;
  gl_Position=hid?vec4(2.,2.,2.,1.):vec4(v.xy/v.z/tf,0.,1.); turn=time*(1.4+2.*a)+i; gl_PointSize=hid?0.:clamp(.026*(1.+a)/D/tf.y*high,1.5,26.);
  float fade=smoothstep(2.1,3.4,D)*smoothstep(8.5,6.,length(p.xy))*smoothstep(-1.45,-1.2,p.z)*smoothstep(3.75,3.,p.z); c=vec4(e<.45?vec3(.90,.52,.42):vec3(.74,.74,.42),fade); }`;
const PF = `#version 300 es
precision highp float; in vec4 c; in float turn; out vec4 o; uniform float lit;
void main(){ vec2 p=gl_PointCoord*2.-1.; float s=sin(turn),k=cos(turn); p=mat2(k,-s,s,k)*p; float fold=abs(sin(turn*1.7)); p.x/=.30+.70*fold; p.x+=.22*p.y*p.y-.08; float half_=.50*(1.-p.y*p.y)*(1.+.45*p.y); float a=smoothstep(.0,-.16,abs(p.x)-half_); if(a*c.a<.01) discard; vec3 t=c.rgb*(.55+.40*fold+.20*smoothstep(-1.,1.,p.y))*(1.-.22*smoothstep(.10,.0,abs(p.x))); o=vec4(pow(t*lit,vec3(.80)),a*c.a*.92); }`;
// the same reading of heights as in the shader
const HGT = Float32Array.from({ length: 256 }, (_, c) => c < 32 ? -8 + c * .109375 : c < 77 ? -4.5 + (c - 32) / 45 : c < 105 ? -3.5 + (c - 77) * .107143 : c < 150 ? -.5 + (c - 105) / 45 : c < 178 ? .5 + (c - 150) * .107143 : c < 223 ? 3.5 + (c - 178) / 45 : 4.5 + (c - 223) * .109375);
function pixels(im, w, patches, sky) { const h = Math.round(w * im.height / im.width), c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingEnabled = patches.length > 0 || im.width > 2100; if (sky) x.drawImage(sky, 0, 0, w, h); x.drawImage(im, 0, 0, w, h); for (const [p, s] of patches) x.drawImage(p, s.x * w, s.y * h, p.width * w / im.width, p.height * w / im.width); return x.getImageData(0, 0, w, h); }
export class Viewer {
  constructor(canvas, url = u => u) {
    this.c = canvas; const gl = this.gl = canvas.getContext('webgl2', { antialias: false, powerPreference: 'high-performance', alpha: false });
    if (!gl) { this.soft = canvas.getContext('2d'); if (!this.soft) throw new Error('This browser cannot draw the island.'); }
    this.yaw = 0; this.pitch = 0; this.vy = 0; this.vp = 0; this.zoom = 1; this.tide = 4; this.tideGoal = 4; this.wind = 1; this.windGoal = 1;
    this.cache = new Map(); this.fade = null; this.a = null; this.b = null; this.time = 0; this.scale = 1; this.onframe = null; this.url = url; this.hour = 0; this.hourGoal = 0; this.wet = [-9, 0];
    if (gl) this.setup(); canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); this.dead = true; });
    canvas.addEventListener('webglcontextrestored', () => { this.dead = false; this.cache.clear(); if (gl) this.setup(); this.onrestore?.(); });
    this.input(); this.last = performance.now(); requestAnimationFrame(t => this.loop(t));
  }
  setup() {
    const gl = this.gl, sh = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(x)); return x; };
    const pp = this.pp = gl.createProgram(); gl.attachShader(pp, sh(gl.VERTEX_SHADER, PV)); gl.attachShader(pp, sh(gl.FRAGMENT_SHADER, PF)); gl.linkProgram(pp); this.pu = new Proxy({}, { get: (o, k) => o[k] ??= gl.getUniformLocation(pp, k) }); this.none = gl.createVertexArray();
    const bp = this.bp = gl.createProgram(); gl.attachShader(bp, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(bp, sh(gl.FRAGMENT_SHADER, BF)); gl.bindAttribLocation(bp, 0, 'p'); gl.linkProgram(bp); this.bu = gl.getUniformLocation(bp, 'aux'); this.bs = gl.getUniformLocation(bp, 'step_');
    const p = this.p = gl.createProgram(); gl.bindAttribLocation(p, 0, 'p'); gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(p); gl.useProgram(p);
    const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const l = gl.getAttribLocation(p, 'p'); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 2, gl.FLOAT, false, 0, 0);
    this.u = new Proxy({}, { get: (o, k) => o[k] ??= gl.getUniformLocation(p, k) });
    ['pa', 'da', 'pb', 'db', 'ca', 'cb', 'wv', 'sa', 'sb', 'ma', 'mb'].forEach((k, i) => gl.uniform1i(this.u[k], i));
    const dot = () => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([128, 128, 40, 0])); return t; };
    this.day = dot(); this.dusk = dot(); this.wv = dot(); this.sday = dot(); this.sdusk = dot();
    for (const [k, f] of [['day', 'clouds_day'], ['dusk', 'clouds_dusk'], ['wv', 'waves'], ['sday', 'sky_day'], ['sdusk', 'sky_dusk']]) Viewer.img(this.url(`img/tex/${f}.webp`)).then(im => { const old = this[k]; this[k] = this.tex(im); if (k === 'wv') { gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.REPEAT); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); } gl.deleteTexture(old); im.close(); }).catch(() => {});
  }
  // a small smooth map of how far things are, made once for each place: this is what reflections are looked up in
  broad(d, w, h) {
    const gl = this.gl, fine = this.fine ??= !!(gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float')), b = gl.createFramebuffer(); let from = d;
    gl.activeTexture(gl.TEXTURE0); gl.useProgram(this.bp); gl.uniform1i(this.bu, 0); gl.viewport(0, 0, w, h); gl.bindFramebuffer(gl.FRAMEBUFFER, b);
    for (let k = 0; k < 3; k++) {
      const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, fine ? gl.RGBA16F : gl.RGBA8, w, h, 0, gl.RGBA, fine ? gl.HALF_FLOAT : gl.UNSIGNED_BYTE, null);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); gl.bindTexture(gl.TEXTURE_2D, from); gl.uniform1i(this.bs, k); gl.drawArrays(gl.TRIANGLES, 0, 3); if (from !== d) gl.deleteTexture(from); from = t;
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(b); gl.useProgram(this.p); return from;
  }
  thick(d, w, h) {
    const gl = this.gl, b = gl.createFramebuffer(); let from = d; gl.activeTexture(gl.TEXTURE0); gl.useProgram(this.bp); gl.uniform1i(this.bu, 0); gl.viewport(0, 0, w, h); gl.bindFramebuffer(gl.FRAMEBUFFER, b);
    for (let k = 3; k < 5; k++) { const t = this.tex(null, true, w, h); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); gl.bindTexture(gl.TEXTURE_2D, from); gl.uniform1i(this.bs, k); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.deleteTexture(from); from = t; }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(b); gl.useProgram(this.p); return from;
  }
  tex(img, linear = true, w = 0, h = 0) {
    const gl = this.gl, t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    if (img) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, linear ? gl.LINEAR : gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, linear ? gl.LINEAR : gl.NEAREST); return t;
  }
  static async img(url) { const r = await fetch(url); if (!r.ok) throw new Error('missing ' + url); return createImageBitmap(await r.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); }
  // spec: {key, src, eye:[x,y,z], water:bool, light:0..1, sun:[x,y,z], patches:[{src,x,y}]}  patch x,y are fractions of the picture
  async load(spec) {
    if (this.cache.has(spec.key)) return this.cache.get(spec.key);
    const job = (async () => {
      const [im, d, ...ps] = await Promise.all([Viewer.img(this.url(spec.src + '.webp')), spec.water ? Viewer.img(this.url(spec.src + '.d.webp')) : null, ...(spec.patches || []).map(p => Viewer.img(this.url(p.src)))]);
      if (this.soft) { const sk = d ? await (this['sky' + spec.light] ||= Viewer.img(`img/tex/sky_${spec.light < .9 ? 'dusk' : 'day'}.webp?v=7`)) : null; const out = { ...spec, w: im.width, h: im.height, t: pixels(im, 3072, ps.map((p, i) => [p, spec.patches[i]]), sk), d: d ? pixels(d, 3072, []) : null }; return out; }
      const gl = this.gl, t = this.tex(im), out = { ...spec, w: im.width, h: im.height, t, d: d ? this.tex(d) : null }; if (d) { out.m = this.broad(out.d, d.width >> 3, d.height >> 3); out.d = this.thick(out.d, d.width, d.height); } const soft = () => { gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); };
      gl.bindTexture(gl.TEXTURE_2D, t); ps.forEach((p, i) => gl.texSubImage2D(gl.TEXTURE_2D, 0, Math.round(spec.patches[i].x * im.width), Math.round(spec.patches[i].y * im.height), gl.RGBA, gl.UNSIGNED_BYTE, p));
      if (d) soft();
      im.close(); d?.close(); ps.forEach(p => p.close()); return out;
    })();
    this.busy = (this.busy || 0) + 1; job.catch(() => {}).then(() => { this.busy--; });
    this.cache.set(spec.key, job); job.catch(() => this.cache.delete(spec.key));
    // keep a handful of places in memory
    const drop = [...this.cache.keys()].slice(0, Math.max(0, this.cache.size - 5)).filter(k => k !== spec.key && k !== this.a?.key && k !== this.b?.key);
    for (const k of drop) { const j = this.cache.get(k); this.cache.delete(k); j.then(o => { if (this.soft || o === this.a || o === this.b) return; this.gl.deleteTexture(o.t); if (o.d) this.gl.deleteTexture(o.d); if (o.m) this.gl.deleteTexture(o.m); }).catch(() => {}); }
    return job;
  }
  async show(spec, { ms = 900, yaw, pitch, push = 0 } = {}) {
    const n = await this.load(spec);
    if (!this.a) { this.a = n; if (yaw != null) this.yaw = yaw; if (pitch != null) this.pitch = pitch; return; }
    if (this.fade) { this.a = this.b; this.fade.done(); this.fade = null; }
    this.b = n; await new Promise(done => { this.fade = { t0: performance.now(), ms, done, yaw, pitch, push, z0: this.zoom }; });
  }
  dir(yaw, pitch) { return [Math.sin(yaw) * Math.cos(pitch), Math.cos(yaw) * Math.cos(pitch), Math.sin(pitch)]; }
  tan() { const w = this.c.clientWidth || 1, h = this.c.clientHeight || 1, asp = w / h; let v = (asp > 1.2 ? 60 : asp > .8 ? 68 : 78) * Math.PI / 180; let ty = Math.tan(v / 2) / this.zoom; return [ty * asp, ty]; }
  basis() { const y = this.yaw, p = this.pitch, f = this.dir(y, p), r = [Math.cos(y), -Math.sin(y), 0], u = [-Math.sin(y) * Math.sin(p), -Math.cos(y) * Math.sin(p), Math.cos(p)]; return { f, r, u }; }
  // world point -> screen css px (null if behind)
  project(pt, eye = this.a?.eye) {
    const v = pt.map((x, i) => x - eye[i]), { f, r, u } = this.basis(), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], z = dot(v, f); if (z <= .02) return null;
    const [tx, ty] = this.tan(); return { x: (dot(v, r) / z / tx + 1) / 2 * this.c.clientWidth, y: (1 - dot(v, u) / z / ty) / 2 * this.c.clientHeight, z, k: this.c.clientHeight / 2 / ty / z };
  }
  halfWidth() { return Math.atan(this.tan()[0]); }
  // the direction of a point on the screen
  ray(x, y) { const [tx, ty] = this.tan(), { f, r, u } = this.basis(), a = (x / this.c.clientWidth * 2 - 1) * tx, b = (1 - y / this.c.clientHeight * 2) * ty, d = [0, 1, 2].map(i => r[i] * a + u[i] * b + f[i]); return { yaw: Math.atan2(d[0], d[1]), pitch: Math.atan2(d[2], Math.hypot(d[0], d[1])) }; }
  turn(yaw) { let d = (yaw - this.yaw) % (2 * Math.PI); if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI; this.vy = 0; this.sweep = { from: this.yaw, d, t: 0, T: this.still ? .01 : .45 + Math.abs(d) * .32 }; }
  input() {
    const c = this.c, pts = new Map(); let moved = 0, start = 0, pinch = 0, down = null;
    c.addEventListener('pointerdown', e => { c.setPointerCapture?.(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]); if (pts.size === 1) { moved = 0; start = performance.now(); down = [e.clientX, e.clientY]; } this.vy = this.vp = 0; this.held = true; });
    c.addEventListener('pointermove', e => {
      const o = pts.get(e.pointerId); if (!o) return; const dx = e.clientX - o[0], dy = e.clientY - o[1]; pts.set(e.pointerId, [e.clientX, e.clientY]);
      if (pts.size === 2) { const [a, b] = [...pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) this.zoom = Math.min(2.6, Math.max(.85, this.zoom * d / pinch)); pinch = d; moved = 99; return; }
      moved += Math.hypot(dx, dy); if (this.locked) return; const [, ty] = this.tan(), k = 2 * ty / c.clientHeight * 1.15;
      this.yaw -= dx * k; this.pitch += dy * k; this.vy = this.vy * .5 - dx * k * 30; this.vp = this.vp * .5 + dy * k * 30;
    });
    const up = e => { if (!pts.delete(e.pointerId)) return; pinch = 0; if (!pts.size) { this.held = false; if (e.type === 'pointerup' && moved < 12 && performance.now() - start < 600 && down) this.ontap?.(e.clientX, e.clientY); } };
    c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up);
    c.addEventListener('wheel', e => { e.preventDefault(); this.zoom = Math.min(2.6, Math.max(.85, this.zoom * Math.exp(-e.deltaY * .001))); }, { passive: false });
  }
  endFade() { const f = this.fade; this.zoom = f.push ? 1 : f.z0; this.a = this.b; this.b = null; this.fade = null; if (f.yaw != null) { this.yaw = f.yaw; this.vy = 0; } if (f.pitch != null) this.pitch = f.pitch; f.done(); }
  // A plain version for browsers without WebGL 2: small, slow, and without waves, but playable.
  drawSoft(e) {
    const S = e > .5 && this.b ? this.b : this.a, asp = this.c.clientHeight / Math.max(1, this.c.clientWidth), sig = [S.key, this.yaw.toFixed(3), this.pitch.toFixed(3), this.zoom.toFixed(3), this.tide.toFixed(2), asp.toFixed(3)].join();
    if (sig !== this.sig) { this.sig = sig; this.calm = 0; } else if (++this.calm !== 10) return; // coarse while anything moves, fine once it rests
    const fine = this.calm === 10, W = fine ? Math.min(1100, Math.max(420, this.c.clientWidth)) : 420, H = Math.max(80, Math.round(W * asp));
    if (this.c.width !== W || this.c.height !== H) { this.c.width = W; this.c.height = H; }
    const o = this.out?.width === W && this.out.height === H ? this.out : this.out = this.soft.createImageData(W, H), { f, r, u } = this.basis(), [tx, ty] = this.tan(), T = S.t, w = T.width, h = T.height, P = T.data, D = S.water && S.d ? S.d.data : null, L = this.tide; let U = 0, V = 0;
    const at = (x, y, z) => { U = (.5 + Math.atan2(x, y) / 6.2831853) * w - .5; V = (.5 - Math.asin(z) / 2 / LAT) * h - .5; return (Math.min(h - 1, Math.max(0, Math.round(V))) * w + (Math.round(U) + w) % w) * 4; };
    for (let j = 0, k = 0; j < H; j++) for (let i = 0; i < W; i++, k += 4) {
      const a = ((i + .5) / W * 2 - 1) * tx, b = (1 - (j + .5) / H * 2) * ty; let x = r[0] * a + u[0] * b + f[0], y = r[1] * a + u[1] * b + f[1], z = u[2] * b + f[2]; const n = Math.hypot(x, y, z); x /= n; y /= n; z /= n;
      const p = at(x, y, z); let R = P[p], G = P[p + 1], B = P[p + 2];
      if (fine) { const y0 = Math.min(h - 2, Math.max(0, Math.floor(V))), x0 = Math.floor(U), fx = U - x0, fy = Math.min(1, Math.max(0, V - y0)), q0 = (y0 * w + (x0 + w) % w) * 4, q1 = (y0 * w + (x0 + 1) % w) * 4, s = w * 4, c0 = (1 - fx) * (1 - fy), c1 = fx * (1 - fy), c2 = (1 - fx) * fy, c3 = fx * fy; R = P[q0] * c0 + P[q1] * c1 + P[q0 + s] * c2 + P[q1 + s] * c3; G = P[q0 + 1] * c0 + P[q1 + 1] * c1 + P[q0 + s + 1] * c2 + P[q1 + s + 1] * c3; B = P[q0 + 2] * c0 + P[q1 + 2] * c1 + P[q0 + s + 2] * c2 + P[q1 + s + 2] * c3; }
      if (D && z < 0) { const sz = HGT[D[p]]; if (sz < L) { const q = Math.exp(-(L - sz) / Math.max(.06, -z) * .3), F = .03 + .97 * (1 + z) ** 5, m = at(x, y, -z + .01), lt = S.light ?? 1; R = (R * q * .8 + 14 * lt * (1 - q)) * (1 - F) + P[m] * F; G = (G * q + 66 * lt * (1 - q)) * (1 - F) + P[m + 1] * F; B = (B * q + 72 * lt * (1 - q)) * (1 - F) + P[m + 2] * F; } }
      o.data[k] = R; o.data[k + 1] = G; o.data[k + 2] = B; o.data[k + 3] = 255;
    }
    this.soft.putImageData(o, 0, 0);
  }
  loop(now) {
    requestAnimationFrame(t => this.loop(t)); if (this.dead || !this.a || this.paused || document.hidden) { this.last = now; return; }
    const raw = (now - this.last) / 1000, dt = Math.min(.05, raw); this.last = now; this.time += dt;
    // settle on a drawing size the phone can hold
    // (moments spent loading or walking say nothing about that; and what was given up for one slow moment is tried again later)
    if (this.busy || this.fade || raw > .12) this.calm = 0; else if ((this.calm = (this.calm || 0) + raw) > .8) {
      this.avg = (this.avg ?? .016) * .96 + raw * .04; this.good = this.avg < .0185 ? (this.good || 0) + raw : 0;
      if (this.avg > .024 && this.scale > .55) { this.top = this.tried ? this.scale * .9 : this.top; this.tried = false; this.scale *= .9; this.avg = .018; this.good = 0; }
      else if (this.good > 5 && this.scale * 1.1 <= (this.top ?? 1) + .01) { this.scale = Math.min(1, this.scale * 1.1); this.good = 0; this.tried = true; }
    }
    if (this.held || this.fade) this.sweep = null; if (this.sweep) { const w = this.sweep; w.t = Math.min(1, w.t + dt / w.T); this.yaw = w.from + w.d * w.t * w.t * (3 - 2 * w.t); this.pitch *= 1 - Math.min(1, dt * 2); if (w.t >= 1) this.sweep = null; }
    if (!this.held) { const k = Math.exp(-dt * 5); this.yaw += this.vy * dt; this.pitch += this.vp * dt; this.vy *= k; this.vp *= k; }
    this.pitch = Math.max(-.72, Math.min(.72, this.pitch));
    const slew = (a, b, s) => Math.abs(b - a) < s ? b : a + Math.sign(b - a) * s;
    this.tide = slew(this.tide, this.tideGoal, dt * (this.tideSpeed ?? .9)); this.wind += (this.windGoal - this.wind) * Math.min(1, dt * .8); this.hour += (this.hourGoal - this.hour) * Math.min(1, dt * .25);
    // stone dries slowly once the sea has left it
    if (this.tideGoal < this.tide - .02 && this.wet[0] < this.tide) this.wet = [this.tide, 1]; else if (this.tide > this.wet[0]) this.wet[0] = this.tide; if (this.tide <= this.tideGoal + .02) this.wet[1] = Math.max(.35, this.wet[1] - dt / 150);
    if (this.soft) { const e = this.fade ? Math.min(1, (now - this.fade.t0) / this.fade.ms) : 0; if (e >= 1) this.endFade(); this.drawSoft(e); this.onframe?.(dt); return; }
    const gl = this.gl, c = this.c, dpr = Math.min(devicePixelRatio || 1, 2) * this.scale, W = Math.max(2, Math.round(c.clientWidth * dpr)), H = Math.max(2, Math.round(c.clientHeight * dpr));
    if (c.width !== W || c.height !== H) { c.width = W; c.height = H; } gl.viewport(0, 0, W, H);
    let mix = 0, zoom = this.zoom;
    if (this.fade) {
      const f = this.fade, k = Math.min(1, (now - f.t0) / f.ms), e = k * k * (3 - 2 * k); mix = e; if (f.push) this.zoom = f.z0 * (1 + f.push * Math.sin(Math.min(1, k * 1.0) * Math.PI) * .5);
      if (k >= 1) { mix = 0; this.endFade(); }
    }
    const { f, r, u } = this.basis(), [tx, ty] = this.tan(), A = this.a, B = this.b || A, U = this.u; void zoom;
    gl.uniformMatrix3fv(U.cam, false, [...r, ...u, ...f]); gl.uniform2f(U.tf, tx, ty); gl.uniform1f(U.time, this.time % 1000); gl.uniform1f(U.mixAB, mix); gl.uniform1f(U.sharp, .17); gl.uniform2f(U.px, 1 / A.w, 1 / A.h);
    const bind = (i, t) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); };
    bind(0, A.t); bind(1, A.d || A.t); bind(2, B.t); bind(3, B.d || B.t); bind(4, (A.light ?? 1) < .7 ? this.dusk : this.day); bind(5, (B.light ?? 1) < .7 ? this.dusk : this.day); bind(6, this.wv); bind(9, A.m || A.t); bind(10, B.m || B.t); bind(7, (A.light ?? 1) < .7 ? this.sdusk : this.sday); bind(8, (B.light ?? 1) < .7 ? this.sdusk : this.sday);
    const at = S => { const s = S.sun || [0, 0, 1], k = Math.max(0, f[0] * s[0] + f[1] * s[1] + f[2] * s[2]); return S.water ? 1.04 - .20 * k ** 6 : 1; }; const goal = at(A) * (1 - mix) + at(B) * mix; this.exp = (this.exp ?? goal) + (goal - (this.exp ?? goal)) * Math.min(1, dt * 2.2); gl.uniform1f(U.expo, this.exp);
    for (const [S, e, w, s, h] of [[A, U.ea, U.wa, U.sunA, U.ta], [B, U.eb, U.wb, U.sunB, U.tb]]) { gl.uniform4f(h, this.hour, this.wet[0], this.wet[1], 0); gl.uniform3f(e, ...S.eye); gl.uniform4f(w, this.tide, this.wind, S.light ?? 1, S.water && S.d ? 1 : 0); gl.uniform3f(s, ...(S.sun || [0, 0, 1])); }
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    if (A.petals && !this.still) { const u = this.pu; gl.useProgram(this.pp); gl.bindVertexArray(this.none); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.uniformMatrix3fv(u.cam, false, [...r, ...this.basis().u, ...f]); gl.uniform2f(u.tf, tx, ty); gl.uniform3f(u.eye, ...A.eye); gl.uniform1f(u.time, this.time % 5000); gl.uniform1f(u.high, H); gl.uniform1f(u.gust, 0); gl.uniform1i(u.aux, 1); gl.uniform1f(u.lit, ((A.light ?? 1) < .7 ? .55 : 1) * (1 - mix)); if (mix < .5) gl.drawArrays(gl.POINTS, 0, A.petals); gl.disable(gl.BLEND); gl.bindVertexArray(null); gl.useProgram(this.p); }
    this.onframe?.(dt);
  }
}
