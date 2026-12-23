# Depo + lavabo: ışığı dokuya pişirir -> game/hall.js, *.jpg, env.png.  Önizleme: hall.py prev dosya.png
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from lib import *
OUT = os.path.join(OUT, 'v0')
PREV = len(sys.argv) > 1 and sys.argv[1] == 'prev'; Q = float(os.environ.get('Q', 1))
S = reset(48 if PREV else int(160 * Q)); nt = S.world.node_tree; nt.nodes['Background'].inputs[0].default_value = (.95, .82, .68, 1); nt.nodes['Background'].inputs[1].default_value = .35
HW, Y0, Y1, WH = 13, -7, 62, 9.5
def nodemat(name, fn, kind='p'):
    m = D.materials.new(name); m.use_nodes = True; m['kind'] = kind; m['col'] = (1, 1, 1); t = m.node_tree; b = t.nodes['Principled BSDF']; fn(t, b, lambda k: t.nodes.new(k), t.links.new); return m
def ramp(n, stops):
    r = n('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color = stops[0][0], lin(stops[0][1]); e[1].position, e[1].color = stops[-1][0], lin(stops[-1][1])
    for p, c in stops[1:-1]: x = e.new(p); x.color = lin(c)
    return r
def wall(axis):
    def f(t, b, n, l):
        g = n('ShaderNodeNewGeometry'); s = n('ShaderNodeSeparateXYZ'); l(g.outputs['Position'], s.inputs[0]); c = n('ShaderNodeCombineXYZ'); l(s.outputs[axis], c.inputs[0]); l(s.outputs['Z'], c.inputs[1])
        br = n('ShaderNodeTexBrick'); l(c.outputs[0], br.inputs['Vector']); br.inputs['Scale'].default_value = 1; br.inputs['Brick Width'].default_value = .8; br.inputs['Row Height'].default_value = .28; br.inputs['Mortar Size'].default_value = .022; br.inputs['Color1'].default_value = lin(0xb5613f); br.inputs['Color2'].default_value = lin(0x8e4630); br.inputs['Mortar'].default_value = lin(0xc9b49a)
        no = n('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .5; no.inputs['Detail'].default_value = 8; l(c.outputs[0], no.inputs['Vector']); mx = n('ShaderNodeMixRGB'); mx.blend_type = 'OVERLAY'; mx.inputs[0].default_value = .75; l(br.outputs['Color'], mx.inputs[1]); l(no.outputs['Fac'], mx.inputs[2])
        ti = n('ShaderNodeTexBrick'); ti.offset = 0; l(c.outputs[0], ti.inputs['Vector']); ti.inputs['Scale'].default_value = 1; ti.inputs['Brick Width'].default_value = .5; ti.inputs['Row Height'].default_value = .5; ti.inputs['Mortar Size'].default_value = .014; ti.inputs['Color1'].default_value = lin(0xf6f2e8); ti.inputs['Color2'].default_value = lin(0xe9e3d4); ti.inputs['Mortar'].default_value = lin(0xa9a08f)
        def step(v, inv=False): m = n('ShaderNodeMath'); m.operation = 'LESS_THAN'; l(s.outputs['Z'], m.inputs[0]); m.inputs[1].default_value = v; return m
        a = n('ShaderNodeMixRGB'); l(step(3).outputs[0], a.inputs[0]); l(mx.outputs[0], a.inputs[1]); a.inputs[2].default_value = lin(0x1f4fa8); q = n('ShaderNodeMixRGB'); l(step(2.75).outputs[0], q.inputs[0]); l(a.outputs[0], q.inputs[1]); l(ti.outputs['Color'], q.inputs[2]); l(q.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .8
    return nodemat('wall' + axis, f)
def floorf(t, b, n, l):
    g = n('ShaderNodeNewGeometry'); s = n('ShaderNodeSeparateXYZ'); l(g.outputs['Position'], s.inputs[0]); no = n('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .35; no.inputs['Detail'].default_value = 10; no.inputs['Roughness'].default_value = .65; l(g.outputs['Position'], no.inputs['Vector']); r = ramp(n, [(.3, 0x8d8272), (.5, 0xb3a792), (.72, 0xcabfa8)]); l(no.outputs['Fac'], r.inputs[0])
    ck = n('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 1; ck.inputs['Color1'].default_value = lin(0xf3ecdd); ck.inputs['Color2'].default_value = lin(0x3f68b0); l(g.outputs['Position'], ck.inputs['Vector']); d = n('ShaderNodeMixRGB'); d.blend_type = 'MULTIPLY'; d.inputs[0].default_value = .5; l(ck.outputs['Color'], d.inputs[1]); l(r.outputs[0], d.inputs[2])
    m = n('ShaderNodeMath'); m.operation = 'LESS_THAN'; l(s.outputs['Y'], m.inputs[0]); m.inputs[1].default_value = 3; x = n('ShaderNodeMixRGB'); l(m.outputs[0], x.inputs[0]); l(r.outputs[0], x.inputs[1]); l(d.outputs[0], x.inputs[2])
    ab = n('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; l(s.outputs['X'], ab.inputs[0]); cmp = n('ShaderNodeMath'); cmp.operation = 'COMPARE'; l(ab.outputs[0], cmp.inputs[0]); cmp.inputs[1].default_value = 9.35; cmp.inputs[2].default_value = .09; gt = n('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; l(s.outputs['Y'], gt.inputs[0]); gt.inputs[1].default_value = 3; mu = n('ShaderNodeMath'); mu.operation = 'MULTIPLY'; l(cmp.outputs[0], mu.inputs[0]); l(gt.outputs[0], mu.inputs[1]); y = n('ShaderNodeMixRGB'); l(mu.outputs[0], y.inputs[0]); l(x.outputs[0], y.inputs[1]); y.inputs[2].default_value = lin(0xe9b62c); l(y.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .6
def wood(t, b, n, l):
    g = n('ShaderNodeNewGeometry'); mp = n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.25, 2.2, 2.2); l(g.outputs['Position'], mp.inputs[0]); no = n('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1.2; no.inputs['Detail'].default_value = 6; l(mp.outputs[0], no.inputs['Vector']); r = ramp(n, [(.3, 0x5f3f27), (.55, 0x8d633f), (.75, 0xab7f55)]); l(no.outputs['Fac'], r.inputs[0]); l(r.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .75
WX, WY, FLOOR, WOODM = wall('Y'), wall('X'), nodemat('floor', floorf), nodemat('wood', wood)
IRON, STEEL, PANE, WHITE, COB = mat(0x2f3d42, 'p', .6), mat(0x9ea6aa, 'p', .5), mat(0xfff0d2, 'e', 1, 5), mat(0xf4f1ea), mat(0x1f4fa8, 'p', .35); STEEL['kind'] = 'm'; BELT, YEL, RED, LAMP = mat(0x25282a, 'p', .8), mat(0xf5b81c, 'p', .5), mat(0xd8392b, 'p', .4), mat(0xffd08a, 'e', 1, 14)

def archwall(length, height, arches, m, thick=.7):  # XZ düzleminde, dışa kalınlık
    c = D.curves.new('w', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = thick / 2
    def sp(pts): s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = True; [setattr(s.points[i], 'co', (x, y, 0, 1)) for i, (x, y) in enumerate(pts)]
    sp([(0, 0), (length, 0), (length, height), (0, height)])
    for x, y, w, h, rnd in arches:
        if rnd: sp([(x + w * math.cos(a / 40 * 2 * math.pi), y + w * math.sin(a / 40 * 2 * math.pi)) for a in range(40)])
        else: sp([(x - w / 2, y), (x + w / 2, y)] + [(x + w / 2 * math.cos(a / 16 * math.pi), y + h - w / 2 + w / 2 * math.sin(a / 16 * math.pi)) for a in range(17)])
    o = D.objects.new('w', c); bpy.context.collection.objects.link(o); c.materials.append(m); return o
room = []; L = Y1 - Y0; wy = [5.5 + i * 6.9 for i in range(9)]
for sx in (-1, 1):
    w = archwall(L, WH, [(y, 3.6, 3.6, 5, 0) for y in wy], WX); w.matrix_world = Matrix(((0, 0, 1, sx * (HW + .35)), (1, 0, 0, Y0), (0, 1, 0, 0), (0, 0, 0, 1))); room.append(w)
    for y in wy:
        Y = Y0 + y; room.append(box(sx * (HW + .5), Y, 3.6, .04, 3.6, 5, PANE, 0))
        room += [box(sx * (HW + .4), Y + k * .9, 3.6, .1, .09, 5, IRON, 0) for k in (-1, 0, 1)] + [box(sx * (HW + .4), Y, z, .1, 3.6, .09, IRON, 0) for z in (4.7, 5.8, 6.9)] + [box(sx * (HW - .08), Y, 3.42, .5, 4, .18, mat(0xe2d8c4), .04)]
        room.append(box(sx * (HW - .15), Y + 3.45, 0, .5, .8, WH, WX, 0))
bk = archwall(2 * HW, WH + 6, [(HW + 10.5, .01, 3.4, 4.6, 0), (HW, 10.4, 2.7, 0, 1)], WY); bk.matrix_world = Matrix(((1, 0, 0, -HW), (0, 0, 1, Y1), (0, 1, 0, 0), (0, 0, 0, 1))); room += [bk, cyl(0, Y1 + .3, 10.4, 2.75, .05, PANE, 0, 40, 'y'), box(10.5, Y1 + 1.2, 0, 3.6, .05, 4.8, PANE, 0)] + [box(k * .9, Y1 + .1, 7.7, .1, .1, 5.4, IRON, 0) for k in (-2, -1, 0, 1, 2)] + [box(0, Y1 + .1, z, 5.4, .1, .1, IRON, 0) for z in (9, 10.4, 11.8)]
RH = 5.2; sl = math.atan2(RH, HW + .7); ln = math.hypot(RH, HW + .7)
for sx in (-1, 1): room.append(box(sx * (HW + .7) / 2, (Y0 + Y1) / 2, WH + RH / 2, ln, L, .2, WOODM, 0, (0, sx * sl, 0))); room += [box(sx * 6, Y, WH + RH * (1 - 6 / (HW + .7)) - .02, 3.2, 3.2, .1, PANE, 0, (0, sx * sl, 0)) for Y in range(-2, 60, 9)]
for i in range(11):
    Y = Y0 + .5 + i * 6.8; room += [box(0, Y, WH - .15, 2 * HW, .26, .3, IRON, .02), box(0, Y, WH, .22, .22, RH - .2, IRON, 0)] + [box(sx * (HW + .4) / 2, Y, WH + RH / 2 - .2, ln, .26, .3, IRON, 0, (0, sx * sl, 0)) for sx in (-1, 1)] + [tube([(sx * 6.6, Y, WH), (sx * 3.4, Y, WH + RH * .72), (0, Y, WH + .1)], .09, IRON, 4, False) for sx in (-1, 1)]
    if i and i < 10: room += [q for sx in (-1, 1) for q in (tube([(sx * 7.9, Y, WH), (sx * 7.9, Y, 7.5)], .03, IRON, 4, False), lathe(sx * 7.9, Y, 6.8, [(0, .72), (.12, .7), (.2, .5), (.75, .12), (.8, 0), (.72, .06), (.2, .4), (0, .42)], COB, 24), ball(sx * 7.9, Y, 6.98, .22, .22, .22, LAMP, 14, 8))]
for x, a, b in ((-10.6, 3, 37), (10.6, 3, 63)):
    room += [box(x, (a + b) / 2, .8, 1.5, b - a, .1, BELT, 0)] + [box(x + s * .8, (a + b) / 2, .74, .1, b - a, .3, YEL, .02) for s in (-1, 1)] + [box(x + s * .66, y, 0, .12, .12, .8, IRON, 0) for s in (-1, 1) for y in np.arange(a + .5, b, 3.4)] + [cyl(x, a, .85, .13, 1.4, STEEL, .02, 16, 'x')]
# duvar süsleri: bakır boru, raflar, tabela, saat
room += [tube([(-12.6, Y0 + 1, 3.25), (-12.6, 20, 3.25), (-12.6, 58, 3.25)], .13, mat(0xc77742, 'p', .4), 8, False), tube([(12.6, Y0 + 1, 3.3), (12.6, 58, 3.3)], .1, mat(0xc77742, 'p', .4), 8, False)]
for sx in (-1, 1):
    for y in (-3.4, 0): room += [box(sx * 12.2, y, z, 1.1, 2.6, .1, mat(0xb5793f), .02) for z in (1.2, 2.3)] + [box(sx * 12.2, y + e, 0, 1, .1, 2.4, IRON, 0) for e in (-1.3, 1.3)] + [lathe(sx * 12.1, y - .8 + i * .8, z + .1, [(0, 0), (.25, 0), (.36, .1 + .05 * i), (.34, .1 + .06 * i), (0, .08)], [WHITE, COB, RED][(i + (z > 2)) % 3], 18) for i in range(3) for z in (1.2, 2.3)]
fl = box(0, (Y0 + Y1) / 2, -.1, 2 * HW + .2, L, .1, FLOOR, 0); room = [o for o in room if o]
# --- lavabo ---
top = box(0, 0, 1.4, 5.6, 1.9, .14, STEEL, .035, seg=3); cut = box(0, -.1, 1, 2.3, 1.25, 1, STEEL, .12, seg=4); cut.hide_render = True; cut.hide_viewport = False; bo = top.modifiers.new('x', 'BOOLEAN'); bo.object = cut; bo.operation = 'DIFFERENCE'; top.modifiers.move(1, 0)
st = [top, box(0, -.1, .72, 2.36, 1.31, .06, STEEL, .02)] + [box(s * 1.17, -.1, .72, .05, 1.31, .72, STEEL, .01) for s in (-1, 1)] + [box(0, -.1 + s * .645, .72, 2.36, .05, .72, STEEL, .01) for s in (-1, 1)] + [box(sx * 2.65, sy * .8, 0, .13, .13, 1.4, STEEL, .02) for sx in (-1, 1) for sy in (-1, 1)] + [box(0, .1, .3, 5.3, 1.5, .08, STEEL, .02), box(0, .93, 1.54, 5.6, .06, .5, STEEL, .02)]
st += [cyl(0, .72, 1.54, .13, .12, STEEL, .03, 24), tube([(0, .72, 1.6), (0, .72, 3.2), (0, .5, 3.62), (0, .05, 3.55), (0, -.02, 3.2)], .055, STEEL, 10), lathe(0, -.02, 2.98, [(0, 0), (.1, 0), (.12, .06), (.07, .26), (0, .27)], mat(0x2d3336), 20)] + [q for s in (-1, 1) for q in (cyl(s * .32, .74, 1.54, .07, .16, STEEL, .02, 18), box(s * .42, .74, 1.7, .28, .07, .05, [COB, RED][s > 0], .02))]
st += [lathe(1.45, .62, 1.54, [(0, 0), (.17, 0), (.2, .04), (.2, .42), (.12, .54), (.06, .58), (.06, .66), (0, .66)], mat(0x3fae5a, 'p', .3), 26), box(1.45, .52, 2.18, .07, .26, .05, WHITE, .015), cyl(1.45, .62, 2.14, .045, .12, WHITE, .01, 14), cyl(1.45, .418, 1.76, .12, .012, YEL, 0, 22, 'y')]
st += [box(2.05, y, 1.54, 1.1, .07, .1, mat(0xb5793f), .02) for y in (-.5, .3)] + [cyl(1.6 + i * .15, y, 1.6, .02, .3, mat(0xb5793f), 0, 8) for i in range(7) for y in (-.5, .3)] + [box(-.95, .78, 1.54, .5, .3, .05, COB, .02)]
st += [lathe(-1.6, .45, .38, [(0, 0), (.32, 0), (.42, .6), (.44, .6), (.44, .64), (.4, .64), (.3, .05), (0, .05)], RED, 26), lathe(1.4, .1, .38, [(0, 0), (.5, 0), (.6, .2), (.6, .55), (.63, .56), (.56, .57), (.56, .22), (0, .06)], mat(0xc8ccd0), 28)]

# --- ışık ---
def light(kind, e, col, loc, rot, size=1): l = D.lights.new('l', kind); l.energy = e; l.color = col; (setattr(l, 'size', size) if kind == 'AREA' else setattr(l, 'angle', .02)); o = D.objects.new('l', l); o.location = loc; o.rotation_euler = rot; bpy.context.collection.objects.link(o); return o
v = Vector((-.62, .34, -.52)); light('SUN', 15, (1, .74, .46), (0, 0, 20), v.to_track_quat('-Z', 'Y').to_euler())
for y in wy:
    for sx in (-1, 1): a = light('AREA', 260, (.72, .86, 1) if sx < 0 else (1, .86, .68), (sx * (HW + .2), Y0 + y, 6), (0, sx * math.pi / 2, 0), 4)
light('AREA', 330, (1, .9, .78), (-4, -6, 8), (.9, 0, -.5), 5); light('AREA', 560, (1, .88, .72), (0, 40, 12), (.0, 0, 0), 14)
for o in list(room): 
    if o.type == 'MESH' and o.data.materials and o.data.materials[0] == PANE: o.visible_shadow = False
D.objects.remove(cut) if False else None
ROOM, FL, ST = join([o for o in room], 'room'), join([fl], 'floor'), None
bpy.context.view_layer.update(); ST = join(st, 'station'); D.objects.remove(cut)
# pane gölge yapmasın: ayrı nesne
bpy.ops.object.select_all(action='DESELECT'); ROOM.select_set(True); bpy.context.view_layer.objects.active = ROOM; pid = [m.name for m in ROOM.data.materials].index(PANE.name)
for p in ROOM.data.polygons: p.select = p.material_index == pid
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT'); PN = [o for o in bpy.context.selected_objects if o != ROOM][0]; PN.visible_shadow = False
cone = lathe(0, 48, 0, [(12, 0), (7, 5), (2, 10), (0, 11)], mat(0xd8cfc0), 30); 
def cam(loc, rot, lens, w, h, f): c = D.cameras.new('c'); c.lens = lens; o = D.objects.new('c', c); o.location = loc; o.rotation_euler = rot; bpy.context.collection.objects.link(o); S.camera = o; S.render.resolution_x = w; S.render.resolution_y = h; S.render.filepath = f; bpy.ops.render.render(write_still=True); return o
if PREV:
    cam((0, -6.5, 4.2), (1.4, 0, 0), 24, 700, 800, sys.argv[2]); cam((0, -9, 13), (1.12, 0, 0), 26, 700, 800, sys.argv[2].replace('.png', '2.png')); sys.exit()
# --- pişirme ---
def bake(o, size, name, margin=6, flat=False):
    S.cycles.samples = {'floor': 110, 'station': 150, 'room': 72}[name]
    me = o.data; uv = me.uv_layers.new(name='bk'); me.uv_layers.active = uv; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    if flat:
        for l in me.loops: c = me.vertices[l.vertex_index].co; uv.data[l.index].uv = ((c.x + HW + .1) / (2 * HW + .2), (c.y - Y0) / L)
    else:
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.0015 if size[0] > 2000 else .003, area_weight=.0, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    im = D.images.new(name, *size, float_buffer=True)
    for m in me.materials: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n
    bpy.ops.object.bake(type='COMBINED', pass_filter={'EMIT', 'DIRECT', 'INDIRECT', 'DIFFUSE'}, margin=margin); a = np.zeros(size[0] * size[1] * 4, 'f'); im.pixels.foreach_get(a); a = a.reshape(size[1], size[0], 4)[::-1, :, :3]
    from PIL import Image, ImageFilter; e = (np.clip(a / 3, 0, 1) ** (1 / 2.2) * 255 + .5).astype('u1'); Image.fromarray(e).filter(ImageFilter.MedianFilter(3)).save(os.path.join(OUT, name + '.jpg'), quality=88, subsampling=0); print(name, 'tamam', a.mean(), flush=True)
    return export(o, uv='bk')
k = Q ** .5; sz = lambda w, h: (int(w * k) // 4 * 4, int(h * k) // 4 * 4); what = os.environ.get('ONLY', 'floor,station,room,env').split(','); part = {}
if 'floor' in what: part['floor'] = bake(FL, sz(1024, 2560), 'floor', flat=True)
if 'station' in what: part['station'] = bake(ST, sz(1536, 1536), 'station')
if 'room' in what: part['room'] = bake(ROOM, sz(2560, 2560), 'room'); part['pane'] = export(PN)
for k_, v_ in part.items(): open(os.path.join(OUT, f'geo_{k_}.js'), 'w').write('// Blender ile üretildi: blender/hall.py\nexport default ' + json.dumps(v_, separators=(',', ':')) + ';\n')
if 'env' in what:
    c = D.cameras.new('c'); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; o = D.objects.new('c', c); o.location = (0, 6, 4.2); o.rotation_euler = (math.pi / 2, 0, 0); bpy.context.collection.objects.link(o); S.camera = o; S.render.resolution_x = 512; S.render.resolution_y = 256; S.cycles.samples = 256; S.render.image_settings.file_format = 'OPEN_EXR'; f = '/tmp/env.exr'; S.render.filepath = f; bpy.ops.render.render(write_still=True); im = D.images.load(f); a = np.zeros(512 * 256 * 4, 'f'); im.pixels.foreach_get(a); a = a.reshape(256, 512, 4)[::-1, :, :3]
    from PIL import Image; Image.fromarray((np.clip(a / 16, 0, 1) ** (1 / 3) * 255 + .5).astype('u1')).save(os.path.join(OUT, 'env.png')); print('env', a.max(), a.mean())
