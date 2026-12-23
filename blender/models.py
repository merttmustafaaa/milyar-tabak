# Makineler ve tabak: python models.py  -> game/models.js
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from lib import *
S = reset(32); bg = S.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (1, 1, 1, 1)
W, STEEL, DARK, BLACK = 0xf4f1ea, mat(0xc9ced2, 'm', .24), mat(0x4a5258, 'm', .3), mat(0x1d2226, 'p', .55)
COBALT, RED, YEL, ORG, WHITE, WOOD, COP = mat(0x1f4fa8, 'p', .35), mat(0xd8392b, 'p', .4), mat(0xf5b81c, 'p', .4), mat(0xf07a1a, 'p', .32), mat(W, 'p', .4), mat(0xb5793f, 'p', .6), mat(0xd9824a, 'm', .22)
GLASS, LED, WARM = mat(0xbfe6f2, 'g'), mat(0x3fe0ff, 'e', 1, 4), mat(0xffc46a, 'e', 1, 4)
nodes = {}
def node(name, objs, pivot=(0, 0, 0)): nodes[name] = (join(objs, name), pivot)

# --- tabak (r=.45) ---
prof = [(0, .012), (.2, .012), (.235, .0), (.25, .0), (.262, .014), (.31, .04), (.44, .078), (.45, .084), (.446, .092), (.43, .092), (.315, .058), (.285, .044), (.262, .034), (.2, .03), (0, .03)]
node('plateHi', [lathe(0, 0, 0, prof, WHITE, 72)]); lo = [(0, .0), (.25, .0), (.45, .082), (.435, .092), (.27, .034), (0, .03)]; node('plate', [lathe(0, 0, 0, lo, WHITE, 14)])
# --- sünger ---
sp = box(0, 0, 0, .34, .22, .09, mat(0xf7c62f, 'p', .9), .025, seg=3); sp2 = box(0, 0, -.035, .34, .22, .045, mat(0x2f8f57, 'p', 1), .012); node('sponge', [sp, sp2])

# --- 1 çırak ---
SK, HAIR, PANT, SHIRT = mat(0xe8b18a, 'p', .55), mat(0x2b1b14, 'p', .7), mat(0x2f3e63, 'p', .8), mat(0xffffff, 'p', .8)
body = [cyl(s * .19, 0, .1, .14, .62, PANT, .04, 14) for s in (-1, 1)] + [ball(s * .19, -.07, .1, .15, .24, .11, BLACK) for s in (-1, 1)] + [lathe(0, 0, .62, [(0, 0), (.3, 0), (.37, .1), (.36, .4), (.3, .66), (.16, .78), (0, .8)], SHIRT, 22), lathe(0, 0, .55, [(.33, 0), (.395, .1), (.385, .42), (.33, .6)], RED, 22), cyl(0, 0, 1.36, .1, .14, SK, 0, 12)]
body += [box(0, -.95, .0, 1.5, .8, .12, DARK, .03), box(0, -.95, .82, 1.6, .9, .1, STEEL, .035)] + [box(sx * .7, -.95 + sy * .34, .1, .09, .09, .75, STEEL, .01) for sx in (-1, 1) for sy in (-1, 1)] + [lathe(0, -.95, .9, [(.42, 0), (.56, .02), (.6, .24), (.63, .24), (.63, .27), (.57, .27), (.52, .05), (0, .04)], COBALT, 28)]
node('cirak.body', body)
head = [ball(0, 0, 1.78, .33, .31, .34, SK, 24, 16), ball(0, .05, 1.86, .345, .315, .3, HAIR, 24, 16), ball(0, -.31, 1.74, .05, .06, .045, SK), lathe(0, .02, 1.98, [(0, .52), (.2, .5), (.34, .4), (.36, .28), (.29, .18), (.28, 0), (.24, 0)], WHITE, 26)] + [ball(s * .12, -.285, 1.82, .038, .025, .055, BLACK, 10, 8) for s in (-1, 1)] + [ball(s * .33, .0, 1.76, .05, .06, .08, SK, 10, 8) for s in (-1, 1)] + [ball(s * .2, -.255, 1.7, .055, .02, .035, mat(0xe88f78, 'p', .6), 10, 8) for s in (-1, 1)] + [tube([(-.09, -.3, 1.655), (0, -.325, 1.625), (.09, -.3, 1.655)], .012, mat(0x8a3b2e, 'p'))]
node('cirak.head', head, (0, 0, 1.45))
for s, n in ((-1, 'L'), (1, 'R')): node('cirak.arm' + n, [tube([(s * .33, 0, 1.28), (s * .5, -.15, 1.06), (s * .36, -.55, 1.12)], .085, SHIRT, 8), tube([(s * .36, -.5, 1.115), (s * .27, -.78, 1.16)], .07, SK, 8), ball(s * .25, -.86, 1.17, .1, .12, .09, YEL, 12, 8)], (s * .33, 0, 1.28))

# --- 2 bulaşık makinesi ---
dw = [box(0, 0, .1, 2, 1.7, 2.35, WHITE, .12, seg=4), box(0, 0, 0, 1.85, 1.5, .12, BLACK, .02), box(0, -.84, 2.02, 1.8, .06, .3, BLACK, .03), box(-.5, -.875, 2.1, .55, .02, .13, LED, .01), lathe(0, -.86, 1.08, [(.62, 0), (.8, 0), (.82, .05), (.8, .12), (.66, .14), (.62, .1)], STEEL, 40, 'y'), lathe(0, -.8, 1.08, [(0, -.02), (.63, -.02)], BLACK, 30, 'y')]
dw += [cyl(.2 + i * .22, -.88, 2.17, .07, .05, [RED, YEL, STEEL][i], .015, 16, 'y') for i in range(3)] + [tube([(.78, .5, 2.4), (.78, .5, 2.8), (.78, .9, 2.8)], .07, COP)]
node('dw.body', dw); node('dw.glass', [lathe(0, -.93, 1.08, [(0, .1), (.25, .085), (.45, .05), (.64, 0)], GLASS, 30, 'y')])
rk = [tube([(math.cos(a) * .5, -.83, 1.08 + math.sin(a) * .5), (0, -.83, 1.08), (-math.cos(a) * .5, -.83, 1.08 - math.sin(a) * .5)], .018, STEEL, 4, False) for a in (0, 1.047, 2.094)] + [cyl(math.cos(a) * .32, -.84, 1.08 + math.sin(a) * .32, .2, .03, WHITE, .01, 18, 'y') for a in (.5, 2.6, 4.7)] + [cyl(math.cos(a) * .32, -.865, 1.08 + math.sin(a) * .32, .13, .02, COBALT, .005, 18, 'y') for a in (.5, 2.6, 4.7)]
node('dw.drum', rk, (0, -.84, 1.08))

# --- 3 tünel ---
tn = [box(0, 0, .95, 5, 2, 1.35, STEEL, .16, seg=4), box(0, 0, 0, 4.8, 1.5, .5, DARK, .05), box(0, 0, .72, 7.2, 1.3, .12, DARK, .03)] + [box(x, y, 0, .14, .14, .74, DARK, .02) for x in (-3.4, 3.4) for y in (-.5, .5)] + [box(0, y, .8, 7.2, .08, .2, YEL, .02) for y in (-.66, .66)] + [box(x, -1.02, 1.2, 1.15, .06, .8, COBALT, .04) for x in (-1.6, 0, 1.6)] + [box(x, -1.06, 1.85, .5, .04, .05, WARM, .01) for x in (-1.6, 0, 1.6)] + [lathe(x, .3, 2.28, [(.26, 0), (.26, .5), (.42, .62), (.42, .7), (.2, .85), (0, .86)], COP, 20) for x in (-1.5, 1.5)] + [tube([(-1.5, -.4, 2.25), (-1.5, -.4, 2.6), (0, -.4, 2.6), (1.5, -.4, 2.6), (1.5, -.4, 2.25)], .08, COP, 6)]
for s in (-1, 1): tn += [box(s * 2.52, -.55 + i * .16, .95, .03, .14, .8, mat(0x2a6f5a, 'p', .6), .01) for i in range(8)]
tn += [cyl(2.1, -1.06, 2.0, .16, .05, WHITE, .02, 20, 'y'), cyl(2.1, -1.08, 2.0, .03, .05, RED, .01, 10, 'y')]; node('tunnel.body', tn)

# --- 4 robot kol ---
node('robot.base', [cyl(0, 0, 0, .85, .16, DARK, .04, 32), cyl(0, 0, .15, .62, .4, BLACK, .05, 28), box(1.25, 0, 0, .75, 1.3, .95, STEEL, .05), lathe(1.25, 0, .95, [(.2, 0), (.34, .02), (.37, .14), (.34, .14), (.3, .05), (0, .04)], COBALT, 20)])
node('robot.yaw', [cyl(0, 0, .55, .55, .3, ORG, .08, 28), box(0, -.33, .75, .5, .16, .85, ORG, .07), box(0, .33, .75, .5, .16, .85, ORG, .07), cyl(0, 0, 1.35, .27, 1, BLACK, .04, 22, 'y')])
node('robot.arm1', [box(0, 0, 1.25, .4, .42, 1.75, ORG, .14, seg=4), box(0, -.23, 1.6, .2, .04, 1, BLACK, .015), cyl(0, 0, 3, .3, .72, ORG, .06, 22, 'y'), cyl(0, 0, 3, .16, .8, STEEL, .03, 18, 'y'), tube([(-.24, .1, 1.5), (-.46, .1, 2.2), (-.3, .1, 2.9)], .045, BLACK)], (0, 0, 1.35))
node('robot.arm2', [box(.75, 0, 2.84, 1.5, .32, .32, ORG, .11, seg=4), cyl(1.6, 0, 3, .19, .5, BLACK, .04, 18, 'y')], (0, 0, 3))
node('robot.hand', [cyl(1.6, 0, 2.62, .13, .3, STEEL, .03, 16), cyl(1.6, 0, 2.5, .24, .13, BLACK, .03, 18), box(1.6, 0, 2.36, .36, .26, .14, mat(0xf7c62f, 'p', .9), .03)], (1.6, 0, 3))

# --- 5 ultrasonik havuz ---
pl = [box(0, 0, 0, 3.9, 2.5, .35, DARK, .05)] + [box(sx * 1.88, sy * 1.18, .3, .16, .16, 1.75, STEEL, .03) for sx in (-1, 1) for sy in (-1, 1)] + [box(0, sy * 1.18, 2, 3.9, .18, .12, STEEL, .03) for sy in (-1, 1)] + [box(sx * 1.88, 0, 2, .18, 2.4, .12, STEEL, .03) for sx in (-1, 1)] + [box(-1.4 + i * .7, 0, .36, .16, 1.9, .08, LED, .02) for i in range(5)] + [box(sx * 1.88, 0, 2.05, .14, .14, 1.7, YEL, .03) for sx in (-1, 1)] + [box(0, 0, 3.7, 4, .22, .2, YEL, .04), box(-1.6, -1.26, .9, .5, .1, .7, BLACK, .03), box(-1.6, -1.32, 1.2, .34, .02, .26, LED, .01)]
node('pool.body', pl); node('pool.glass', [box(0, sy * 1.17, .35, 3.6, .03, 1.65, GLASS, 0) for sy in (-1, 1)] + [box(sx * 1.87, 0, .35, .03, 2.2, 1.65, GLASS, 0) for sx in (-1, 1)])
bk = [box(0, 0, 3.55, .5, .4, .2, BLACK, .04)] + [tube([(sx * .1, 0, 3.6), (sx * .6, 0, 2.1)], .02, STEEL, 4, False) for sx in (-1, 1)] + [box(0, sy * .62, 1.5, 1.7, .04, .05, STEEL, .01) for sy in (-1, 1)] + [box(0, sy * .62, 2.05, 1.7, .04, .05, STEEL, .01) for sy in (-1, 1)] + [box(sx * .85, 0, 1.5, .04, 1.28, .6, STEEL, .01) for sx in (-1, 1)] + [cyl(-.62 + i * .2, 0, 1.95, .44, .05, WHITE if i % 2 else mat(0xdfe8f4), .015, 20, 'x') for i in range(7)]
node('pool.basket', bk, (0, 0, 3.6))

# --- 6 drone ---
node('drone.body', [ball(0, 0, 0, .36, .42, .17, WHITE, 24, 14), ball(0, -.3, .02, .17, .16, .1, BLACK, 16, 10), box(0, -.4, -.02, .16, .1, .04, LED, .01)] + [tube([(0, 0, .02), (sx * .62, sy * .62, .1)], .045, COBALT, 6, False) for sx in (-1, 1) for sy in (-1, 1)] + [cyl(sx * .62, sy * .62, .04, .085, .16, BLACK, .02, 14) for sx in (-1, 1) for sy in (-1, 1)] + [tube([(sx * .12, 0, -.1), (sx * .3, 0, -.36), (sx * .42, 0, -.38)], .025, STEEL, 5) for sx in (-1, 1)])
node('drone.rotor', [box(sx * .62, sy * .62, .215, .78, .07, .018, DARK, .006, (0, 0, .7 * sx)) for sx in (-1, 1) for sy in (-1, 1)] + [cyl(sx * .62, sy * .62, .22, .4, .012, GLASS, 0, 22) for sx in (-1, 1) for sy in (-1, 1)], (0, 0, 0))

# --- 7 santral ---
st = [box(0, 0, 0, 6.4, 4, .4, DARK, .06)] + [box(sx * 2.95, 0, .35, .5, 3.2, 2.9, COBALT, .16, seg=4) for sx in (-1, 1)] + [cyl(sx * 3.0, 0, 3, 1.55, .62, COBALT, .08, 40, 'x') for sx in (-1, 1)] + [cyl(sx * 3.33, 0, 3, .55, .16, YEL, .05, 28, 'x') for sx in (-1, 1)] + [tube([(sx * 2.6, 1.7, .4), (sx * 2.6, 2, 2), (sx * 2.6, 1.9, 5.4), (sx * 1.2, 1.6, 6)], .17, COP, 8) for sx in (-1, 1)] + [lathe(sx * 1.2, 1.6, 5.7, [(.4, 0), (.4, 1), (.62, 1.2), (.62, 1.35), (.3, 1.6), (0, 1.62)], COP, 22) for sx in (-1, 1)]
st += [box(-3 + i * .28, -1.63, 1.1, .16, .03, .16, [RED, LED, WARM][i % 3], .01) for i in range(2)] + [box(2.95, -1.63, 1.6, .34, .04, .5, LED, .02)]; node('plant.body', st)
dr = [cyl(0, 0, 3, 2.15, 5.3, STEEL, .06, 48, 'x')] + [lathe(x, 0, 3, [(2.15, -.12), (2.32, -.1), (2.32, .1), (2.15, .12)], YEL if abs(x) > 2 else COP, 48, 'x') for x in (-2.2, -.75, .75, 2.2)] + [cyl(x, math.cos(a) * 2.13, 3 + math.sin(a) * 2.13, .36, .12, WARM, .02, 18, 'z') for x in (-1.48, 0, 1.48) for a in ()]
for x in (-1.48, 0, 1.48):
    for k in range(6):
        a = k * math.pi / 3 + (x > 0) * .5; o = cyl(0, 0, 0, .38, .1, WARM, .02, 20); o.rotation_euler = (a, 0, 0); o.location = (x, -math.sin(a) * 2.16, 3 + math.cos(a) * 2.16); r = lathe(0, 0, 0, [(.36, -.05), (.5, -.05), (.5, .08), (.38, .1)], STEEL, 20); r.rotation_euler = (a, 0, 0); r.location = o.location; dr += [o, r]
node('plant.drum', dr, (0, 0, 3))

# --- AO'yu köşe rengine pişir ---
S.cycles.samples = 48; S.world.light_settings.distance = 1.2
res = {}; groups = {}
for n in nodes: groups.setdefault(n.split('.')[0], []).append(n)
for n in nodes: nodes[n][0].hide_render = True
gm = D.meshes.new('gnd'); gm.from_pydata([(-9, -9, -.005), (9, -9, -.005), (9, 9, -.005), (-9, 9, -.005)], [], [(0, 1, 2, 3)]); gnd = D.objects.new('gnd', gm); bpy.context.collection.objects.link(gnd)
for g, ns in groups.items():
    gnd.hide_render = g in ('plateHi', 'plate', 'sponge', 'drone')
    for n in ns:
        if 'glass' not in n: nodes[n][0].hide_render = False
    for n in ns:
        o, pv = nodes[n]; ao = None
        if 'glass' not in n:
            ca = o.data.color_attributes.new('ao', 'FLOAT_COLOR', 'CORNER'); o.data.color_attributes.active_color = ca
            bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
            bpy.ops.object.bake(type='AO', target='VERTEX_COLORS'); v = np.zeros(len(o.data.loops) * 4, 'f'); ca.data.foreach_get('color', v); ao = .22 + .78 * v.reshape(-1, 4)[:, 0]
        res[n] = {'pivot': [pv[0], pv[2], -pv[1]], 'parts': export(o, pv, ao)}
    for n in ns: nodes[n][0].hide_render = True
    print(g, sum(p['n'] for n in ns for p in res[n]['parts'].values()), 'köşe', flush=True)
open(os.path.join(OUT, 'models.js'), 'w').write('// Blender ile üretildi: blender/models.py\nexport default ' + json.dumps(res, separators=(',', ':')) + ';\n')
# önizleme
if len(sys.argv) > 1:
    pos = {'cirak': (-6, 0), 'dw': (-3, 0), 'robot': (0, 0), 'drone': (3, 0), 'tunnel': (-3, 5), 'pool': (4, 5), 'plant': (0, 11), 'plateHi': (3.4, -2), 'sponge': (4.4, -2), 'plate': (2.2, -2)}; gnd.hide_render = False; gnd.scale = (3, 3, 1); gnd.location.y = 5; gm.materials.append(mat(0x8a8378, 'p', .5))
    for g, ns in groups.items():
        for n in ns: o = nodes[n][0]; o.hide_render = False; o.location = (*pos[g], 1.6 if g == 'drone' else 0)
    bg.inputs[1].default_value = .55; bg.inputs[0].default_value = (.55, .7, 1, 1); L = D.lights.new('k', 'AREA'); L.size = 6; L.energy = 2200; L.color = (1, .85, .65); lo = D.objects.new('k', L); lo.location = (-8, -7, 10); lo.rotation_euler = (.75, 0, -.8); bpy.context.collection.objects.link(lo)
    c = D.cameras.new('c'); c.lens = 32; co = D.objects.new('c', c); co.location = (0, -13, 6.5); co.rotation_euler = (1.2, 0, 0); bpy.context.collection.objects.link(co); S.camera = co; S.render.resolution_x = 1200; S.render.resolution_y = 640; S.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
