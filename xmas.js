// Yılbaşı süsleri: ağaç, ışıklar, kar. Yalnız mevsiminde yüklenir.
import { Group, Mesh, Points, BufferGeometry, Float32BufferAttribute, ShaderMaterial, MeshBasicMaterial, LineBasicMaterial, LineSegments, PlaneGeometry, CustomBlending, OneFactor, OneMinusSrcAlphaFactor, Vector3 as V3 } from './three.min.js?v=296af882';
import NOEL from './noel.js?v=296af882';
const COL = [[1, .3, .22], [1, .78, .32], [.35, .9, .5], [.4, .66, 1], [1, .5, .85]], K = .76, AT = new V3(0, 0, -9.9);
const pts = (o, m) => { const g = new BufferGeometry(); for (const k in o) g.setAttribute(k, new Float32BufferAttribute(o[k][0], o[k][1])); const p = new Points(g, m); p.frustumCulled = false; return p; };
export class Xmas {
  constructor(geo, mats, shadow, uh) {
    const G = this.g = new Group(), T = new Group(); T.position.copy(AT); T.scale.setScalar(K); for (const k in NOEL.tree) T.add(new Mesh(geo(NOEL.tree[k]), mats[k])); const s = new Mesh(new PlaneGeometry(5, 5).rotateX(-Math.PI / 2), new MeshBasicMaterial({ map: shadow, color: 0, transparent: true, opacity: .75, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })); s.position.y = .02; T.add(s); G.add(T);
    // ampuller: ağaçta ve tavandaki iplerde
    const P = [], C = [], A = [], W = []; let n = 0; const bulb = (x, y, z, k, size) => { P.push(x, y, z); C.push(...COL[k % 5]); A.push(size, n++ * 1.7 % 6.28); };
    NOEL.lights.forEach(([x, y, z], i) => bulb(x * 1.03 * K, y * K, z * 1.03 * K + AT.z, i, .27)); bulb(NOEL.star[0], NOEL.star[1] * K, AT.z + .1, 1, 1.7);
    for (let r = 0; r < 5; r++) { const z = -7 - r * 7; for (const e of [-1, 1]) { let q = null; for (let i = 0; i <= 14; i++) { const u = i / 14, x = e * 12.3 * (1 - u), y = 7.9 - Math.sin(u * Math.PI) * 1.05 - u * .1; if (q) W.push(...q, x, y, z); q = [x, y, z]; if (i && (i < 14 || e > 0)) bulb(x, y - .1, z, i + r * 2 + (e > 0 ? 1 : 0), .42); } } }
    this.u = { t: { value: 0 }, h: uh, d: { value: 1 }, o: { value: .85 } }; const u = this.u;
    G.add(pts({ position: [P, 3], c: [C, 3], a: [A, 2] }, new ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, blending: CustomBlending, blendSrc: OneFactor, blendDst: OneMinusSrcAlphaFactor, vertexShader: 'attribute vec3 c;attribute vec2 a;uniform float t,h;varying vec3 v;varying float b;void main(){b=step(1.,a.x);float k=.45+.55*smoothstep(-.5,.6,sin(t*2.1+a.y));v=c*k;vec4 p=modelViewMatrix*vec4(position,1.);p.z+=.12;gl_PointSize=a.x*(.75+.25*k)*h/-p.z;gl_Position=projectionMatrix*p;}', fragmentShader: 'varying vec3 v;varying float b;void main(){float r=length(gl_PointCoord-.5)*2.;float g=max(0.,1.-r);float q=smoothstep(.36,.26,r)*(1.-b);gl_FragColor=vec4(v*g*g*.75*(1.-q)+mix(v,vec3(1.),smoothstep(.24,.05,r)*.75)*q,q);}' })));
    const wg = new BufferGeometry(); wg.setAttribute('position', new Float32BufferAttribute(W, 3)); G.add(new LineSegments(wg, new LineBasicMaterial({ color: 0x1c3a2c })));
    // kar: tamamı ekran kartında hareket eder
    const F = [], B = []; for (let i = 0; i < 900; i++) { F.push((Math.random() - .5) * 26, Math.random() * 9.5, -2.2 - Math.random() ** 1.3 * 42); B.push(Math.random() * 6.28, .5 + Math.random() * .7, .05 + Math.random() ** 3 * .1); }
    G.add(this.snow = pts({ position: [F, 3], b: [B, 3] }, new ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, vertexShader: 'attribute vec3 b;uniform float t,h,d;varying float f;void main(){vec3 q=position;q.y=mod(q.y-t*b.y*d,9.5);float s=mix(1.6,1.,step(.5,d));q.x+=sin(t*.6+b.x)*.35*s;q.z+=cos(t*.45+b.x*2.)*.3*s;f=smoothstep(0.,.5,q.y)*smoothstep(9.5,8.6,q.y);vec4 p=modelViewMatrix*vec4(q,1.);gl_PointSize=min(b.z*h/-p.z,h*.03);gl_Position=projectionMatrix*p;}', fragmentShader: 'varying float f;uniform float o;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(1.,1.,1.,smoothstep(1.,.35,r)*f*o);}' }))); this.snow.renderOrder = 7;
  }
  venue(v) { this.u.d.value = v == 3 ? -.22 : 1; this.u.o.value = v == 1 ? .95 : .8; } // uzayda kar yukarı süzülür
  step(t) { this.u.t.value = t; }
}
