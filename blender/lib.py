# Blender yardımcıları: parça kurma, malzeme, dışa aktarma
import bpy, bmesh, math, json, base64, struct, os
from mathutils import Vector, Matrix
import numpy as np
D = bpy.data
OUT = os.path.join(os.path.dirname(__file__), '..', 'game')

def reset(samples=64):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.max_bounces = 8
    s.world = D.worlds.new('w'); s.world.use_nodes = True; s.view_settings.view_transform = 'AgX'
    return s

def lin(h):
    c = [(h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c) + (1,)

MATS = {}
def mat(color, kind='p', rough=.5, emit=0):  # kind: p boya, m metal, g cam, e ışıklı
    key = (color, kind, rough, emit)
    if key in MATS: return MATS[key]
    m = D.materials.new(f'{kind}_{color:06x}'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(color); b.inputs['Roughness'].default_value = rough
    if kind == 'm': b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = min(rough, .3)
    if kind == 'g': b.inputs['Transmission Weight'].default_value = 1; b.inputs['Roughness'].default_value = .02
    if kind == 'e': b.inputs['Emission Color'].default_value = lin(color); b.inputs['Emission Strength'].default_value = emit or 3
    m['kind'] = kind; m['col'] = lin(color)[:3]; MATS[key] = m; return m

def _obj(me, m, name='o'):
    o = D.objects.new(name, me); bpy.context.collection.objects.link(o)
    if m: me.materials.append(m)
    return o
def finish(o, bevel=0, seg=2, smooth=True, sub=0):
    if smooth: o.data.shade_smooth()
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(35); b.harden_normals = True
    if sub: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
    return o
def box(x, y, z, sx, sy, sz, m, bevel=.03, rot=(0, 0, 0), seg=2):  # z: taban
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts); me = D.meshes.new('b'); bm.to_mesh(me); bm.free()
    o = _obj(me, m); o.location = (x, y, z + sz / 2); o.rotation_euler = rot; return finish(o, bevel, seg)
def cyl(x, y, z, r, h, m, bevel=.02, seg=24, axis='z', r2=None):  # z: taban (eksen z ise), yoksa merkez
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h); me = D.meshes.new('c'); bm.to_mesh(me); bm.free()
    o = _obj(me, m); o.location = (x, y, z + (h / 2 if axis == 'z' else 0)); o.rotation_euler = {'z': (0, 0, 0), 'x': (0, math.pi / 2, 0), 'y': (math.pi / 2, 0, 0)}[axis]; return finish(o, bevel, 2)
def ball(x, y, z, rx, ry, rz, m, seg=20, rings=12):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1); me = D.meshes.new('s'); bm.to_mesh(me); bm.free()
    o = _obj(me, m); o.location = (x, y, z); o.scale = (rx, ry, rz); return finish(o)
def lathe(x, y, z, prof, m, seg=32, axis='z'):
    bm = bmesh.new(); vs = []
    for i in range(seg):
        a = i / seg * 2 * math.pi; vs.append([bm.verts.new((r * math.cos(a), r * math.sin(a), h)) for r, h in prof])
    for i in range(seg):
        A, B = vs[i], vs[(i + 1) % seg]
        for k in range(len(prof) - 1):
            try: bm.faces.new((A[k], B[k], B[k + 1], A[k + 1]))
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = D.meshes.new('l'); bm.to_mesh(me); bm.free()
    o = _obj(me, m); o.location = (x, y, z); o.rotation_euler = {'z': (0, 0, 0), 'x': (0, math.pi / 2, 0), 'y': (math.pi / 2, 0, 0)}[axis]; me.shade_smooth()
    e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = math.radians(50); return o
def tube(pts, r, m, res=5, smooth=True):
    c = D.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res // 2; c.use_fill_caps = True
    if smooth: s = c.splines.new('NURBS'); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = 3; s.resolution_u = 6; [setattr(s.points[i], 'co', (*p, 1)) for i, p in enumerate(pts)]
    else: s = c.splines.new('POLY'); s.points.add(len(pts) - 1); [setattr(s.points[i], 'co', (*p, 1)) for i, p in enumerate(pts)]
    o = D.objects.new('t', c); bpy.context.collection.objects.link(o); c.materials.append(m); return o

def join(objs, name):  # değiştiricileri uygulayıp dünya uzayında tek ağ yapar
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); mats = []
    for o in objs:
        ev = o.evaluated_get(dg); me = D.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg); me.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0: me.flip_normals()
        idx = [mats.index(m) if m in mats else (mats.append(m), len(mats) - 1)[1] for m in me.materials]
        cn = np.zeros(len(me.loops) * 3, 'f'); me.corner_normals.foreach_get('vector', cn); a = me.attributes.new('cn', 'FLOAT_VECTOR', 'CORNER'); a.data.foreach_set('vector', cn)
        for p in me.polygons: p.material_index = idx[p.material_index] if idx else 0
        bm.from_mesh(me); D.meshes.remove(me)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); o = D.objects.new(name, me); bpy.context.collection.objects.link(o)
    for m in mats: me.materials.append(m)
    n = np.zeros(len(me.loops) * 3, 'f'); me.attributes['cn'].data.foreach_get('vector', n); me.shade_smooth(); me.normals_split_custom_set(n.reshape(-1, 3).tolist()); me.attributes.remove(me.attributes['cn'])
    for q in objs: D.objects.remove(q)
    return o

b64 = lambda a: base64.b64encode(a.tobytes()).decode()
def export(o, pivot=(0, 0, 0), ao=None, uv=None):
    """Malzeme türüne göre ayrılmış, tekilleştirilmiş üçgen verisi. Eksen: (x,y,z)->(x,z,-y)"""
    me = o.data; me.calc_loop_triangles(); T = len(me.loop_triangles); nl = len(me.loops)
    co = np.zeros(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) - np.array(pivot, 'f'); lv = np.zeros(nl, 'i'); me.loops.foreach_get('vertex_index', lv)
    nr = np.zeros(nl * 3, 'f'); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3); tl = np.zeros(T * 3, 'i'); me.loop_triangles.foreach_get('loops', tl); tm = np.zeros(T, 'i'); me.loop_triangles.foreach_get('material_index', tm)
    U = None
    if uv: U = np.zeros(nl * 2, 'f'); me.uv_layers[uv].data.foreach_get('uv', U); U = U.reshape(-1, 2)
    A = np.ones(nl, 'f') if ao is None else ao; out = {}
    kinds = {}
    for i, m in enumerate(me.materials): kinds.setdefault(m['kind'] if 'kind' in m else 'p', []).append(i)
    for k, ids in kinds.items():
        sel = np.isin(tm, ids); L = tl.reshape(-1, 3)[sel].reshape(-1)
        if not len(L): continue
        cm = np.array([list(m.get('col', (1, 1, 1))) for m in me.materials], 'f')[np.repeat(tm[sel], 3)]
        P = co[lv[L]][:, [0, 2, 1]] * [1, 1, -1]; N = nr[L][:, [0, 2, 1]] * [1, 1, -1]; a = A[L][:, None]; C = np.clip((cm * a) ** (1 / 2.2), 0, 1)
        cols = [np.round(P * 2000), np.round(N * 127), np.round(C * 255)] + ([np.round(U[L] * 65535)] if uv else []); key = np.concatenate(cols, 1).astype('i4'); q, inv = np.unique(key, axis=0, return_inverse=True)
        lo = P.min(0); hi = P.max(0); sc = np.maximum(hi - lo, 1e-5); pq = np.round((q[:, :3] / 2000 - lo) / sc * 65535).clip(0, 65535).astype('<u2')
        d = {'n': len(q), 'lo': lo.round(4).tolist(), 'sc': sc.round(5).tolist(), 'p': b64(pq), 'no': b64(q[:, 3:6].astype('i1')), 'c': b64(q[:, 6:9].astype('u1')), 'i': b64(inv.reshape(-1).astype('<u4' if len(q) > 65535 else '<u2')), 'w': len(q) > 65535}
        if uv: d['uv'] = b64(q[:, 9:11].astype('<u2'))
        out[k] = d
    return out
