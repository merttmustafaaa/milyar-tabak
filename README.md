# Bir Milyar Tabak

Tarayıcıda oynanan 3D bulaşık yıkama ve otomasyon oyunu. Tabağı ovala, para kazan, makine al, bir milyarlık tabak dağını bitir.

- `game/` oyunun kendisi (Three.js, sade ES modülleri, derleme yok). Herhangi bir statik sunucuyla açılır: `npx serve game`
- `blender/models.py` makine ve tabak modellerini, `blender/hall.py` depoyu ve pişmiş ışığı üretir (`pip install bpy pillow numpy`). Zemin yeniden pişerse ardından `blender/patch_floor.py` çalıştırılır.
- `sim.mjs` ekonomi denge testi, `shot.js` Playwright ekran testi.

Bütün model, doku ve sesler bu depodaki kodla üretilmiştir; ücretli hiçbir şey kullanılmaz.
