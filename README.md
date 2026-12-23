# Bir Milyar Tabak

**Oyna:** https://merttmustafaaa.github.io/milyar-tabak/

Tarayıcıda oynanan 3D bulaşık yıkama ve otomasyon oyunu. Tabağı ovala, para kazan, makine al, bir milyarlık tabak dağını bitir.

- `game/` oyunun kendisi (Three.js, sade ES modülleri, derleme yok). Herhangi bir statik sunucuyla açılır: `npx serve game`
- `blender/models.py` makine ve tabak modellerini, `blender/hall.py` depoyu ve pişmiş ışığı üretir (`pip install bpy pillow numpy`). Zemin yeniden pişerse ardından `blender/patch_floor.py` çalıştırılır.
- `sim.mjs` ekonomi denge testi, `shot.js` Playwright ekran testi.

## Yayın
Site `gh-pages` dalından yayınlanır; o dal `game/` klasörünün kopyasıdır:
`git push origin $(git subtree split --prefix game):gh-pages`

## Kayıt
- Oyun cihazda kendiliğinden kaydolur, menüdeki Kayıtlar ekranından kodla başka cihaza taşınır.
- Bulut kaydı için `game/cloud-config.js` içine Firebase web ayarı yazılır, `firestore.rules` konsola yapıştırılır, Authentication'da Google açılır ve oyunun adresi yetkili alan adlarına eklenir. Dosya `null` iken bulut kapalıdır.

Bütün model, doku ve sesler bu depodaki kodla üretilmiştir; ücretli hiçbir şey kullanılmaz.
