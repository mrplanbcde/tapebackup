/* TapeBackup.org: HPE MSL2024 tape library in 3D, drawn with ASCII characters. No dependencies (WebGL2).

   How it works, per frame:
     1. build()   the scene as instanced boxes and cylinders, a pure function of (cycle, step, progress)
     2. shadow    depth pass from the light
     3. scene     lit render at 2x4 samples per character cell
     4. match     per cell, pick the ASCII character (32..126) whose ink best matches those 8 samples
     5. present   draw the chosen characters from a font atlas, in the cell's colour
   Units are centimetres. Front of the library is +z, its left magazine is -x. The outside size, slot and
   drive counts follow HPE's documents; the robot and the inside layout are an illustration. */
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var canvas = $("scene"), gl = canvas.getContext("webgl2", { antialias: false, alpha: false, powerPreference: "high-performance" });
  if (!gl || !gl.getExtension("EXT_color_buffer_float") && false) { document.body.classList.add("no-gl"); return; }

  /* ---------- small helpers ---------- */
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function lerp(a, b, p) { return a + (b - a) * p; }
  function ease(p) { p = clamp(p, 0, 1); return p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; }
  function part(p, a, b) { return clamp((p - a) / (b - a), 0, 1); }
  function mul(a, b) { var o = new Float32Array(16); for (var c = 0; c < 4; c++) for (var r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; }
  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
  function norm(a) { var l = Math.sqrt(dot(a, a)) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }
  function lookAt(e, t) { var z = norm(sub(e, t)), x = norm(cross([0, 1, 0], z)), y = cross(z, x); return new Float32Array([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, e), -dot(y, e), -dot(z, e), 1]); }
  function persp(f, a, n, r) { var t = 1 / Math.tan(f / 2); return new Float32Array([t / a, 0, 0, 0, 0, t, 0, 0, 0, 0, (r + n) / (n - r), -1, 0, 0, 2 * r * n / (n - r), 0]); }
  function ortho(s, n, f) { return new Float32Array([1 / s, 0, 0, 0, 0, 1 / s, 0, 0, 0, 0, -2 / (f - n), 0, 0, 0, -(f + n) / (f - n), 1]); }

  /* ---------- shaders ---------- */
  function program(vs, fs) {
    var p = gl.createProgram();
    [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]].forEach(function (s) {
      var o = gl.createShader(s[0]); gl.shaderSource(o, "#version 300 es\nprecision highp float;precision highp int;\n" + s[1]); gl.compileShader(o);
      if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o);
    });
    gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    var u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (var i = 0; i < n; i++) { var q = gl.getActiveUniform(p, i).name; u[q] = gl.getUniformLocation(p, q); }
    return { p: p, u: u };
  }
  var VS = "layout(location=0)in vec3 P;layout(location=1)in vec3 N;layout(location=2)in vec4 A;layout(location=3)in vec4 B;layout(location=4)in vec4 C;layout(location=5)in vec4 D;layout(location=6)in vec4 K;layout(location=7)in vec4 S;uniform mat4 VP;" +
    "out vec3 w;out vec3 n;out vec3 l;out vec3 ln;flat out vec4 k;flat out vec4 s;void main(){mat4 M=mat4(A,B,C,D);vec4 q=M*vec4(P,1.);w=q.xyz;n=normalize(mat3(M)*(N/max(S.xyz*S.xyz,1e-4)));l=P*S.xyz;ln=N;k=K;s=S;gl_Position=VP*q;}";
  var DEPTH = program(VS, "void main(){}");
  var SCENE = program(VS, [
    "in vec3 w;in vec3 n;in vec3 l;in vec3 ln;flat in vec4 k;flat in vec4 s;out vec4 o;",
    "uniform vec3 eye;uniform vec3 sun;uniform mat4 LVP;uniform sampler2D sh;uniform float T;",
    "float shade(){vec4 q=LVP*vec4(w+n*.25,1.);vec3 c=q.xyz*.5+.5;if(any(lessThan(c,vec3(0)))||any(greaterThan(c,vec3(1))))return 1.;float r=0.;vec2 t=1./vec2(textureSize(sh,0));",
    " for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)r+=texture(sh,c.xy+vec2(i,j)*t).r<c.z-.0015?0.:1.;return r/9.;}",
    "void main(){vec3 N=normalize(n),V=normalize(eye-w),c=k.rgb;float d=length(eye-w),e=0.;int t=int(k.a+.5);vec3 h=s.xyz*.5;",
    // t: 0 box, 1 barcode label, 2 reel, 3 moving tape, 4 floor, 5 display, 6 vents, 7 light, 8 circuit board, 9 cylinder
    " if(t==7){o=vec4(c*(.75+.25*sin(T*3.+s.w)),1);return;}",
    " if(t==4){vec2 g=abs(fract(w.xz/12.)-.5);float f=smoothstep(.47,.5,max(g.x,g.y))*exp(-length(w.xz)/95.);o=vec4(c*f*.55*(.45+.55*shade()),1);return;}",
    " if(t==5){float r=fract((l.y+h.y)/s.y*4.);float a=floor((l.x+h.x)*3.);float on=step(.35,r)*step(.3,fract(sin(a*12.9+floor((l.y+h.y)/s.y*4.)*78.2+floor(T*2.))*43758.5));o=vec4(c*(.22+.8*on),1);return;}",
    " if(t==1)c*=ln.y>.5||abs(ln.x)>.5||abs(ln.z)>.5?.35+.65*step(.42,fract(sin(floor((abs(ln.x)>.5?l.z:l.x)*6.)*91.7)*437.5)):1.;",
    " if(t==2&&abs(ln.y)>.5){float r=length(l.xz),a=atan(l.z,l.x);float st=smoothstep(.72,1.,cos(a*3.));c=c*(.55+.25*step(.5,fract(r*2.2)))+vec3(.85,.72,.6)*st*.55;}",
    " if(t==3){float m=step(.62,fract(l.z*.55-s.w));c=c*.8+vec3(1.,.75,.45)*m;e=.35*m;}",
    " if(t==6)c*=.45+.55*step(.5,fract((abs(ln.z)>.5?l.x:l.z)*.9));",
    " if(t==8)c*=.6+.7*step(.72,fract(sin(dot(floor(l.xz*1.3),vec2(12.9,78.2)))*43758.5));",
    " float dif=max(dot(N,sun),0.)*shade(),sky=.5+.5*N.y,rim=pow(1.-max(dot(N,V),0.),3.),sp=pow(max(dot(N,normalize(sun+V)),0.),28.)*shade();",
    " vec3 r=c*(.07+.15*sky+.62*dif)+c*e+vec3(.3,.55,.65)*rim*.12+vec3(sp*.25);",
    // light the box edges so shapes read clearly as characters
    " if(t!=9&&t!=2&&t!=3){vec3 q=h-abs(l);float z=clamp(d*.0042,.05,.5);vec3 m=step(q,vec3(z));float ed=m.x*m.y+m.y*m.z+m.x*m.z;if(min(s.x,min(s.y,s.z))>z*1.2&&ed>0.)r=r*1.2+c*.5+vec3(.06,.08,.09);}",
    " r*=mix(1.,.35,smoothstep(90.,230.,d));o=vec4(r,1);}"].join("\n"));
  var QUAD = "void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0,1);}";
  var MATCH = program(QUAD, [
    "uniform sampler2D src;uniform sampler2D ink;out vec4 o;",
    "void main(){ivec2 c=ivec2(gl_FragCoord.xy);float L[8];vec3 a=vec3(0);float m=0.,sum=0.,lo=1.,av=0.;",
    " for(int i=0;i<8;i++){vec3 p=texelFetch(src,c*ivec2(2,4)+ivec2(i&1,i>>1),0).rgb;float v=clamp(pow(dot(p,vec3(.3,.55,.25))*1.25,.9),0.,1.);L[i]=v;m=max(m,v);lo=min(lo,v);av+=v/8.;a+=p*(v+.001);sum+=v+.001;}",
    " a/=sum;if(m<.035){o=vec4(0);return;}",
    " vec3 h=a/max(max(a.r,a.g),max(a.b,.02));vec3 ink3=mix(h,vec3(1),.12*m)*(.34+.66*smoothstep(.02,.72,m));",
    // flat area: classic light-to-dark ramp  . : - = + * o # % @
    " if(m-lo<.3*m){int R[11]=int[11](0,14,26,13,29,11,10,79,3,5,32);int g=R[clamp(int(av*12.5),0,10)];o=vec4(ink3,float(g)/255.);return;}",
    " for(int i=0;i<8;i++)L[i]=pow(L[i]/m,1.8)*m;",
    " vec4 A=vec4(L[0],L[1],L[2],L[3]),B=vec4(L[4],L[5],L[6],L[7]);float best=1e9;int g=0;",
    " for(int i=0;i<95;i++){vec4 x=A-texelFetch(ink,ivec2(0,i),0),y=B-texelFetch(ink,ivec2(1,i),0);float e=dot(x,x)+dot(y,y);if(e<best){best=e;g=i;}}",
    " o=vec4(ink3,float(g)/255.);}"].join("\n"));
  var SHOW = program(QUAD, [
    "uniform sampler2D cells;uniform sampler2D font;uniform ivec2 cell;out vec4 o;",
    "void main(){ivec2 p=ivec2(gl_FragCoord.xy),c=p/cell,q=p-c*cell;vec4 v=texelFetch(cells,c,0);int g=int(v.a*255.+.5);q.y=cell.y-1-q.y;",
    " float a=texelFetch(font,ivec2(g%16,g/16)*cell+q,0).r;vec2 u=gl_FragCoord.xy/vec2(textureSize(cells,0)*cell)-.5;",
    " o=vec4(vec3(.035,.071,.09)*(1.-dot(u,u)*.9)+v.rgb*.04+v.rgb*a,1);}"].join("\n"));

  /* ---------- meshes and instances ---------- */
  function mesh(v, max) {
    var vao = gl.createVertexArray(); gl.bindVertexArray(vao);
    var b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(v), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 24, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 24, 12);
    var i = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, i); gl.bufferData(gl.ARRAY_BUFFER, max * 96, gl.DYNAMIC_DRAW);
    for (var a = 0; a < 6; a++) { gl.enableVertexAttribArray(2 + a); gl.vertexAttribPointer(2 + a, 4, gl.FLOAT, false, 96, a * 16); gl.vertexAttribDivisor(2 + a, 1); }
    return { vao: vao, buf: i, n: v.length / 6, data: new Float32Array(max * 24), c: 0, max: max };
  }
  var cube = [];
  [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]].forEach(function (n) {
    var u = n[0] ? [0, 1, 0] : [1, 0, 0], v = cross(n, u);
    [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]].forEach(function (q) { for (var i = 0; i < 3; i++) cube.push((n[i] + u[i] * q[0] + v[i] * q[1]) / 2); cube.push(n[0], n[1], n[2]); });
  });
  var cyl = [], SEG = 44;
  for (var s0 = 0; s0 < SEG; s0++) {
    var a0 = s0 / SEG * 6.28318, a1 = (s0 + 1) / SEG * 6.28318, x0 = Math.cos(a0), z0 = Math.sin(a0), x1 = Math.cos(a1), z1 = Math.sin(a1);
    [[x0, -1, z0], [x0, 1, z0], [x1, 1, z1], [x0, -1, z0], [x1, 1, z1], [x1, -1, z1]].forEach(function (q) { cyl.push(q[0] / 2, q[1] / 2, q[2] / 2, q[0], 0, q[2]); });
    [1, -1].forEach(function (y) { [[0, 0], [x0, z0], [x1, z1]].forEach(function (q) { cyl.push(q[0] / 2, y / 2, q[1] / 2, 0, y, 0); }); });
  }
  var BOX = mesh(cube, 900), CYL = mesh(cyl, 120);
  function add(m, x, y, z, sx, sy, sz, col, type, ry, prm, rz) {
    if (m.c >= m.max || sx <= 0.001 || sy <= 0.001 || sz <= 0.001) return;
    var d = m.data, o = m.c++ * 24, c = Math.cos(ry || 0), s = Math.sin(ry || 0), C = Math.cos(rz || 0), Z = Math.sin(rz || 0);
    // yaw * roll * scale
    d[o] = c * C * sx; d[o + 1] = Z * sx; d[o + 2] = -s * C * sx; d[o + 3] = 0;
    d[o + 4] = -c * Z * sy; d[o + 5] = C * sy; d[o + 6] = s * Z * sy; d[o + 7] = 0;
    d[o + 8] = s * sz; d[o + 9] = 0; d[o + 10] = c * sz; d[o + 11] = 0;
    d[o + 12] = x; d[o + 13] = y; d[o + 14] = z; d[o + 15] = 1;
    d[o + 16] = col[0]; d[o + 17] = col[1]; d[o + 18] = col[2]; d[o + 19] = type || 0; d[o + 20] = sx; d[o + 21] = sy; d[o + 22] = sz; d[o + 23] = prm || 0;
  }
  function box(x, y, z, a, b, c, col, t, ry, prm, rz) { add(BOX, x, y, z, a, b, c, col, t, ry, prm, rz); }
  function rod(x, y, z, r, h, col, t, ry, prm) { add(CYL, x, y, z, r * 2, h, r * 2, col, t === undefined ? 9 : t, ry, prm); }

  /* ---------- the story ---------- */
  var STEPS = [
    ["intro", 5, "A 2U tape library: 24 slots, one robot, one LTO-9 drive"], ["lid", 3.5, "Lid off"],
    ["inventory", 6, "The robot scans the barcode on every cartridge"], ["unlock", 2, "The operator unlocks the mail slot"],
    ["insert", 4, "A new 18 TB LTO-9 cartridge goes into slot 1"], ["close", 2, "The mail slot closes and locks"],
    ["goto", 1.8, "The robot moves to slot 1"], ["scan", 1.8, "Barcode @ read: LTO-9 data"], ["pick", 2.4, "The gripper pulls the cartridge onto the robot"],
    ["carry", 3, "The robot carries it to the drive"], ["load", 3, "The drive takes the cartridge and reads its memory chip"],
    ["thread", 4.5, "The leader pin pulls the tape past the head to the second reel"], ["write", 24, "Writing: 32 channels, 280 passes, 300 MB/s"],
    ["rewind", 3.5, "Job done. The drive rewinds the tape"], ["unthread", 2.4, "The leader pin parks back in the cartridge"],
    ["eject", 2.4, "The robot takes the cartridge back"], ["return", 2.6, "It moves to storage slot #"], ["store", 2.2, "Stored in slot #"],
    ["done", 5, "The tape is offline: no power, no network path to it"]
  ], IDX = {}; STEPS.forEach(function (s, i) { IDX[s[0]] = i; });
  var S = { cycle: 0, step: 0, t: 0, p: 0, clock: 0 }, HOMES = [8, 17, 14], LOOP = IDX.inventory;
  function is(n) { return STEPS[S.step][0] === n; }
  function within(a, b) { return S.step >= IDX[a] && S.step <= IDX[b]; }
  function home() { return HOMES[S.cycle % 3]; }
  function barcode() { return "TB" + ("000" + (31 + S.cycle)).slice(-4) + "L9"; }

  /* ---------- geometry of the library ---------- */
  var MX = 15.9, BZ = [29.3, 17.7, 6.1, -5.5], TY = [6.9, 4.4, 1.9], DY = 6.2, SEATZ = -19.8, TAKEZ = -30.9, ROBD = -7.2;
  function bayOf(n) { var i = n - 1; return { side: i < 12 ? -1 : 1, bay: Math.floor(i % 12 / 3), tier: i % 3 }; }
  var STEEL = [0.36, 0.47, 0.53], DARK = [0.13, 0.2, 0.24], TEAL = [0.16, 0.5, 0.62], TEALD = [0.1, 0.33, 0.42], ORANGE = [1, 0.5, 0.13], TAPE = [0.5, 0.35, 0.26], WHITE = [0.85, 0.92, 0.95], GREEN = [0.25, 1, 0.55], RED = [1, 0.2, 0.15], BLUE = [0.35, 0.75, 0.95];

  function robotZ() {
    var park = BZ[1], h = BZ[bayOf(home()).bay];
    switch (STEPS[S.step][0]) {
      case "inventory": var q = S.p * 5; if (q >= 4) return lerp(BZ[3], park, ease(q - 4)); var n = Math.floor(q); return n > 2 ? BZ[3] : lerp(BZ[n], BZ[n + 1], ease(part(q - n, 0.55, 1)));
      case "goto": return lerp(park, BZ[0], ease(S.p)); case "scan": case "pick": return BZ[0];
      case "carry": return lerp(BZ[0], ROBD, ease(S.p)); case "return": return lerp(ROBD, h, ease(S.p)); case "store": return h;
      case "done": return lerp(h, park, ease(part(S.p, 0.05, 0.5)));
      default: return within("load", "eject") ? ROBD : park;
    }
  }
  function robotY() {
    var ty = TY[bayOf(home()).tier];
    if (is("inventory")) return TY[Math.floor(S.p * 15) % 3];
    if (within("goto", "pick")) return TY[0]; if (is("carry")) return lerp(TY[0], DY, ease(S.p)); if (within("load", "eject")) return DY;
    if (is("return")) return lerp(DY, ty, ease(S.p)); if (is("store")) return ty; return 4.4;
  }
  function mailOut() { return is("unlock") ? ease(part(S.p, 0.2, 1)) : is("insert") ? 1 : is("close") ? 1 - ease(part(S.p, 0, 0.8)) : 0; }
  // share of the tape that is on the drive's own reel, and the running direction
  function tape() {
    if (!is("write")) return { f: 0, dir: is("rewind") ? -1 : 0 };
    var q = S.p * 8, n = Math.min(7, Math.floor(q)), r = q - n; return { f: n % 2 ? 1 - r : r, dir: n % 2 ? -1 : 1 };
  }

  function cartridge(x, y, z, ry, col, hero) { // closed cartridge: shell, label, hub
    box(x, y, z, 10.2, 2.1, 10.3, col, 0, ry); if (hero) { box(x, y + 1.08, z + 1.4, 7.4, 0.08, 4.4, WHITE, 1, ry); rod(x, y + 1.08, z - 2.6, 1.6, 0.1, DARK); }
  }
  function openCartridge(x, y, z, top) { // cutaway: walls only, so the reel shows
    box(x, y - 1, z, 10.2, 0.14, 10.5, ORANGE); box(x - 5.05, y, z + 0.8, 0.16, 2, 8.9, ORANGE); box(x + 5.05, y, z, 0.16, 2, 10.5, ORANGE); box(x, y, z + 5.2, 10.2, 2, 0.16, ORANGE); box(x + 0.6, y, z - 5.2, 8.9, 2, 0.16, ORANGE);
    if (top > 0) box(x, y + 1 + (1 - top) * 5, z, 10.2 * top, 0.14, 10.5 * top, ORANGE);
  }
  function reel(x, y, z, r, a) {
    rod(x, y - 0.75, z, 4.75, 0.12, [0.25, 0.33, 0.37]); rod(x, y, z, r, 1.27, TAPE, 2, a); rod(x, y + 0.05, z, 1.75, 1.4, WHITE);
    for (var i = 0; i < 6; i++) { var t = a + i * 1.0472; box(x + Math.cos(t) * 1.15, y + 0.85, z - Math.sin(t) * 1.15, 1, 0.3, 0.28, DARK, 0, t); }
  }
  function angle(which) {
    if (is("write")) { var f = tape().f; return 30 * Math.sqrt(0.12 + (which ? f : 1 - f)) * (which ? 1 : -1); }
    if (is("thread")) return 7 * ease(part(S.p, 0.6, 1)); if (is("rewind")) return -30 * ease(S.p); if (is("unthread")) return -4 * ease(S.p); return 0;
  }
  var HUB = 2.1, FULL = 4.55;
  function packs() { var f = tape().f, a = HUB * HUB, b = FULL * FULL - a; return [Math.sqrt(a + (1 - f) * b), Math.sqrt(a + f * b) + (within("write", "rewind") ? 0.15 : 0)]; }
  function tapePath() { var r = packs(); return [[-r[0] * 0.97, SEATZ - r[0] * 0.2], [-4.85, SEATZ - 4.6], [-5.9, -25.2], [-6.35, -26.2], [-6.35, -27.4], [-5.9, -28.4], [-r[1] * 0.98 - 0.6, TAKEZ + 1.6], [-r[1] * 0.98, TAKEZ + 0.4]]; }

  function build() {
    BOX.c = CYL.c = 0;
    var i, j, t = S.clock, out = mailOut(), rz = robotZ(), ry = robotY(), tp = tape(), new_ = barcode(), hm = bayOf(home()), a;
    // room and rack
    box(0, -64, 0, 520, 0.2, 520, [0.3, 0.62, 0.75], 4);
    [[-25.4, 34], [25.4, 34], [-25.4, -36], [25.4, -36]].forEach(function (q) { box(q[0], -26, q[1], 2.4, 76, 2.4, DARK, 6); });
    for (i = 0; i < 6; i++) { var yy = -5.2 - i * 9.4; box(0, yy, -1, 46, 8.6, 70, [0.09, 0.14, 0.17]); box(0, yy, 34.4, 44, 7, 0.6, DARK, 6); for (j = 0; j < 7; j++) if (Math.sin(t * (3 + j) + i * 7 + j * 2.3) > 0) box(-19 + j * 1.5, yy + 2.4, 35, 0.6, 0.6, 0.4, j % 3 ? GREEN : BLUE, 7, 0, j); }
    // chassis
    box(0, 0, 0, 44.4, 0.4, 73.7, DARK); box(-22, 4.35, 0, 0.4, 8.7, 73.7, STEEL); box(22, 4.35, 0, 0.4, 8.7, 73.7, STEEL); box(0, 4.35, -36.7, 44.4, 8.7, 0.4, STEEL, 6);
    // front: rack ears, operator panel, right magazine bezel
    [-23.6, 23.6].forEach(function (x) { box(x, 4.35, 36.9, 3.2, 8.7, 0.6, STEEL); rod(x, 7, 37.3, 0.5, 0.6, WHITE); });
    box(0, 4.35, 36.9, 20.4, 8.7, 0.9, TEALD); box(0, 5.3, 37.45, 13, 4.2, 0.3, [0.2, 0.9, 0.5], 5);
    [-6, -2, 2, 6].forEach(function (x, n) { box(x, 1.7, 37.5, 2.4, 1.1, 0.4, STEEL); });
    [GREEN, ORANGE, RED].forEach(function (c, n) { if (n === 0 || is("intro") && S.p < 0.4) box(8.3, 6.8 - n * 1.5, 37.5, 0.7, 0.7, 0.4, c, 7, 0, n); });
    box(MX, 4.35, 36.9, 11.4, 8.7, 0.9, TEAL); box(MX, 4.35, 37.6, 7, 1, 0.9, STEEL);
    // lid
    if (within("intro", "lid")) { var up = is("lid") ? ease(S.p) : 0; box(0, 8.9 + up * 46, -up * 30, 44.6 * (1 - 0.0 * up), 0.35, 74, STEEL, 6, 0, 0, up * 0.5); if (is("intro")) { box(0, 9.15, 10, 20, 0.1, 9, TEALD); } }
    // magazines and cartridges
    for (var side = -1; side <= 1; side += 2) for (i = 0; i < 4; i++) {
      var mail = side < 0 && i === 0, dz = mail ? out * 14 : 0, z = BZ[i] + dz, x = side * MX;
      box(x, 0.45, z, 11.2, 0.3, 11.3, TEALD); box(x + side * 5.5, 4.2, z, 0.2, 7.6, 11.3, TEALD); box(x, 4.2, z - 5.6, 11.2, 7.6, 0.2, TEALD); if (mail) box(x, 4.2, z + 5.6, 11.2, 7.6, 0.2, TEALD);
      for (j = 0; j < 3; j++) {
        if (j) box(x + side * 4.6, TY[j] + 1.2, z, 1.6, 0.14, 11, TEAL); // shelf lips
        var slot = (side < 0 ? 0 : 12) + i * 3 + j + 1, h = HOMES.indexOf(slot), full = slot > 3 && (h < 0 || h < S.cycle % 3);
        if (full && j === 0) { rod(x, TY[0] + 1.1, z - 2.4, 1.7, 0.14, DARK); rod(x, TY[0] + 1.15, z - 2.4, 0.7, 0.2, WHITE); box(x, TY[0] + 1.08, z + 2.6, 6.6, 0.1, 2.6, WHITE, 1); }
        if (full) { cartridge(x, TY[j], z, 0, slot === 24 ? [0.75, 0.8, 0.82] : j % 2 ? [0.17, 0.42, 0.53] : [0.14, 0.36, 0.46]); box(x - side * 5.16, TY[j], z, 0.08, 1.2, 7.5, WHITE, 1); }
      }
      if (mail) { box(x, 4.35, z + 7.6, 11.4, 8.7, 0.9, TEAL); box(x, 4.35, z + 8.3, 7, 1, 0.9, out > 0.05 ? ORANGE : STEEL); }
    }
    // robot: rails, belt, sled, lift, gripper
    [-9.2, 9.2].forEach(function (x) { box(x, 0.9, 11, 0.5, 0.6, 49, STEEL); });
    for (i = 0; i < 24; i++) box(-9.2, 1.3, 35 - i * 2 - ((rz % 2) + 2) % 2, 0.7, 0.25, 0.5, DARK);
    box(0, 1.2, rz, 18.6, 0.7, 11.4, STEEL); [[-8.4, -5], [8.4, -5], [-8.4, 5], [8.4, 5]].forEach(function (q) { rod(q[0], 4.6, rz + q[1], 0.35, 7, WHITE); rod(q[0], 1.2, rz + q[1], 1, 1.2, DARK); });
    box(0, ry - 1.35, rz, 15.6, 0.4, 10.6, TEAL); box(0, ry - 0.4, rz + 5.6, 11, 1.4, 0.5, TEAL);
    var reach = 0, dir = 0; // gripper jaws follow the cartridge
    if (is("pick")) { reach = Math.sin(part(S.p, 0, 0.95) * 3.1416) * 7; dir = -1; } else if (is("store")) { reach = Math.sin(part(S.p, 0, 0.95) * 3.1416) * 7; dir = hm.side; }
    [-1, 1].forEach(function (s) { box(dir * reach, ry, rz + s * 5.7, 7, 0.7, 0.5, ORANGE); });
    box(0, ry + 0.2, rz + 6.3, 2.2, 1.4, 1, DARK); // barcode reader
    if (is("inventory") && S.p < 0.8 && (S.p * 5) % 1 < 0.6 || is("scan")) { var sw = Math.sin(t * 9) * 4; box(-7.6, ry, rz + sw, 5.6, 0.16, 0.2, RED, 7); if (!is("scan")) box(7.6, ry, rz - sw, 5.6, 0.16, 0.2, RED, 7); }

    // the new cartridge
    var q, cx = null, cy = 0, cz = 0, yaw = 0;
    if (is("insert")) { q = S.p; a = ease(part(q, 0, 0.5)); cx = lerp(18, -2, a); cy = lerp(26, TY[0], a); cz = lerp(74, BZ[0] + 14, a); yaw = lerp(1.6, 0, a); cx = lerp(cx, -MX, ease(part(q, 0.55, 0.95))); }
    else if (within("close", "scan")) { cx = -MX; cy = TY[0]; cz = BZ[0] + out * 14; }
    else if (is("pick")) { cx = lerp(-MX, 0, ease(part(S.p, 0.45, 0.95))); cy = TY[0]; cz = rz; }
    else if (is("carry") || is("return")) { cx = 0; cy = ry; cz = rz; }
    else if (is("load")) { cx = 0; cy = DY; cz = lerp(rz, SEATZ, ease(part(S.p, 0.05, 0.6))); }
    else if (is("eject")) { cx = 0; cy = DY; cz = lerp(SEATZ, rz, ease(part(S.p, 0.3, 0.95))); }
    else if (is("store")) { cx = lerp(0, hm.side * MX, ease(part(S.p, 0.05, 0.5))); cy = ry; cz = rz; }
    else if (is("done")) { cx = hm.side * MX; cy = TY[hm.tier]; cz = BZ[hm.bay]; }
    var inDrive = within("thread", "unthread") || is("load") && S.p > 0.62 || is("eject") && S.p < 0.28;
    if (cx !== null && !inDrive) cartridge(cx, cy, cz, yaw, ORANGE, true);

    // drives: 2 below (closed), 1 on top (cover off)
    box(0, 2.1, -25.3, 14.6, 3.6, 21.4, [0.1, 0.15, 0.18]); box(0, 4.2, -25.3, 14.8, 0.3, 21.6, STEEL);
    [-7.3, 7.3].forEach(function (x) { box(x, 6, -25.3, 0.25, 3.5, 21.6, STEEL); }); box(0, 6, -36, 14.6, 3.5, 0.25, STEEL);
    box(0, 4.6, -30.9, 13.8, 0.3, 10, [0.12, 0.42, 0.3], 8);
    if (inDrive) {
      var top = is("load") ? 1 - ease(part(S.p, 0.66, 0.95)) : is("eject") ? ease(part(S.p, 0, 0.24)) : 0, r = packs(), aa = angle(0);
      openCartridge(0, DY, SEATZ, top); reel(0, DY, SEATZ, r[0], aa);
      if (is("load") && S.p > 0.8) box(4, DY + 0.6, SEATZ + 4.4, 1.2, 0.5, 1.2, GREEN, 7);
    }
    reel(0, DY, TAKEZ, within("thread", "unthread") ? packs()[1] : HUB, angle(1));
    [[-5.55, -25], [-5.55, -28.6]].forEach(function (q) { rod(q[0], DY, q[1], 0.45, 2, WHITE); });
    box(-5.35, DY, -26.8, 1.5, 1.9, 1.7, STEEL); box(-6.12, DY + (is("write") ? Math.sin(t * 24) * 0.1 : 0), -26.8, 0.18, 1.5, 1.1, is("write") ? GREEN : [0.3, 0.4, 0.42], is("write") ? 7 : 0);
    // tape between the reels, with the leader pin at its end while threading
    var len = is("thread") ? ease(part(S.p, 0.1, 0.65)) : within("write", "rewind") ? 1 : is("unthread") ? 1 - ease(part(S.p, 0.05, 0.9)) : 0;
    if (len > 0) {
      var P = tapePath(), total = 0, L = []; for (i = 1; i < P.length; i++) { L[i] = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); total += L[i]; }
      var left = len * total, gone = 0, run = t * 3.2 * tp.dir, end = P[0];
      for (i = 1; i < P.length && left > 0; i++) {
        var f = Math.min(1, left / L[i]), e = [lerp(P[i - 1][0], P[i][0], f), lerp(P[i - 1][1], P[i][1], f)], dx = e[0] - P[i - 1][0], dzz = e[1] - P[i - 1][1], ln = L[i] * f;
        box((e[0] + P[i - 1][0]) / 2, DY, (e[1] + P[i - 1][1]) / 2, 0.1, 1.27, ln + 0.06, TAPE, tp.dir ? 3 : 0, Math.atan2(dx, dzz), run - (gone + ln / 2) * 0.55); gone += ln; left -= L[i]; end = e;
      }
      if (is("thread") || is("unthread")) rod(end[0], DY, end[1], 0.32, 2.3, [1, 1, 1], 7);
    }
    // rear corners: power supply with fan, controller board
    box(-15, 2.4, -26, 12.6, 4, 18, STEEL, 6); rod(-15, 4.6, -26, 4.6, 0.4, DARK); for (i = 0; i < 5; i++) { a = t * 11 + i * 1.2566; box(-15 + Math.cos(a) * 2.4, 5, -26 - Math.sin(a) * 2.4, 3.8, 0.25, 1.3, WHITE, 0, a); } rod(-15, 5.1, -26, 1, 0.5, STEEL);
    box(15, 1, -26, 12.6, 0.4, 18, [0.1, 0.45, 0.32], 8); box(13, 1.9, -23, 5, 1.2, 5, DARK); for (i = 0; i < 6; i++) box(13, 2.6, -25 + i * 0.8, 4.6, 0.3, 0.3, STEEL);
    [[18.5, -20], [18.5, -23], [11, -31], [15, -31], [19, -31]].forEach(function (q) { box(q[0], 1.7, q[1], 2.2, 0.9, 1.6, STEEL); }); for (i = 0; i < 6; i++) if (Math.sin(t * 8 + i * 2.1) > 0) box(10.4 + i * 1.6, 1.8, -34, 0.6, 0.6, 0.6, GREEN, 7);
    // data coming from the host into the drive
    for (i = 0; i < 16; i++) { var d = i * 2.6; box(3, 6 - Math.pow(d / 42, 2) * 14, -37 - d, 0.7, 0.7, 2.4, DARK); }
    if (is("write")) for (i = 0; i < 12; i++) { var u = 1 - ((t * 0.55 + i / 12) % 1), dd = u * 42; box(3, 6.7 - Math.pow(dd / 42, 2) * 14, -37 - dd, 1.1, 1.1, 1.1, i % 3 ? GREEN : ORANGE, 7, t * 4 + i); }
  }

  /* ---------- camera ---------- */
  var SHOT = { // target, yaw, pitch, distance (yaw 0 = straight at the front)
    intro: [[0, -4, 8], 0.5, 0.2, 104], lid: [[0, 6, 0], 0.62, 0.42, 100], inventory: [[0, 0, 4], 0.72, 0.88, 92], unlock: [[-8, 4, 34], 0.55, 0.55, 62], insert: [[-6, 6, 36], 0.62, 0.62, 66], close: [[-10, 4, 30], 0.6, 0.56, 54],
    goto: [[-6, 4, 24], 0.95, 0.82, 46], scan: [[-8, 5, 27], 1.0, 0.72, 36], pick: [[-6, 5, 26], 0.9, 0.85, 40], carry: [[0, 4, 4], 0.75, 0.82, 62], load: [[0, 5, -16], 0.55, 0.9, 42],
    thread: [[-1.5, 5.5, -25.5], -0.75, 0.95, 29], write: null, rewind: [[0, 5, -25], 0.5, 1.05, 34], unthread: [[-1.5, 5.5, -24], -0.6, 0.95, 31], eject: [[0, 5, -14], 0.55, 0.85, 44], "return": [[0, 4, 2], 0.8, 0.82, 60], store: [[0, 5, 6], 0.7, 0.85, 46], done: [[0, -2, 2], -0.55, 0.48, 104]
  };
  var WRITE = [[0, [-2, 5.5, -26], -0.8, 0.72, 26], [0.2, [-3, 6, -26.6], -1.15, 0.5, 19], [0.4, [0, 5, -25.5], -0.2, 1.15, 34], [0.62, [0, 2, -4], 0.75, 0.72, 86], [0.8, [2, 5, -34], 2.7, 0.62, 48], [1, [0, 5, -25], 3.6, 0.95, 36]];
  function shot() {
    if (!is("write")) return SHOT[STEPS[S.step][0]];
    for (var i = 1; i < WRITE.length; i++) if (S.p <= WRITE[i][0]) { var a = WRITE[i - 1], b = WRITE[i], k = ease((S.p - a[0]) / (b[0] - a[0])); return [[0, 1, 2].map(function (n) { return lerp(a[1][n], b[1][n], k); }), lerp(a[2], b[2], k), lerp(a[3], b[3], k), lerp(a[4], b[4], k)]; }
  }
  var cam = null, user = { yaw: 0, pitch: 0, zoom: 1, last: -99 };
  function moveCamera(dt, snap) {
    var s = shot(), want = [s[0][0], s[0][1], s[0][2], s[1], s[2], s[3]];
    if (!cam || snap) cam = want.slice();
    var turn = Math.round((cam[3] - want[3]) / 6.28318) * 6.28318; cam[3] -= turn;
    var k = 1 - Math.exp(-dt * 1.9); for (var i = 0; i < 6; i++) cam[i] += (want[i] - cam[i]) * k;
    if (!drag && S.clock - user.last > 5) { var r = Math.exp(-dt * 0.9); user.yaw *= r; user.pitch *= r; user.zoom = 1 + (user.zoom - 1) * r; }
  }

  /* ---------- render targets and font ---------- */
  var size = { cols: 0, rows: 0, cw: 0, ch: 0 }, fbo = {}, tex = {}, detail = 1, DETAIL = [9, 6.4, 4.8];
  function texture(w, h, inner, fmt, type, data) { var t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, inner, w, h, 0, fmt, type, data || null);[gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER].forEach(function (p) { gl.texParameteri(gl.TEXTURE_2D, p, gl.NEAREST); });[gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T].forEach(function (p) { gl.texParameteri(gl.TEXTURE_2D, p, gl.CLAMP_TO_EDGE); }); return t; }
  function target(t, attach) { var f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, attach || gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return f; }
  var SHN = 1536; tex.shadow = texture(SHN, SHN, gl.DEPTH_COMPONENT24, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT); fbo.shadow = target(tex.shadow, gl.DEPTH_ATTACHMENT); gl.drawBuffers([gl.NONE]);
  var FONT = 'ui-monospace,SFMono-Regular,Menlo,Consolas,"DejaVu Sans Mono",monospace';
  function resize() {
    var dpr = Math.min(window.devicePixelRatio || 1, 2), W = innerWidth, H = innerHeight, css = DETAIL[detail] * (W < 700 ? 0.72 : 1);
    var cw = Math.max(4, Math.round(css * dpr)), ch = Math.round(cw * 1.9), cols = Math.ceil(W * dpr / cw), rows = Math.ceil(H * dpr / ch);
    size = { cols: cols, rows: rows, cw: cw, ch: ch };
    canvas.width = cols * cw; canvas.height = rows * ch; canvas.style.width = cols * cw / dpr + "px"; canvas.style.height = rows * ch / dpr + "px";
    // font atlas, and how much ink each character has in each of its 2x4 parts
    var c = document.createElement("canvas"), x = c.getContext("2d", { willReadFrequently: true }); c.width = 16 * cw; c.height = 6 * ch; x.fillStyle = "#000"; x.fillRect(0, 0, c.width, c.height);
    x.font = "100px " + FONT; var fs = cw / (x.measureText("M").width / 100); x.font = "600 " + fs + "px " + FONT; x.fillStyle = "#fff"; x.textBaseline = "middle"; x.textAlign = "center";
    for (var g = 0; g < 95; g++) { x.save(); x.beginPath(); x.rect(g % 16 * cw, Math.floor(g / 16) * ch, cw, ch); x.clip(); x.fillText(String.fromCharCode(32 + g), (g % 16 + 0.5) * cw, (Math.floor(g / 16) + 0.53) * ch); x.restore(); }
    var px = x.getImageData(0, 0, c.width, c.height).data, ink = new Float32Array(95 * 8), top = 0, n = new Float32Array(95 * 8);
    for (g = 0; g < 95; g++) for (var j = 0; j < ch; j++) for (var i = 0; i < cw; i++) { var o = g * 8 + (i * 2 >= cw ? 1 : 0) + (3 - Math.min(3, Math.floor(j * 4 / ch))) * 2; ink[o] += px[((Math.floor(g / 16) * ch + j) * c.width + g % 16 * cw + i) * 4] / 255; n[o]++; }
    for (i = 0; i < ink.length; i++) { ink[i] /= n[i] || 1; top = Math.max(top, ink[i]); } for (i = 0; i < ink.length; i++) ink[i] /= top;
    ["ink", "font", "scene", "cells"].forEach(function (k) { if (tex[k]) gl.deleteTexture(tex[k]); }); ["scene", "cells", "ms"].forEach(function (k) { if (fbo[k]) gl.deleteFramebuffer(fbo[k]); }); if (fbo.rc) { gl.deleteRenderbuffer(fbo.rc); gl.deleteRenderbuffer(fbo.rd); }
    gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
    tex.ink = texture(2, 95, gl.RGBA32F, gl.RGBA, gl.FLOAT, ink); tex.font = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex.font); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
    var w = cols * 2, h = rows * 4; tex.scene = texture(w, h, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE); fbo.scene = target(tex.scene); tex.cells = texture(cols, rows, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE); fbo.cells = target(tex.cells);
    fbo.ms = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fbo.ms); var sm = Math.min(4, gl.getParameter(gl.MAX_SAMPLES));
    fbo.rc = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, fbo.rc); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, sm, gl.RGBA8, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, fbo.rc);
    fbo.rd = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, fbo.rd); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, sm, gl.DEPTH_COMPONENT24, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, fbo.rd);
  }
  function bind(unit, t, loc) { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t); gl.uniform1i(loc, unit); }
  function instances() { [BOX, CYL].forEach(function (m) { gl.bindVertexArray(m.vao); gl.drawArraysInstanced(gl.TRIANGLES, 0, m.n, m.c); }); }

  var SUN = norm([0.45, 1, 0.35]), VP;
  function render() {
    build();
    [BOX, CYL].forEach(function (m) { gl.bindBuffer(gl.ARRAY_BUFFER, m.buf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, m.data.subarray(0, m.c * 24)); });
    var aspect = canvas.width / canvas.height, far = aspect < 1 ? 1.95 : aspect < 1.35 ? 1.3 : 1;
    var yaw = cam[3] + user.yaw + Math.sin(S.clock * 0.23) * 0.05, pitch = clamp(cam[4] + user.pitch, 0.04, 1.5), d = cam[5] * far * user.zoom;
    var tg = [cam[0], cam[1], cam[2]], eye = [tg[0] + d * Math.sin(yaw) * Math.cos(pitch), tg[1] + d * Math.sin(pitch), tg[2] + d * Math.cos(yaw) * Math.cos(pitch)];
    var PR = persp(0.66, aspect, 2, 700); PR[9] = aspect < 1 ? -0.34 : -0.15; VP = mul(PR, lookAt(eye, tg));
    var LVP = mul(ortho(62, 10, 260), lookAt([SUN[0] * 130, SUN[1] * 130, SUN[2] * 130], [0, 0, 0]));
    gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST);
    gl.bindFramebuffer(gl.FRAMEBUFFER, fbo.shadow); gl.viewport(0, 0, SHN, SHN); gl.clear(gl.DEPTH_BUFFER_BIT); gl.useProgram(DEPTH.p); gl.uniformMatrix4fv(DEPTH.u.VP, false, LVP); instances();
    var w = size.cols * 2, h = size.rows * 4;
    gl.bindFramebuffer(gl.FRAMEBUFFER, fbo.ms); gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.useProgram(SCENE.p);
    gl.uniformMatrix4fv(SCENE.u.VP, false, VP); gl.uniformMatrix4fv(SCENE.u.LVP, false, LVP); gl.uniform3fv(SCENE.u.eye, eye); gl.uniform3fv(SCENE.u.sun, SUN); gl.uniform1f(SCENE.u.T, S.clock); bind(0, tex.shadow, SCENE.u.sh); instances();
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, fbo.ms); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, fbo.scene); gl.blitFramebuffer(0, 0, w, h, 0, 0, w, h, gl.COLOR_BUFFER_BIT, gl.NEAREST);
    gl.disable(gl.DEPTH_TEST); gl.bindVertexArray(empty);
    gl.bindFramebuffer(gl.FRAMEBUFFER, fbo.cells); gl.viewport(0, 0, size.cols, size.rows); gl.useProgram(MATCH.p); bind(0, tex.scene, MATCH.u.src); bind(1, tex.ink, MATCH.u.ink); gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, canvas.width, canvas.height); gl.useProgram(SHOW.p); bind(0, tex.cells, SHOW.u.cells); bind(1, tex.font, SHOW.u.font); gl.uniform2i(SHOW.u.cell, size.cw, size.ch); gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  var empty = gl.createVertexArray();

  /* ---------- text over the scene ---------- */
  var TAGS = [ // text, position, steps
    ["MAIL SLOT", function () { return [-MX, 9.5, BZ[0] + 8 + mailOut() * 14]; }, "unlock insert close"], ["ROBOT", function () { return [0, 9.6, robotZ()]; }, "inventory goto carry return"],
    ["24 SLOTS", function () { return [MX, 9.4, 12]; }, "inventory done"], ["DRIVE 1", function () { return [6, 9, -16]; }, "carry load eject"], ["CARTRIDGE REEL", function () { return [3.5, DY + 1.5, SEATZ + 1]; }, "thread write rewind unthread"],
    ["DRIVE REEL", function () { return [3.5, DY + 1.5, TAKEZ]; }, "thread write rewind unthread"], ["HEAD", function () { return [-6.4, DY + 1.6, -26.8]; }, "thread write rewind"], ["BARCODE", function () { return [-10.6, TY[0] + 1.6, BZ[0]]; }, "scan"],
    ["CLEANING TAPE", function () { return [MX, 2.6, BZ[3]]; }, ""], ["OFFLINE", function () { var h = bayOf(home()); return [h.side * MX, 9.6, BZ[h.bay]]; }, "store done"]
  ].map(function (t) { var e = document.createElement("span"); e.className = "tag"; e.textContent = t[0]; $("tags").appendChild(e); return { e: e, at: t[1], on: (" " + t[2] + " ") }; });
  var shown = {};
  function set(id, v) { if (shown[id] !== v) { shown[id] = v; $(id).textContent = v; } }
  function hud() {
    var name = STEPS[S.step][0], n = 34, p = S.step - (S.step > 1 ? 1 : 0);
    TAGS.forEach(function (t) {
      var on = t.on.indexOf(" " + name + " ") >= 0; if (on) {
        var q = t.at(), w = VP[3] * q[0] + VP[7] * q[1] + VP[11] * q[2] + VP[15], x = (VP[0] * q[0] + VP[4] * q[1] + VP[8] * q[2] + VP[12]) / w, y = (VP[1] * q[0] + VP[5] * q[1] + VP[9] * q[2] + VP[13]) / w;
        on = w > 0 && Math.abs(x) < 0.94 && y < 0.8 && y > -0.62; if (on) t.e.style.transform = "translate(" + Math.round((x * 0.5 + 0.5) * canvas.clientWidth) + "px," + Math.round((0.5 - y * 0.5) * canvas.clientHeight) + "px)";
      } t.e.classList.toggle("on", on);
    });
    set("line", STEPS[S.step][2].replace("@", barcode()).replace("#", String(home())));
    var wp = is("write") ? S.p : S.step > IDX.write ? 1 : 0, f = is("write") ? wp : S.p, b = ""; for (var i = 0; i < n; i++) b += i < Math.round(f * n) ? "#" : ".";
    set("bar", "[" + b + "]" + (is("write") ? " " + (wp * 18).toFixed(2) + " / 18 TB" : "")); void p;
  }

  /* ---------- clock and controls ---------- */
  var reduce = matchMedia("(prefers-reduced-motion: reduce)").matches, paused = false, last = 0, raf = 0, drag = null, slow = 0;
  function frame(dt) { moveCamera(dt); render(); hud(); }
  function tick(now) {
    raf = 0; if (document.hidden) return; var dt = Math.min((now - last) / 1000, 0.1); last = now;
    if (!paused) { S.clock += dt; S.t += dt; if (S.t >= STEPS[S.step][1]) { S.t = 0; if (++S.step >= STEPS.length) { S.step = LOOP; S.cycle++; } } S.p = S.t / STEPS[S.step][1]; }
    var t0 = performance.now(); frame(dt); void t0;
    if (dt > 0.055 && !paused) { if (++slow > 40 && detail > 0) { detail--; slow = 0; resize(); label(); } } else slow = Math.max(0, slow - 1); // slow machine: fewer, larger characters
    if (!paused || drag) raf = requestAnimationFrame(tick);
  }
  function wake() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(tick); } }
  function label() { $("detail").textContent = "Detail " + (detail + 1) + "/3"; }
  function setPaused(v) { paused = v; $("pause").textContent = v ? "Play" : "Pause"; wake(); }
  $("pause").onclick = function () { setPaused(!paused); };
  $("detail").onclick = function () { detail = (detail + 1) % 3; slow = -200; resize(); label(); wake(); };
  $("next").onclick = function () { S.t = 0; S.p = 0; if (++S.step >= STEPS.length) { S.step = LOOP; S.cycle++; } if (paused) { S.p = 0.5; S.t = STEPS[S.step][1] / 2; moveCamera(0, true); } wake(); };
  var fsb = $("full"), el = document.documentElement; if (!el.requestFullscreen) fsb.hidden = true;
  fsb.onclick = function () { if (document.fullscreenElement) document.exitFullscreen(); else el.requestFullscreen().catch(function () {}); };
  document.addEventListener("fullscreenchange", function () { fsb.textContent = document.fullscreenElement ? "Exit full screen" : "Full screen"; });
  var ptr = {};
  canvas.addEventListener("pointerdown", function (e) { canvas.setPointerCapture(e.pointerId); ptr[e.pointerId] = [e.clientX, e.clientY]; drag = true; wake(); });
  canvas.addEventListener("pointermove", function (e) {
    if (!ptr[e.pointerId]) return; var k = Object.keys(ptr), o = ptr[e.pointerId], dx = e.clientX - o[0], dy = e.clientY - o[1];
    if (k.length === 2) { var a = ptr[k[0]], b = ptr[k[1]], d0 = Math.hypot(a[0] - b[0], a[1] - b[1]); ptr[e.pointerId] = [e.clientX, e.clientY]; a = ptr[k[0]]; b = ptr[k[1]]; user.zoom = clamp(user.zoom * d0 / Math.max(20, Math.hypot(a[0] - b[0], a[1] - b[1])), 0.4, 2.4); }
    else { user.yaw -= dx * 0.006; user.pitch = clamp(user.pitch + dy * 0.005, -1.4, 1.4); ptr[e.pointerId] = [e.clientX, e.clientY]; }
    user.last = S.clock;
  });
  ["pointerup", "pointercancel"].forEach(function (n) { canvas.addEventListener(n, function (e) { delete ptr[e.pointerId]; drag = Object.keys(ptr).length ? true : null; user.last = S.clock; }); });
  canvas.addEventListener("wheel", function (e) { e.preventDefault(); user.zoom = clamp(user.zoom * Math.exp(e.deltaY * 0.001), 0.4, 2.4); user.last = S.clock; wake(); }, { passive: false });
  addEventListener("keydown", function (e) { if (e.target.closest && e.target.closest("button,a")) return; if (e.key === " ") { e.preventDefault(); setPaused(!paused); } else if (e.key === "f") fsb.click(); else if (e.key === "ArrowRight") $("next").click(); else if (e.key === "Enter") location.href = $("go").href; });
  document.addEventListener("visibilitychange", wake); var rt; addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(function () { resize(); wake(); }, 60); });
  canvas.addEventListener("webglcontextlost", function (e) { e.preventDefault(); document.body.classList.add("no-gl"); });

  // back to the language the visitor came from
  try { var from = new URL(document.referrer); var lang = /^\/(de|fr|it|es|nl|pl|ja|zh)(\/|$)/.exec(from.pathname); if (from.origin === location.origin && lang) $("go").href = "/" + lang[1]; } catch (e) { /* opened directly */ }
  resize(); label(); if (reduce) { S.step = IDX.write; S.p = 0.45; S.t = S.p * STEPS[S.step][1]; }
  moveCamera(0, true); if (reduce) setPaused(true); wake();
  window.__lib3d = { go: function (n, p) { S.step = IDX[n]; S.p = p; S.t = p * STEPS[S.step][1]; S.clock = 10 + S.step + p; paused = true; $("pause").textContent = "Play"; user.yaw = user.pitch = 0; user.zoom = 1; moveCamera(0, true); render(); hud(); }, info: function () { return { cols: size.cols, rows: size.rows, boxes: BOX.c, rods: CYL.c, step: STEPS[S.step][0], detail: detail, err: gl.getError() }; } };
})();
