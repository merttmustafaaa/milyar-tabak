# Diğer mekânlar: venues.py bogaz|saray|uzay [prev dosya.png] -> game/v1..v3 (floor, station, room, env)
import sys, os, random; sys.path.insert(0, os.path.dirname(__file__))
from lib import *
import tiles
V = sys.argv[1]; PREV = len(sys.argv) > 2 and sys.argv[2] == 'prev'; Q = float(os.environ.get('Q', 1)); NO = {'bogaz': 1, 'saray': 2, 'uzay': 3}[V]; OUT = os.path.join(os.path.dirname(__file__), '..', 'game', f'v{NO}'); os.makedirs(OUT, exist_ok=True)
S = reset(40); W = S.world.node_tree; HW, Y0, Y1, WH = 13, -7, 62, 9.5; L = Y1 - Y0; RN = random.Random(5); pi = math.pi
wy = [-1.5 + i * 6.9 for i in range(9)]; py = [1.95 + i * 6.9 for i in range(9)] + [-5]  # pencere ve ayak hizaları depoyla aynı
def sky(stops, k):
    n, l = W.nodes, W.links; g = n.new('ShaderNodeTexCoord'); s = n.new('ShaderNodeSeparateXYZ'); r = n.new('ShaderNodeValToRGB'); l.new(g.outputs['Generated'], s.inputs[0]); m = n.new('ShaderNodeMath'); m.operation = 'MULTIPLY_ADD'; m.inputs[1].default_value = m.inputs[2].default_value = .5; l.new(s.outputs['Z'], m.inputs[0]); l.new(m.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color = stops[0][0], lin(stops[0][1]); e[1].position, e[1].color = stops[-1][0], lin(stops[-1][1])
    for p, c in stops[1:-1]: x = e.new(p); x.color = lin(c)
    l.new(r.outputs[0], n['Background'].inputs[0]); n['Background'].inputs[1].default_value = k
def nodemat(name, fn, rough=.6, kind='p'):
    m = D.materials.new(name); m.use_nodes = True; m['kind'] = kind; m['col'] = (1, 1, 1); t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; g = t.nodes.new('ShaderNodeNewGeometry'); s = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Position'], s.inputs[0]); fn(b, s.outputs, lambda k: t.nodes.new(k), t.links.new); return m
def uvw(n, l, u, v, su=1, sv=1, ou=0, ov=0):
    c = n('ShaderNodeCombineXYZ')
    for i, (q, k, o) in enumerate(((u, su, ou), (v, sv, ov))): m = n('ShaderNodeMath'); m.operation = 'MULTIPLY_ADD'; l(q, m.inputs[0]); m.inputs[1].default_value = k; m.inputs[2].default_value = o; l(m.outputs[0], c.inputs[i])
    return c.outputs[0]
def pic(n, l, path, vec): i = n('ShaderNodeTexImage'); i.image = D.images.load(path, check_existing=True); l(vec, i.inputs[0]); return i.outputs[0]
def less(n, l, a, v): m = n('ShaderNodeMath'); m.operation = 'LESS_THAN'; l(a, m.inputs[0]); m.inputs[1].default_value = v; return m.outputs[0]
def mix(n, l, f, a, b, mode='MIX'):
    m = n('ShaderNodeMixRGB'); m.blend_type = mode
    for i, q in ((0, f), (1, a), (2, b)):
        if hasattr(q, 'node'): l(q, m.inputs[i])
        else: m.inputs[i].default_value = q if i == 0 else lin(q)
    return m.outputs[0]
def noise(n, l, vec, sc, det=6): k = n('ShaderNodeTexNoise'); k.inputs['Scale'].default_value = sc; k.inputs['Detail'].default_value = det; l(vec, k.inputs['Vector']); return k.outputs['Fac']
def ramp(n, l, f, *st):
    r = n('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color = st[0][0], lin(st[0][1]); e[1].position, e[1].color = st[-1][0], lin(st[-1][1])
    for p, c in st[1:-1]: x = e.new(p); x.color = lin(c)
    l(f, r.inputs[0]); return r.outputs[0]
def brick(n, l, vec, w, h, m, a, b, c, off=.5):
    k = n('ShaderNodeTexBrick'); k.offset = off; l(vec, k.inputs['Vector']); k.inputs['Scale'].default_value = 1; k.inputs['Brick Width'].default_value = w; k.inputs['Row Height'].default_value = h; k.inputs['Mortar Size'].default_value = m
    for q, v in (('Color1', a), ('Color2', b), ('Mortar', c)): k.inputs[q].default_value = lin(v)
    return k.outputs['Color']
def planks(u, v, a, b, gap, w=.34, ln=4.2, rough=.6):
    def f(bs, p, n, l): c = brick(n, l, uvw(n, l, p[u], p[v]), ln, w, .012, a, b, gap, .37); g = noise(n, l, uvw(n, l, p[u], p[v], .5, 7), 2.2); l(mix(n, l, .45, c, ramp(n, l, g, (.3, 0x777777), (.7, 0xffffff)), 'MULTIPLY'), bs.inputs['Base Color'])
    return nodemat('pl' + u + v + str(a), f, rough)
def hexc(*a): return a
# --- profil: açıklık listeli düz duvar (XZ), dışa kalınlık ---
def holewall(length, height, holes, m, thick=.7):
    c = D.curves.new('w', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = thick / 2
    def sp(p): s = c.splines.new('POLY'); s.points.add(len(p) - 1); s.use_cyclic_u = True; [setattr(s.points[i], 'co', (x, y, 0, 1)) for i, (x, y) in enumerate(p)]
    sp([(0, 0), (length, 0), (length, height), (0, height)]); [sp(h) for h in holes]; o = D.objects.new('w', c); bpy.context.collection.objects.link(o); c.materials.append(m); return o
def arch(x, y, w, h, pt=0):  # pt>0 sivri kemer
    k = [(x - w / 2, y), (x + w / 2, y)]; r = w / 2 * (1 + pt); top = y + h - math.sqrt(max(r * r - (r - w / 2) ** 2, 0))
    a1 = math.acos((r - w / 2) / r); k += [(x + w / 2 - r + r * math.cos(a1 * i / 10), top + r * math.sin(a1 * i / 10)) for i in range(11)]; k += [(x - w / 2 + r - r * math.cos(a1 * i / 10), top + r * math.sin(a1 * i / 10)) for i in range(9 if pt else 9, -1, -1)]; return k
def rrect(x, y, w, h, r): return [(x + s * (w / 2 - r) + r * math.cos(a), y + h / 2 + t * (h / 2 - r) + r * math.sin(a)) for s, t, a0 in ((1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, 1.5 * pi)) for a in [a0 + i * pi / 12 for i in range(7)]]
def circ(x, y, r, n=48): return [(x + r * math.cos(i / n * 2 * pi), y + r * math.sin(i / n * 2 * pi)) for i in range(n)]
def side(o, sx, off=.35): o.matrix_world = Matrix(((0, 0, 1, sx * (HW + off)), (1, 0, 0, Y0), (0, 1, 0, 0), (0, 0, 0, 1))); return o
def back(o): o.matrix_world = Matrix(((1, 0, 0, -HW), (0, 0, 1, Y1), (0, 1, 0, 0), (0, 0, 0, 1))); return o
def strip(prof, m, y0=Y0, y1=Y1, seg=1):  # XZ profilini Y boyunca uzatır
    me = D.meshes.new('s'); v = [(x, y0 + (y1 - y0) * j / seg, z) for j in range(seg + 1) for x, z in prof]; n = len(prof); f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(seg) for i in range(n - 1)]; me.from_pydata(v, [], f); me.update(); o = D.objects.new('s', me); bpy.context.collection.objects.link(o); me.materials.append(m); me.shade_smooth(); return o
def torus(x, y, z, R, r, m, axis='z', seg=28, mats=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=8); o = bpy.context.object; o.location = (x, y, z); o.rotation_euler = {'z': (0, 0, 0), 'x': (0, pi / 2, 0), 'y': (pi / 2, 0, 0)}[axis]; o.data.materials.append(m); o.data.shade_smooth()
    if mats:
        o.data.materials.append(mats)
        for p in o.data.polygons: a = math.atan2(p.center.y, p.center.x) % (pi / 2); p.material_index = int(a < .5)
    return o
def conveyors(belt, rail, leg, roll):
    r = []
    for x, a, b in ((-10.6, 3, 37), (10.6, 3, 63)): r += [box(x, (a + b) / 2, .8, 1.5, b - a, .1, belt, 0)] + [box(x + s * .8, (a + b) / 2, .74, .1, b - a, .3, rail, .02) for s in (-1, 1)] + [box(x + s * .66, y, 0, .12, .12, .8, leg, 0) for s in (-1, 1) for y in np.arange(a + .5, b, 3.4)] + [cyl(x, a, .85, .13, 1.4, roll, .02, 16, 'x')]
    return r
def station(top, leg, tap, a, b, wood, soap, pail):
    WHITE, YEL = mat(0xf4f1ea), mat(0xf5b81c, 'p', .5); t = box(0, 0, 1.4, 5.6, 1.9, .14, top, .035, seg=3); cut = box(0, -.1, 1, 2.3, 1.25, 1, top, .12, seg=4); cut.hide_render = True; bo = t.modifiers.new('x', 'BOOLEAN'); bo.object = cut; bo.operation = 'DIFFERENCE'; t.modifiers.move(1, 0)
    st = [t, box(0, -.1, .72, 2.36, 1.31, .06, leg, .02)] + [box(s * 1.17, -.1, .72, .05, 1.31, .72, leg, .01) for s in (-1, 1)] + [box(0, -.1 + s * .645, .72, 2.36, .05, .72, leg, .01) for s in (-1, 1)] + [box(sx * 2.65, sy * .8, 0, .13, .13, 1.4, leg, .02) for sx in (-1, 1) for sy in (-1, 1)] + [box(0, .1, .3, 5.3, 1.5, .08, leg, .02), box(0, .93, 1.54, 5.6, .06, .5, top, .02), box(0, .93, 2.04, 5.66, .1, .05, a, .015)]
    st += [cyl(0, .72, 1.54, .13, .12, tap, .03, 24), tube([(0, .72, 1.6), (0, .72, 3.2), (0, .5, 3.62), (0, .05, 3.55), (0, -.02, 3.2)], .055, tap, 10), lathe(0, -.02, 2.98, [(0, 0), (.1, 0), (.12, .06), (.07, .26), (0, .27)], tap, 20)] + [q for s in (-1, 1) for q in (cyl(s * .32, .74, 1.54, .07, .16, tap, .02, 18), box(s * .42, .74, 1.7, .28, .07, .05, [a, b][s > 0], .02))]
    st += [lathe(1.45, .62, 1.54, [(0, 0), (.17, 0), (.2, .04), (.2, .42), (.12, .54), (.06, .58), (.06, .66), (0, .66)], soap, 26), box(1.45, .52, 2.18, .07, .26, .05, WHITE, .015), cyl(1.45, .62, 2.14, .045, .12, WHITE, .01, 14), cyl(1.45, .418, 1.76, .12, .012, YEL, 0, 22, 'y')]
    st += [box(2.05, y, 1.54, 1.1, .07, .1, wood, .02) for y in (-.5, .3)] + [cyl(1.6 + i * .15, y, 1.6, .02, .3, wood, 0, 8) for i in range(7) for y in (-.5, .3)] + [box(-.95, .78, 1.54, .5, .3, .05, a, .02), lathe(-1.6, .45, .38, [(0, 0), (.32, 0), (.42, .6), (.44, .6), (.44, .64), (.4, .64), (.3, .05), (0, .05)], b, 26), lathe(1.4, .1, .38, [(0, 0), (.5, 0), (.6, .2), (.6, .55), (.63, .56), (.56, .57), (.56, .22), (0, .06)], pail, 28)]
    return st, cut
def light(kind, e, col, loc, rot, size=1, sy=None):
    l = D.lights.new('l', kind); l.energy = e; l.color = col
    if kind == 'AREA':
        l.size = size
        if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    elif kind == 'SUN': l.angle = .02
    else: l.shadow_soft_size = size
    o = D.objects.new('l', l); o.location = loc; o.rotation_euler = rot; bpy.context.collection.objects.link(o); return o
def sun(e, col, v=(-.62, .34, -.52)): light('SUN', e, col, (0, 0, 20), Vector(v).to_track_quat('-Z', 'Y').to_euler())
room, pane = [], []; IRON = mat(0x2f3d42, 'p', .6)

if V == 'bogaz':
    sky([(0, 0x2f7f9c), (.47, 0x6fb7cc), (.5, 0xf2f6f2), (.62, 0xbfe2f5), (1, 0x4f9fe0)], 1.5); WH_, TEAL, NAVY, RED, WARM = mat(0xf3f1ea, 'p', .5), mat(0x1c8b94, 'p', .45), mat(0x17407f, 'p', .4), mat(0xdc4130, 'p', .45), mat(0xffd48a, 'e', 1, 9); ROPE, WOOD, BUOY = mat(0xc9a878, 'p', .8), mat(0xb98850, 'p', .6), mat(0x2fb3a8, 'p', .2)
    SW = planks('Z', 'Y', 0xf6f3ea, 0xe6e6dd, 0x9fb3b4, .32, 30, .55); BW = planks('Z', 'X', 0xf6f3ea, 0xe6e6dd, 0x9fb3b4, .32, 30, .55); RF = planks('Y', 'X', 0xe9ddc6, 0xd6c5a6, 0x8d7c60, .5, 6)
    for sx in (-1, 1):
        room.append(side(holewall(L, WH, [arch(y - Y0, 1.25, 5.3, 6.7) for y in wy], SW, .4), sx, .2))
        for y in wy: room += [box(sx * (HW + .1), y, 1.2, .62, 5.5, .14, NAVY, .03), box(sx * (HW + .2), y, 2.05, .08, 5.3, .08, WH_, .01)] + [box(sx * (HW + .2), y + k * .53, 1.3, .06, .06, .8, WH_, 0) for k in range(-4, 5)]
        for y in py: room += [box(sx * (HW - .15), y, 0, .5, .8, WH, SW, .02), box(sx * (HW - .15), y, 0, .6, .9, .5, NAVY, .02), box(sx * (HW - .15), y, 8.7, .66, .96, .3, TEAL, .03)]
        room.append(box(sx * (HW - .02), (Y0 + Y1) / 2, 8.35, .1, L, .22, NAVY, .02))
    room.append(back(holewall(2 * HW, WH + 6, [rrect(HW - 6.4, 1.3, 11.6, 6.9, .5), rrect(HW + 6.4, 1.3, 11.6, 6.9, .5), arch(HW, 9.1, 11, 3.6)], BW, .4))); room += [box(s * 6.4 + k * 2.9, Y1, 1.3, .12, .12, 6.9, WH_, 0) for s in (-1, 1) for k in (-1, 0, 1)] + [box(k * 1.8, Y1, 9.1, .12, .12, 3.5, WH_, 0) for k in (-2, -1, 0, 1, 2)] + [box(0, Y1 - .1, 8.4, 2 * HW, .5, .26, NAVY, .03)]
    RH = 5.2; sl = math.atan2(RH, HW + .7); ln = math.hypot(RH, HW + .7); room += [box(s * (HW + .7) / 2, (Y0 + Y1) / 2, WH + RH / 2, ln, L, .2, RF, 0, (0, s * sl, 0)) for s in (-1, 1)]
    for i in range(11):
        Y = Y0 + .5 + i * 6.8; room += [box(0, Y, WH - .15, 2 * HW, .3, .34, WH_, .03), box(0, Y, WH, .24, .24, RH - .2, WH_, 0)] + [box(s * (HW + .4) / 2, Y, WH + RH / 2 - .2, ln, .3, .34, WH_, 0, (0, s * sl, 0)) for s in (-1, 1)] + [tube([(s * 6.6, Y, WH), (s * 3.4, Y, WH + RH * .72)], .1, TEAL, 4, False) for s in (-1, 1)]
        if 0 < i < 10:  # sarkan ampul dizileri ve cam şamandıralar
            f = lambda t: (-12.4 + 24.8 * t, Y + 3.4, 8.9 - 1.5 * (1 - (2 * ((t * 2) % 1.0001) - 1) ** 2)); room.append(tube([f(k / 24) for k in range(25)], .022, IRON, 3, False)); room += [q for k in range(1, 24, 2) for q in (ball(f(k / 24)[0], Y + 3.4, f(k / 24)[2] - .14, .1, .1, .13, WARM, 8, 6),)]
            for s in (-1, 1): room += [tube([(s * 7.9, Y, WH), (s * 7.9, Y, 7.7)], .03, ROPE, 4, False), ball(s * 7.9, Y, 7.25, .46, .46, .46, [BUOY, mat(0xf0b13a, 'p', .25)][(i + (s > 0)) % 2], 18, 10)] + [torus(s * 7.9, Y, 7.25, .47, .025, ROPE, a, 18) for a in 'xy']
    for s, y in ((-1, 1.95), (1, 1.95), (-1, 36.45), (1, 36.45), (1, 43.35), (-1, 50.25)): room.append(torus(s * 12.5, y, 5.1, .62, .17, WH_, 'x', 28, RED))
    def boat(x, y, z, a):  # tavana asılı sandal
        global room
        me = D.meshes.new('b'); v, f = [], []; N, M = 15, 9
        for i in range(N):
            t = i / (N - 1) * 2 - 1; w = .85 * (1 - abs(t) ** 2.4) ** .7 + .01; h = .75 + .4 * t * t
            for j in range(M): q = j / (M - 1) * pi; v.append((math.cos(q) * w, t * 2.9, .75 + .4 * t * t - math.sin(q) ** .7 * h * (1 - abs(t) ** 6 * .5)))
        for i in range(N - 1):
            for j in range(M - 1): f.append((i * M + j, i * M + j + 1, (i + 1) * M + j + 1, (i + 1) * M + j))
        me.from_pydata(v, [], f); me.update(); o = D.objects.new('b', me); bpy.context.collection.objects.link(o); me.materials.append(TEAL); me.shade_smooth(); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .07; o.location = (x, y, z); o.rotation_euler = (0, 0, a); room.append(o); M4 = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z')
        for s in (-1, 1): room.append(tube([M4 @ Vector((s * (.85 * (1 - abs(t) ** 2.4) ** .7 + .02), t * 2.9, .77 + .4 * t * t)) for t in [k / 8 - 1 for k in range(17)]], .05, WH_, 5))
        for t in (-1.3, 0, 1.3): p = M4 @ Vector((0, t, .5)); room.append(box(p.x, p.y, p.z, 1.4, .3, .06, WOOD, .01, (0, 0, a)))
        for t in (-1.9, 1.9): p = M4 @ Vector((0, t, .7)); room += [tube([p + Vector((-.6, 0, 0)), (p.x, p.y, WH)], .03, ROPE, 4, False), tube([p + Vector((.6, 0, 0)), (p.x, p.y, WH)], .03, ROPE, 4, False)]
    boat(-5.2, 15.5, 7.2, 1.15); boat(5.2, 29.3, 7.2, -1.1)
    for i, (x, y) in enumerate([(-12.1, -3.4), (-12.1, -1.6), (12.1, -3.2), (12.1, -1.3), (12.1, .6), (-12.1, 5), (-12.1, 12), (12.1, 19), (-12.1, 26), (12.1, 33), (-12.1, 40)]):  # balık kasaları
        for k in range(1 + (i % 3 != 1) + (i < 4)):
            z = k * .55; room += [box(x, y, z, 1.1, 1.5, .08, WOOD, 0)] + [box(x + a * .54, y, z, .05, 1.5, .42, [WOOD, TEAL][i % 2], .01) for a in (-1, 1)] + [box(x, y + a * .74, z, 1.1, .05, .42, [WOOD, TEAL][i % 2], .01) for a in (-1, 1)] + [box(x, y, z + .3, 1, 1.4, .06, mat(0xe8f4f8), .02)] + [ball(x - .3 + (q % 3) * .3, y - .4 + (q // 3) * .5, z + .4, .09, .26, .06, mat(0x9fb6c4, 'p', .25), 10, 6) for q in range(6)]
    for sx in (-1, 1): room.append(tube([(sx * 12.45, 5 + 3.3 * t / 6, 7.6 - 1.2 * math.sin(t / 6 * pi * 4 % pi)) for t in range(-6, 60, 1)], .045, ROPE, 4))
    def fl(bs, p, n, l):
        v = uvw(n, l, p['X'], p['Y']); w = brick(n, l, v, 5.2, .42, .014, 0xc79a63, 0xa97a48, 0x4a3420, .37); g = noise(n, l, uvw(n, l, p['X'], p['Y'], .5, 6), 2); w = mix(n, l, .55, w, ramp(n, l, g, (.25, 0x8a8a8a), (.7, 0xffffff)), 'MULTIPLY'); ck = n('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 1; ck.inputs['Color1'].default_value = lin(0xf5f1e6); ck.inputs['Color2'].default_value = lin(0x2f7fb0); l(v, ck.inputs['Vector']); l(mix(n, l, less(n, l, p['Y'], 3), w, ck.outputs[0]), bs.inputs['Base Color'])
    FLOOR = nodemat('fl', fl, .45); room += conveyors(mat(0x2a3438, 'p', .8), TEAL, WH_, mat(0x9ea6aa, 'p', .4)); st, cut = station(planks('X', 'Y', 0xc48a4e, 0xa9703a, 0x5a3a1e, .3, 3, .35), WH_, mat(0xc9ced2, 'm', .3), NAVY, RED, mat(0xe9dcc0, 'p', .6), mat(0xf2b632, 'p', .3), mat(0x2f9fb0, 'p', .35))
    sun(15, (1, .92, .78)); [light('AREA', 300, (.8, .92, 1), (s * (HW + .1), y, 5), (0, s * pi / 2, 0), 5, 4) for y in wy for s in (-1, 1)]; light('AREA', 330, (1, .96, .9), (-4, -6, 8), (.9, 0, -.5), 5); light('AREA', 420, (.95, .97, 1), (0, 40, 12), (0, 0, 0), 14)

if V == 'saray':
    sky([(0, 0x3a2a3a), (.5, 0xd98a5a), (.6, 0x8a5a78), (1, 0x2a2f5a)], .25); IV, GOLD, RED, TQ, COP = mat(0xeadfc8, 'p', .6), mat(0xe0ac4a, 'p', .3), mat(0xa83a2c, 'p', .55), mat(0x1d8a92, 'p', .35), mat(0xd07a42, 'p', .3); WARM = mat(0xffc169, 'e', 1, 16); iz, mb, va = tiles.iznik(), tiles.marble(), tiles.vault()
    def wl(ax):
        def f(b, p, n, l):
            v = uvw(n, l, p[ax], p['Z']); st = brick(n, l, v, 1.5, .62, .012, 0xeadcc0, 0xdcc9a6, 0xb39c78); st = mix(n, l, .5, st, ramp(n, l, noise(n, l, v, .8, 8), (.3, 0xa8a090), (.7, 0xffffff)), 'MULTIPLY'); t = pic(n, l, iz, uvw(n, l, p[ax], p['Z'], .8, .8)); a = mix(n, l, less(n, l, p['Z'], 3.12), st, 0xd9a441); a = mix(n, l, less(n, l, p['Z'], 2.98), a, 0x17407f); l(mix(n, l, less(n, l, p['Z'], 2.8), a, t), b.inputs['Base Color'])
        return nodemat('w' + ax, f, .55)
    WX, WY = wl('Y'), wl('X'); cols = [0xd8362c, 0xf2b52c, 0x1fa0b8, 0x2f5fd0, 0x2f9f58, 0xf07a2a]
    for sx in (-1, 1):
        room.append(side(holewall(L, 8.6, [arch(y - Y0, 3.7, 2.9, 4.3, .5) for y in wy], WX, .7), sx))
        for i, y in enumerate(wy):
            for a in range(6):
                for b in range(9): pane.append(box(sx * (HW + .45), y - 1.25 + a * .5, 3.7 + b * .48, .04, .5, .48, mat(cols[(min(a, 5 - a) * 2 + b * (1 + (i % 2)) + i) % 6] if (a + b) % 2 else 0xffe2a8, 'e', 1, 3.4), 0))
            room += [box(sx * (HW + .4), y - 1.5 + a * .5, 3.7, .08, .05, 4.3, GOLD, 0) for a in range(7)] + [box(sx * (HW + .4), y, 3.7 + b * .48, .08, 2.9, .05, GOLD, 0) for b in range(10)] + [box(sx * (HW - .1), y, 3.5, .5, 3.5, .18, IV, .04)]
            room.append(tube([(sx * (HW - .02), a, z) for a, z in [(u + Y0, w) for u, w in arch(y - Y0, 3.7, 3.2, 4.5, .5)[1:]]], .08, GOLD, 5, False))
        for y in py: room += [box(sx * (HW - .15), y, 0, .5, .9, 7.7, IV, .03), box(sx * (HW - .15), y, 0, .62, 1.05, .6, TQ, .04), box(sx * (HW - .2), y, 7.3, .8, 1.15, .45, GOLD, .06), box(sx * (HW - .15), y, 2.86, .56, .96, .2, GOLD, .03)]
        room.append(box(sx * (HW - .05), (Y0 + Y1) / 2, 8.35, .3, L, .3, GOLD, .04))
    # sivri tonoz + kırmızı-beyaz kemerler
    R = 17.; a1 = math.acos((R - 13.3) / R); vp = [(13.3 - R + R * math.cos(a1 * i / 12), 8.4 + R * .42 * math.sin(a1 * i / 12)) for i in range(13)]; prof = vp + [(-x, z) for x, z in vp[-2::-1]]
    def vf(b, p, n, l): l(pic(n, l, va, uvw(n, l, p['X'], p['Y'], 1 / 6.9, 1 / 6.9, .5, -1.95 / 6.9 + .5)), b.inputs['Base Color'])
    room.append(strip(prof, nodemat('vt', vf, .6)))
    for y in py + [61.6]:
        for i in range(len(prof) - 1):
            (xa, za), (xb, zb) = prof[i], prof[i + 1]
            for h in (0, 1): t0, t1 = h / 2, (h + 1) / 2; x0, z0, x1, z1 = xa + (xb - xa) * t0, za + (zb - za) * t0, xa + (xb - xa) * t1, za + (zb - za) * t1; d = math.hypot(x1 - x0, z1 - z0); room.append(box((x0 + x1) / 2, y, (z0 + z1) / 2 - .5, d + .04, .8, .5, [RED, IV][(i * 2 + h) % 2], 0, (0, -math.atan2(z1 - z0, x1 - x0), 0)))
    top = [(x + HW, z) for x, z in prof]; bk = D.curves.new('w', 'CURVE'); room.append(back(holewall(2 * HW, 15.8, [circ(HW, 11, 2.2, 32), arch(HW - 9.6, 3.7, 2.9, 4.3, .5), arch(HW + 9.6, 3.7, 2.9, 4.3, .5)], WY, .7)))
    for x, z, r in ((0, 11, 2.2),): pane.append(cyl(0, Y1 + .3, 11, 2.25, .05, mat(0xffc65a, 'e', 1, 3.4), 0, 32, 'y')); room += [torus(0, Y1 - .05, 11, 2.3, .14, GOLD, 'y', 36)] + [tube([(0, Y1 - .02, 11), (2.2 * math.cos(k * pi / 6), Y1 - .02, 11 + 2.2 * math.sin(k * pi / 6))], .05, GOLD, 4, False) for k in range(12)] + [torus(0, Y1 - .02, 11, 1.1, .06, GOLD, 'y', 28)]
    for s in (-1, 1): pane += [box(s * 9.6 - 1.25 + a * .5, Y1 + .45, 3.7 + b * .48, .5, .04, .48, mat(cols[(a + b * 2) % 6] if (a + b) % 2 else 0xffe2a8, 'e', 1, 3.4), 0) for a in range(6) for b in range(9)]; room += [box(s * 9.6 - 1.5 + a * .5, Y1 + .4, 3.7, .05, .08, 4.3, GOLD, 0) for a in range(7)] + [box(s * 9.6, Y1 + .4, 3.7 + b * .48, 2.9, .08, .05, GOLD, 0) for b in range(10)]
    # kandiller
    for i in range(1, 9):
        for s in (-1, 1):
            Y = py[i - 1] + 3.45; X = s * 7.6; room += [torus(X, Y, 6.7, 1.05, .05, GOLD), torus(X, Y, 7.15, .55, .04, GOLD)] + [tube([(X + 1.05 * math.cos(a), Y + 1.05 * math.sin(a), 6.7), (X, Y, 9), (X, Y, 12.4)], .02, GOLD, 3, False) for a in (0, 2.094, 4.189)] + [q for k in range(8) for a in [k * pi / 4] for q in (lathe(X + 1.05 * math.cos(a), Y + 1.05 * math.sin(a), 6.3, [(0, 0), (.09, .03), (.13, .16), (.1, .3), (.13, .38), (.11, .38), (0, .1)], mat(0x58c8d0, 'p', .15), 10), ball(X + 1.05 * math.cos(a), Y + 1.05 * math.sin(a), 6.72, .075, .075, .13, WARM, 8, 6))]; light('POINT', 95, (1, .7, .38), (X, Y, 6.1), (0, 0, 0), .5)
    # bakır kazanlar ve raflar
    ck = lambda x, y, z, r: [lathe(x, y, z, [(0, 0), (r * .7, 0), (r, r * .35), (r * .98, r * .95), (r * 1.1, r * 1.02), (r * 1.08, r * 1.1), (r * .9, r), (r * .88, r * .4), (0, r * .15)], COP, 26)] + [torus(x + s * r * 1.05, y, z + r * .75, r * .2, r * .05, COP, 'y', 14) for s in (-1, 1)]
    for i, (x, y, r) in enumerate([(-12, 5.2, .75), (-12, 12.4, .6), (12, 5.6, .8), (12.1, 12.2, .55), (-12, 19.2, .8), (12, 26, .8), (-12, 33, .7), (12, 39.8, .75), (-12, 46.6, .8), (12, 53.5, .7)]): room += ck(x, y, 0, r)
    for sx in (-1, 1):
        for y in (-2.6, 0): room += [box(sx * 12.2, y, z, 1.1, 2.4, .1, mat(0x8a5a30, 'p', .5), .02) for z in (1.2, 2.3)] + [box(sx * 12.2, y + e, 0, 1, .1, 2.4, GOLD, .01) for e in (-1.15, 1.15)] + [q for i in range(3) for z in (1.3, 2.4) for q in ck(sx * 12.1, y - .75 + i * .75, z, .2 + .05 * ((i + int(z)) % 3))]
    def fl(b, p, n, l): l(pic(n, l, mb, uvw(n, l, p['X'], p['Y'], 1 / 4.4, 1 / 4.4, .5, 0)), b.inputs['Base Color'])
    FLOOR = nodemat('fl', fl, .3); room += conveyors(mat(0x5a2430, 'p', .8), GOLD, mat(0x8a5a30, 'p', .5), GOLD)
    def mr(b, p, n, l): v = uvw(n, l, p['X'], p['Y']); l(ramp(n, l, noise(n, l, v, 1.1, 12), (.4, 0xf3eee4), (.5, 0xcfc6b8), (.56, 0xf6f2ea)), b.inputs['Base Color'])
    st, cut = station(nodemat('mr', mr, .2), IV, mat(0xe6b04a, 'm', .25), TQ, RED, mat(0x9a6432, 'p', .5), mat(0x1c8f96, 'p', .25), COP); st += [box(0, -.97, 1.44, 5.62, .03, .07, GOLD, .01)]
    sun(6.5, (1, .62, .36)); light('AREA', 300, (1, .82, .6), (-4, -6, 8), (.9, 0, -.5), 5); light('AREA', 500, (1, .74, .5), (0, 40, 12), (0, 0, 0), 14); [light('AREA', 40, (1, .7, .45), (s * (HW - .1), y, 5.6), (0, s * pi / 2, 0), 2.6, 3.6) for y in wy for s in (-1, 1)]

if V == 'uzay':
    sky([(0, 0x0a1430), (.5, 0x101830), (1, 0x05060f)], .3); WH_, GR, OR, DK = mat(0xe8ecef, 'p', .4), mat(0x9aa4ae, 'p', .45), mat(0xf07a22, 'p', .4), mat(0x2b313b, 'p', .5); CY, LW, MG = mat(0x49e6ff, 'e', 1, 9), mat(0xeaf6ff, 'e', 1, 11), mat(0xff5fb0, 'e', 1, 6); pa, dk = tiles.panel(), tiles.panel(True)
    pm = lambda ax, bx: nodemat('p' + ax + bx, lambda b, p, n, l: l(pic(n, l, pa, uvw(n, l, p[ax], p[bx], 1 / 6.9, 1 / 6.9, -.28, 0)), b.inputs['Base Color']), .45); PY, PX, PC = pm('Y', 'Z'), pm('X', 'Z'), pm('Y', 'X')
    for sx in (-1, 1):
        room.append(side(holewall(L, 8, [rrect(y - Y0, 2.7, 5.1, 4.5, 1.1) for y in wy], PY, .6), sx, .3))
        for y in wy: room += [tube([(sx * (HW - .02), a + Y0, z) for a, z in rrect(y - Y0, 2.62, 5.26, 4.66, 1.15) + [rrect(y - Y0, 2.62, 5.26, 4.66, 1.15)[0]]], .11, DK, 6, False), box(sx * (HW + .3), y, 2.7, .07, .09, 4.5, GR, 0), box(sx * (HW - .08), y, 2.12, .16, 3.4, .07, CY, 0)]
        room += [strip([(sx * 13, 8), (sx * 8.2, 12.9)][::sx], PC), box(sx * 9.35, (Y0 + 3 + Y1) / 2 + 1.5, 0, .14, L - 10, .03, CY, 0), tube([(sx * 12.6, Y0 + 1, 7.75), (sx * 12.6, 60, 7.75)], .13, OR, 8, False), tube([(sx * 12.3, Y0 + 1, 8.15), (sx * 12.3, 60, 8.15)], .09, GR, 8, False)]
        for y in py:  # kaburga
            pr = [(12.6, 0), (12.6, 7.8), (8, 12.5), (0, 12.5)]; room += [box(sx * (HW - .15), y, 0, .5, 1, 8, WH_, .06), box(sx * 10.45, y, 10.05, 6.9, 1, .5, WH_, .06, (0, sx * math.atan2(4.9, 4.8), 0)), box(sx * (HW - .42), y, .35, .06, .5, 1.9, OR, .02), box(sx * (HW - .15), y - .52, .3, .3, .05, 7.4, CY, 0), box(sx * (HW - .15), y, 0, .62, 1.1, .3, DK, .04)]
    room += [box(0, (Y0 + Y1) / 2, 12.9, 16.6, L, .2, PC, 0)] + [box(0, y, 12.4, 16.6, 1, .5, WH_, .05) for y in py] + [box(s * 3.4, y, 12.72, .5, 4.6, .12, LW, .02) for y in wy for s in (-1, 1)] + [box(s * 5.8, (Y0 + Y1) / 2, 12.3, .5, L, .35, GR, .05) for s in (-1, 1)]
    room.append(back(holewall(2 * HW, 13.2, [circ(HW, 7.2, 5.6)], PX, .7))); room += [torus(0, Y1 - .1, 7.2, 5.75, .28, DK, 'y', 56), torus(0, Y1 - .4, 7.2, 6.15, .07, CY, 'y', 56)] + [box(0, Y1, 7.2 - 5.6, .16, .16, 11.2, GR, 0), box(0, Y1, 7.12, 11.2, .16, .16, GR, 0)]
    for i, (x, y) in enumerate([(-12, -3.6), (12, -3.4), (12, -1.2), (-12, 5.2), (12, 12.4), (-12, 19), (12, 26), (-12, 33), (12, 40), (-12, 46.8)]):  # kargo kutuları
        for k in range(1 + (i % 2 == 0)): z = k * 1.12; m = [OR, WH_, mat(0x3a6fd0, 'p', .4)][(i + k) % 3]; room += [box(x, y, z, 1.35, 1.7, 1.08, m, .1), box(x - (.69 if x > 0 else -.69), y, z + .34, .03, .8, .4, DK, .02), box(x - (.71 if x > 0 else -.71), y + .2, z + .62, .02, .12, .06, CY, 0)] + [box(x + a * .55, y, z, .12, 1.76, 1.1, GR, .02) for a in (-1, 1)]
    def fl(b, p, n, l): l(pic(n, l, dk, uvw(n, l, p['X'], p['Y'], 1 / 8, 1 / 8)), b.inputs['Base Color'])
    FLOOR = nodemat('fl', fl, .3); room += conveyors(mat(0x14181e, 'p', .7), CY, GR, GR) if False else conveyors(mat(0x14181e, 'p', .7), OR, GR, GR)
    st, cut = station(mat(0xdde2e6, 'p', .3), DK, mat(0xc9ced2, 'm', .25), OR, mat(0x2f7fe0, 'p', .35), mat(0x8f9aa6, 'p', .4), mat(0x8a5fe0, 'p', .3), GR); st += [box(0, -.965, 1.44, 5.4, .02, .05, CY, 0), box(0, .89, 1.62, 5.2, .02, .05, CY, 0)]
    sun(9, (1, .95, .88)); [light('AREA', 150, (.4, .62, 1), (s * (HW - .1), y, 5), (0, s * pi / 2, 0), 4, 4) for y in wy for s in (-1, 1)]; light('AREA', 300, (.92, .96, 1), (-4, -6, 8), (.9, 0, -.5), 5); [light('AREA', 230, (.9, .96, 1), (0, y, 12.2), (0, 0, 0), 5, 4) for y in wy]

fl_ = box(0, (Y0 + Y1) / 2, -.1, 2 * HW + .2, L, .1, FLOOR, 0); bpy.context.view_layer.update(); ST = join(st, 'station'); D.objects.remove(cut); ROOM, FL = join(room, 'room'), join([fl_], 'floor'); PN = join(pane, 'pane') if pane else None
def clip(o):  # ağ dışı yüz sayısı
    o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
print(V, 'üçgen', clip(ROOM), clip(ST), flush=True)
if PREV:
    lathe(0, 48, 0, [(12, 0), (7, 5), (2, 10), (0, 11)], mat(0xd8cfc0), 30); S.cycles.samples = 12
    def cam(loc, rot, lens, w, h, f): c = D.cameras.new('c'); c.lens = lens; o = D.objects.new('c', c); o.location = loc; o.rotation_euler = rot; bpy.context.collection.objects.link(o); S.camera = o; S.render.resolution_x = w; S.render.resolution_y = h; S.render.filepath = f; bpy.ops.render.render(write_still=True)
    cam((0, -5.6, 8.6), (1.33, 0, 0), 24, 600, 440, sys.argv[3]); cam((0, -5.2, 3.6), (1.52, 0, 0), 26, 600, 440, sys.argv[3].replace('.png', '2.png')); sys.exit()
def bake(o, size, name, flat=False):
    S.cycles.samples = {'floor': 64, 'station': 84, 'room': 52}[name]; S.cycles.max_bounces = 5; me = o.data; uv = me.uv_layers.new(name='bk'); me.uv_layers.active = uv; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    if flat:
        for q in me.loops: c = me.vertices[q.vertex_index].co; uv.data[q.index].uv = ((c.x + HW + .1) / (2 * HW + .2), (c.y - Y0) / L)
    else: bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.0015 if size[0] > 2000 else .003, area_weight=.0, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    im = D.images.new(name, *size, float_buffer=True)
    for m in me.materials: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n
    bpy.ops.object.bake(type='COMBINED', pass_filter={'EMIT', 'DIRECT', 'INDIRECT', 'DIFFUSE'}, margin=6); a = np.zeros(size[0] * size[1] * 4, 'f'); im.pixels.foreach_get(a); a = a.reshape(size[1], size[0], 4)[::-1, :, :3]
    from PIL import Image, ImageFilter; e = (np.clip(a / 3, 0, 1) ** (1 / 2.2) * 255 + .5).astype('u1'); Image.fromarray(e).filter(ImageFilter.MedianFilter(3)).save(os.path.join(OUT, name + '.jpg'), quality=86, subsampling=0); print(V, name, 'tamam', a.mean(), flush=True); return export(o, uv='bk')
k = Q ** .5; sz = lambda w, h: (int(w * k) // 4 * 4, int(h * k) // 4 * 4); what = os.environ.get('ONLY', 'floor,station,room,env').split(','); part = {}
if 'floor' in what: part['floor'] = bake(FL, sz(1024, 2560), 'floor', True)
if 'station' in what: part['station'] = bake(ST, sz(1536, 1536), 'station')
if 'room' in what: part['room'] = bake(ROOM, sz(2560, 2560), 'room'); part['pane'] = export(PN) if PN else {}
for k_, v_ in part.items(): open(os.path.join(OUT, f'geo_{k_}.js'), 'w').write('// Blender ile üretildi: blender/venues.py\nexport default ' + json.dumps(v_, separators=(',', ':')) + ';\n')
if 'env' in what:
    c = D.cameras.new('c'); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; o = D.objects.new('c', c); o.location = (0, 6, 4.2); o.rotation_euler = (pi / 2, 0, 0); bpy.context.collection.objects.link(o); S.camera = o; S.render.resolution_x = 512; S.render.resolution_y = 256; S.cycles.samples = 120; S.render.image_settings.file_format = 'OPEN_EXR'; f = f'/tmp/env{NO}.exr'; S.render.filepath = f; bpy.ops.render.render(write_still=True); im = D.images.load(f); a = np.zeros(512 * 256 * 4, 'f'); im.pixels.foreach_get(a); a = a.reshape(256, 512, 4)[::-1, :, :3]
    from PIL import Image; Image.fromarray((np.clip(a / 16, 0, 1) ** (1 / 3) * 255 + .5).astype('u1')).save(os.path.join(OUT, 'env.png')); print(V, 'env', a.max(), a.mean(), flush=True)
