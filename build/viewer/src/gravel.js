// The gravel drives, one look for the painted ground near the house (main.js) and the strips further out (estate.js).
// drive.png (work/estate.py), box metres x0,y0,x1,y1 in land.json "drive": R = metres inside the gravel's edge (128 = the edge, 40 a metre), G = metres from the
// middle of the lane (100 a metre), B = metres outside the courts and the forecourt (128 = their edge, 40 a metre): wheel tracks and the crown between them stop there. Distances stay straight between texels, so the edge is sharp close up.
export const driveGLSL = b => `uniform sampler2D dm;
  vec4 drv(vec2 p){ vec2 u=(p-vec2(${b[0].toFixed(2)},${b[1].toFixed(2)}))/vec2(${(b[2] - b[0]).toFixed(2)},${(b[3] - b[1]).toFixed(2)}); if(u.x<.002||u.y<.002||u.x>.998||u.y>.998) return vec4(-9.,9.,-9.,0.); vec3 t=textureLod(dm,u,0.).rgb*255.; return vec4((t.r-128.)/40.,t.g/100.,(t.b-128.)/40.,1.); }
  vec2 drvDir(vec2 p,vec3 k){ vec2 g=vec2(dot(k,drv(p+vec2(.3,0.)).xyz-drv(p-vec2(.3,0.)).xyz),dot(k,drv(p+vec2(0.,.3)).xyz-drv(p-vec2(0.,.3)).xyz)); float l=length(g); return l<.05?vec2(0.):g/l; } // the way a distance grows; k picks the channel
  vec2 drvAway(vec2 p,float d,float w){ return p+drvDir(p,vec3(1.,0.,0.))*((d>0.?max(d,w):min(d,-w))-d); }\n`; // the spot w metres clear of the edge, on the same side: the land-cover picture is blurred across it
export const gravelGLSL = `uniform sampler2D vd,vn;
  float gH(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5); } float gN(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(gH(i),gH(i+vec2(1,0)),f.x),mix(gH(i+vec2(0,1)),gH(i+1.),f.x),f.y); }
  vec3 gD(sampler2D t,vec2 p){ return texture2D(t,p).rgb/max(textureLod(t,p,10.).rgb,vec3(.02)); }
  float gEdge(vec2 p,float d){ float e=d+(gN(p*2.3)-.5)*.16+(gN(p*11.)-.5)*.07, w=max(fwidth(d)*.7,.012); return smoothstep(-w,w,e); } // 1 on the gravel
  // tint: the gravel's colour, green: the grass beside it. lat: metres from the middle of the lane. n.xy: bump, n.z: how much of it is grass
  vec3 gravel(vec2 p,vec3 tint,vec3 green,float d,float lat,float trk,sampler2D fine,sampler2D leaf,out vec3 n){
    // two sorts, as the drone films show them (photos/Flyover videos): golden gravel on the courts and the round drive, wheel lines paler; dark packed wheel tracks with a crown of loose grey chippings on the other drives
    float a=gN(p*1.1)*.6+gN(p*4.7)*.4, big=gN(p*.16), sand=smoothstep(.06,.14,tint.r-tint.b), line=gN(vec2(lat*9.,gN(p*.12)*3.)), rut=trk*exp(-pow((lat-.80+(a-.5)*.14)/mix(.42,.34,sand),2.));
    vec3 loose=mix(gD(vd,p*.62),gD(vd,p*.171+.37),.3), packed=mix(vec3(1.),gD(fine,p*.5),.7);
    float worn=max(rut,(1.-trk)*exp(-pow(lat/1.7,2.))*(.35+.65*line)*.8); // across a court only the line that is driven shows
    vec3 c=tint*(.84+.3*big)*mix(loose,packed*mix(vec3(.70,.70,.69),vec3(1.24,1.25,1.29),sand),worn*.85);
    c*=mix(vec3(1.),vec3(.80,.76,.70),sand*(1.-worn)*smoothstep(.50,.75,gN(p*.33+3.)*.65+gN(p*1.3)*.35)); // damp and washed patches
    float mid=trk*(1.-smoothstep(.26,.50,lat+(a-.5)*.30)); c*=mix(vec3(1.),loose*1.5,mid*(1.-sand)*.9);
    float g=mid*smoothstep(.62,.78,gN(p*.5+7.)*.5+gN(p*5.3)*.5)*.7*(1.-sand); // a little moss and grass on the crown, never on the golden gravel
    g=max(g,(1.-smoothstep(.05,.55,d))*smoothstep(.60,.72,gN(p*3.1+3.)*.5+gN(p*9.)*.5)*.8); // weeds creeping in from the verge
    c=mix(c,green*mix(vec3(1.),gD(leaf,p*.6),.9)*.92,g); c=mix(c,vec3(.075,.055,.035)*loose,(1.-smoothstep(.02,.24,d+(a-.5)*.2))*.6); // bare earth along the edge
    n=vec3((texture2D(vn,p*.62).xy*2.-1.)*(1.-.65*worn)*(1.-g),g); return c; }\n`;
