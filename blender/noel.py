# Yılbaşı ağacı ve hediyeler -> game/noel.js.  Önizleme: noel.py dosya.png
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from lib import *
import random; random.seed(4); S = reset(48); bg = S.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (1, 1, 1, 1)
G1, G2, SN, WD, RED, GOLD, BLU, WH, STAR = mat(0x1f6b45, 'p', .7), mat(0x2b8556, 'p', .7), mat(0xf4f9ff, 'p', .6), mat(0x7a4a2a, 'p', .7), mat(0xd2202c, 'p', .2), mat(0xf2b430, 'm', .22), mat(0x1f56c4, 'p', .2), mat(0xf6f3ec, 'p', .3), mat(0xffd24a, 'e', 1, 4)
objs, lights = [], []
def tier(z, R, h, n, off, m):  # sarkık uçlu dal katı; uçlarda kar
    seg = n * 6; prof = [(.12, h), (.38, h * .56), (.7, h * .2), (.9, .03), (1, -.07), (.93, -.13), (.5, -.02), (.1, .06)]; vs, fs, mi = [], [], []
    for k in range(seg):
        a = (k / seg + off) * 2 * math.pi; t = abs(((k / 6) % 1) - .5) * 2; tip = 1 - .3 * (1 - t) ** 1.0
        for r, y in prof: q = r * (1 - (1 - tip) * r ** 1.5); vs.append((math.cos(a) * q * R, math.sin(a) * q * R, z + y - (.09 * R * t if r > .6 else 0)))
    P = len(prof)
    for k in range(seg):
        for j in range(P): fs.append((k * P + j, ((k + 1) % seg) * P + j, ((k + 1) % seg) * P + (j + 1) % P, k * P + (j + 1) % P)); t = min(k % 6, 5 - k % 6); mi.append(1 if j in (2, 3) and (t == 0 or j == 3) else 0)
    me = D.meshes.new('t'); me.from_pydata(vs, [], fs); me.materials.append(m); me.materials.append(SN); me.polygons.foreach_set('material_index', mi); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = D.objects.new('t', me); bpy.context.collection.objects.link(o); objs.append(finish(o)); return [(math.cos((k + .0) / n * 2 * math.pi + off * 2 * math.pi), math.sin((k + .0) / n * 2 * math.pi + off * 2 * math.pi)) for k in range(n)]
objs += [cyl(0, 0, .28, .15, .8, WD, .01, 14), lathe(0, 0, 0, [(0, 0), (.36, 0), (.44, .42), (.47, .42), (.47, .5), (.38, .5), (.36, .44), (0, .44)], RED, 28), cyl(0, 0, .2, .425, .07, GOLD, .01, 28)]
T = 8; H = 5.0
for i in range(T):
    u = i / (T - 1); R = 1.5 * (1 - u) ** .92 + .24; z = .95 + u * 3.35; n = max(6, round(12 - 6 * u)); off = i * .37
    tips = tier(z, R, .95 - .2 * u, n, off, G1 if i % 2 else G2)
    for k, (c, s) in enumerate(tips):
        if (k + i) % 2 == 0: r = .062 + .03 * (1 - u); objs.append(ball(c * R * .93, s * R * .93, z - .13 - .1 * R - r * .5, r, r, r, [RED, GOLD, BLU, WH][(k // 2 + i) % 4], 14, 9))
        else: lights.append((c * R * .97, s * R * .97, z - .06 - .09 * R))
    for k in range(n): a = (k + .5) / n * 2 * math.pi + off * 2 * math.pi; q = R * .52; lights.append((math.cos(a) * q, math.sin(a) * q, z + .33))
# tepedeki yıldız
vs = []; sz = 4.98
for y in (-.0, ): pass
pts = [(math.sin(i * math.pi / 5) * (.3 if i % 2 == 0 else .13), math.cos(i * math.pi / 5) * (.3 if i % 2 == 0 else .13)) for i in range(10)]
me = D.meshes.new('s'); me.from_pydata([(x, 0, sz + .22 + y) for x, y in pts] + [(0, -.09, sz + .22), (0, .09, sz + .22)], [], [f for i in range(10) for f in ((i, (i + 1) % 10, 10), ((i + 1) % 10, i, 11))]); me.materials.append(STAR); o = D.objects.new('s', me); bpy.context.collection.objects.link(o); objs.append(o)
def gift(x, y, s, h, m, r, rot):
    out = [box(0, 0, 0, s, s, h, m, .015), box(0, 0, h, s * 1.08, s * 1.08, h * .16, m, .015), box(0, 0, -.002, s * .16, s * 1.1, h * 1.18, r, .006), box(0, 0, -.002, s * 1.1, s * .16, h * 1.18, r, .006)] + [ball(e * s * .17, 0, h * 1.18 + s * .1, s * .17, s * .07, s * .11, r, 14, 8) for e in (-1, 1)]
    for o in out: o.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rot, 4, 'Z') @ o.matrix_basis
    for o in out: o.matrix_basis = o.matrix_world
    return out
objs += gift(-.62, -.72, .5, .36, BLU, GOLD, .3) + gift(.58, -.8, .42, .5, WH, RED, -.35) + gift(.02, -1.05, .34, .24, RED, GOLD, .1) + gift(.95, -.25, .36, .3, GOLD, RED, .8) + gift(-1.02, -.1, .34, .42, RED, WH, -.5)
bpy.context.view_layer.update(); tree = join(objs, 'tree')
if len(sys.argv) > 1:
    gnd = cyl(0, 0, -.01, 9, .01, mat(0x9a7a5a), 0, 40); c = D.cameras.new('c'); co = D.objects.new('c', c); bpy.context.collection.objects.link(co); co.location = (1.6, -11, 4.6); co.rotation_euler = (Vector((0, 0, 2.5)) - co.location).to_track_quat('-Z', 'Y').to_euler(); c.lens = 58; S.camera = co
    l = D.lights.new('l', 'SUN'); l.energy = 2.5; lo = D.objects.new('l', l); lo.rotation_euler = (.7, .4, 0); bpy.context.collection.objects.link(lo); bg.inputs[1].default_value = .45; S.render.resolution_x, S.render.resolution_y, S.cycles.samples = 420, 640, 24; S.render.filepath = os.path.abspath(sys.argv[1]); bpy.ops.render.render(write_still=True); sys.exit()
ca = tree.data.color_attributes.new('ao', 'FLOAT_COLOR', 'CORNER'); tree.data.color_attributes.active_color = ca; bpy.ops.object.select_all(action='DESELECT'); tree.select_set(True); bpy.context.view_layer.objects.active = tree
bpy.ops.object.bake(type='AO', target='VERTEX_COLORS'); v = np.zeros(len(tree.data.loops) * 4, 'f'); ca.data.foreach_get('color', v); ao = .3 + .7 * v.reshape(-1, 4)[:, 0]
r = {'tree': export(tree, ao=ao), 'lights': [[round(x, 3), round(z, 3), round(-y, 3)] for x, y, z in lights], 'star': [0, sz + .22, 0]}
open(os.path.join(OUT, 'noel.js'), 'w').write('// Blender ile üretildi: blender/noel.py\nexport default ' + json.dumps(r, separators=(',', ':')) + ';\n'); print(sum(q['n'] for q in r['tree'].values()), len(lights))
