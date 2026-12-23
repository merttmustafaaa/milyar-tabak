# Salon ağında kullanılmayan normal ve renkleri atar, aynı köşeleri birleştirir: slim.py game/v1/geo_room.js ...
import sys, json, base64, numpy as np
for f in sys.argv[1:]:
    t = open(f).read(); i = t.index('export default ') + 15; d = json.loads(t[i:].rstrip().rstrip(';')); a = len(t)
    for k, g in d.items():
        if 'no' not in g: continue
        D = lambda s, y: np.frombuffer(base64.b64decode(s), y); q = np.concatenate([D(g['p'], '<u2').reshape(-1, 3), D(g['uv'], '<u2').reshape(-1, 2)], 1); ix = D(g['i'], '<u4' if g['w'] else '<u2'); u, inv = np.unique(q, axis=0, return_inverse=True); ix = inv.reshape(-1)[ix].reshape(-1, 3); ix = ix[(ix[:, 0] != ix[:, 1]) & (ix[:, 1] != ix[:, 2]) & (ix[:, 0] != ix[:, 2])].reshape(-1)
        e = lambda x: base64.b64encode(x.tobytes()).decode(); g.update(n=len(u), w=len(u) > 65535, p=e(u[:, :3].astype('<u2')), uv=e(u[:, 3:].astype('<u2')), i=e(ix.astype('<u4' if len(u) > 65535 else '<u2'))); del g['no'], g['c']
    t = t[:i] + json.dumps(d, separators=(',', ':')) + ';\n'; open(f, 'w').write(t); print(f, a // 1024, '->', len(t) // 1024, 'KB')
