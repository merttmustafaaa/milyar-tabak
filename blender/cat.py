# Tekir kedi ve şapkaları -> game/cat.js.  Yüzü -y yönünde. Önizleme: cat.py dosya.png
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from lib import *
S = reset(24); O, D_, W, P, K, G = mat(0xee9340, 'p', .6), mat(0xb95a1e, 'p', .6), mat(0xfff6ea, 'p', .6), mat(0xf08f8f, 'p', .5), mat(0x17140f, 'p', .15), mat(0x7fbf4a, 'p', .15); N = {}
def node(n, objs, pv=(0, 0, 0)): N[n] = (join(objs, n), pv)
def band(y, z, rx, rz, w, a0=.15, a1=.85): return tube([(rx * math.cos(math.pi * (a0 + (a1 - a0) * i / 10)), y, z + rz * math.sin(math.pi * (a0 + (a1 - a0) * i / 10))) for i in range(11)], w, D_, 6)
node('body', [ball(0, .02, .44, .215, .42, .205, O, 24, 16), ball(0, -.2, .43, .19, .2, .2, O), ball(0, -.31, .4, .13, .1, .15, W), ball(0, .24, .42, .215, .2, .21, O), ball(0, -.02, .35, .17, .32, .13, W)] + [band(y, .44, .2 * k, .2 * k, .02) for y, k in ((-.14, 1.0), (0, 1.03), (.14, 1.05), (.28, .99))])
hx, hy, hz = 0, -.42, .7
def ear(s): return [cyl(s * .125, hy + .03, hz + .13, .085, .17, O, .012, 14, 'z', .012), cyl(s * .122, hy + .005, hz + .135, .055, .12, P, .006, 12, 'z', .008)]
node('head', [ball(hx, hy, hz, .235, .205, .2, O, 26, 18), ball(-.062, hy - .17, hz - .065, .075, .06, .055, W), ball(.062, hy - .17, hz - .065, .075, .06, .055, W), ball(0, hy - .15, hz - .115, .06, .05, .04, W), ball(0, hy - .232, hz - .03, .026, .017, .018, P, 12, 8)] + ear(-1) + ear(1) + [q for s in (-1, 1) for q in (ball(s * .092, hy - .167, hz + .035, .046, .028, .05, G), ball(s * .09, hy - .186, hz + .035, .021, .014, .04, K, 12, 8), ball(s * .078, hy - .2, hz + .055, .01, .006, .01, W, 8, 6))] + [tube([(s * .1, hy - .19, hz - .06 + k * .018), (s * .3, hy - .17, hz - .075 + k * .05)], .0042, W, 3, False) for s in (-1, 1) for k in (-1, 0, 1)] + [tube([(k * .05, hy - .125 + abs(k) * .01, hz + .165), (k * .042, hy - .05, hz + .198)], .013, D_, 5, False) for k in (-1, 0, 1)] + [tube([(s * .2, hy - .09, hz + .0 - k * .045), (s * .232, hy - .01, hz + .005 - k * .045)], .012, D_, 5, False) for s in (-1, 1) for k in (0, 1)], (0, -.3, .58))
node('tail', [tube([(0, .4, .5), (0, .56, .54), (0, .66, .72), (0, .62, .92), (0, .68, 1.06)], .048, O, 8), ball(0, .68, 1.06, .052, .052, .06, W, 12, 8)] + [ball(0, y, z, .056, .05, .03, D_, 14, 8) for y, z in ((.655, .7), (.635, .84))], (0, .38, .5))
for n, x, y in (('fl', -.105, -.24), ('fr', .105, -.24), ('bl', -.115, .27), ('br', .115, .27)): node(n, [cyl(x, y, .06, .062, .32, O, .02, 14, 'z', .078), ball(x, y - .025, .045, .07, .095, .047, W, 14, 8)] + [ball(x, y, .24, .077, .077, .02, D_, 14, 6)], (x, y, .38))
hh = (0, hy + .02, hz + .17); X, Y, Z = hh; NAVY, WH, RED, GOLD = mat(0x17407f, 'p', .4), mat(0xf6f4ee, 'p', .5), mat(0xc2372b, 'p', .5), mat(0xf0b52e, 'p', .3)
node('hat1', [cyl(X, Y, Z, .15, .07, NAVY, .01, 26), lathe(X, Y, Z + .06, [(0, 0), (.15, 0), (.2, .055), (.195, .085), (.12, .11), (0, .11)], WH, 28), box(X, Y - .15, Z - .005, .19, .11, .018, K, .008, (.25, 0, 0)), ball(X, Y - .152, Z + .062, .03, .016, .034, GOLD, 12, 8)], (0, -.3, .58))
node('hat2', [lathe(X, Y, Z - .01, [(0, 0), (.15, 0), (.19, .05), (.19, .1), (.145, .15), (0, .15)], WH, 28), lathe(X, Y, Z + .12, [(0, 0), (.115, 0), (.1, .1), (.05, .16), (0, .17)], RED, 24), ball(X, Y - .178, Z + .085, .036, .02, .036, mat(0x1d9a6a, 'p', .15), 14, 8), tube([(X, Y - .17, Z + .1), (X, Y - .16, Z + .22), (X + .02, Y - .13, Z + .3)], .012, GOLD, 5)] + [tube([(X + .186 * math.cos(a), Y + .186 * math.sin(a), Z + .02), (X + .186 * math.cos(a + .35), Y + .186 * math.sin(a + .35), Z + .12)], .009, GOLD, 4, False) for a in [k * math.pi / 5 for k in range(10)]], (0, -.3, .58))
node('hat3', [ball(0, hy, hz + .02, .37, .36, .36, mat(0xbfe6f2, 'g'), 30, 20), lathe(0, hy + .06, hz - .29, [(.2, 0), (.27, 0), (.28, .05), (.24, .08), (.2, .06)], WH, 28), cyl(.27, hy + .1, hz + .22, .012, .2, GOLD, 0, 8), ball(.27, hy + .1, hz + .44, .035, .035, .035, RED, 12, 8)], (0, -.3, .58))
# yılbaşı şapkası: ucu yana düşer
cone_ = [(0, 0), (.02, .1), (.07, .19), (.145, .235), (.215, .21), (.25, .15)]; rr = [.172, .15, .115, .08, .052, .03]
def limp(m, seg=22):
    vs, fs, n = [], [], len(cone_)
    for i, (dx, dz) in enumerate(cone_):
        q = cone_[min(i + 1, n - 1)]; w = cone_[max(i - 1, 0)]; tx, tz = q[0] - w[0], q[1] - w[1]; L = math.hypot(tx, tz); tx /= L; tz /= L
        for k in range(seg): a = k / seg * 2 * math.pi; u, v = math.cos(a) * rr[i], math.sin(a) * rr[i]; vs.append((X + dx + u * tz, Y + v, Z + .03 + dz - u * tx))
        if i: fs += [((i - 1) * seg + k, (i - 1) * seg + (k + 1) % seg, i * seg + (k + 1) % seg, i * seg + k) for k in range(seg)]
    me = bpy.data.meshes.new('limp'); me.from_pydata(vs, [], fs); me.materials.append(m); o = bpy.data.objects.new('limp', me); bpy.context.collection.objects.link(o)
    for f in me.polygons: f.use_smooth = True
    return o
node('hat4', [limp(mat(0xd2202c, 'p', .6)), lathe(X, Y, Z - .015, [(.14, 0), (.19, .0), (.212, .03), (.2, .065), (.15, .075)], WH, 28), ball(X + .262, Y, Z + .165, .052, .052, .052, WH, 16, 12)], (0, -.3, .58))
if len(sys.argv) > 1: sys.exit()
r = {n: {'pivot': [p[0], p[2], -p[1]], 'parts': export(o, p)} for n, (o, p) in N.items()}
open(os.path.join(OUT, 'cat.js'), 'w').write('// Blender ile üretildi: blender/cat.py\nexport default ' + json.dumps(r, separators=(',', ':')) + ';\n'); print({n: sum(q['n'] for q in v['parts'].values()) for n, v in r.items()})
