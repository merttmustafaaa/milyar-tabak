# Bir Milyar Tabak

**Oyna:** https://billionplates.github.io/

Tarayıcıda oynanan 3D bulaşık yıkama ve otomasyon oyunu. Tabağı ovala, para kazan, makine al, bir milyarlık tabak dağını bitir.

- `game/` oyunun kendisi (Three.js, sade ES modülleri, derleme yok). Herhangi bir statik sunucuyla açılır: `npx serve game`
- `blender/models.py` makine ve tabak modellerini, `blender/hall.py` depoyu ve pişmiş ışığı üretir (`pip install bpy pillow numpy`). Zemin yeniden pişerse ardından `blender/patch_floor.py` çalıştırılır.
- `sim.mjs` ekonomi denge testi, `shot.js` Playwright ekran testi.

## Dil ve yenilikler
- Metinler kodda `_('Türkçe', 'English')` diye yan yana durur, veri metinlerinin İngilizcesi `game/lang.js` içindedir. Yeni yazı eklerken ikisi de yazılır.
- Her güncellemede `game/news.js` başına yeni sürüm eklenir (oyuncu ilk girişte görür), `tanitim/README.md` listesi de güncellenir.

## Yayın
Commit sonrası `./deploy.sh`: `game/` klasörünü sürüm damgasıyla `billionplates/billionplates.github.io` deposuna yollar, `tanitim/` içindeki README ve kapağı da ekler. `ESKI=1 ./deploy.sh` eski adresteki yönlendirme sayfasını yeniler.

## Kayıt
- Oyun cihazda kendiliğinden kaydolur, menüdeki Kayıtlar ekranından kodla başka cihaza taşınır.
- Bulut kaydı için `game/cloud-config.js` içine Firebase web ayarı yazılır, `firestore.rules` konsola yapıştırılır, Authentication'da Google açılır ve oyunun adresi yetkili alan adlarına eklenir. Dosya `null` iken bulut kapalıdır.

Bütün model, doku ve sesler bu depodaki kodla üretilmiştir; ücretli hiçbir şey kullanılmaz.
