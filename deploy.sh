#!/bin/bash
# game/ klasörünü sürüm damgasıyla siteye (billionplates.github.io deposunun main dalı) yollar. Damga sayesinde kimse eski ve yeni dosyaları karışık almaz.
# OUT=klasör ./deploy.sh  yalnız yerelde kurar.   ESKI=1 ./deploy.sh  eski adrese (bu deponun gh-pages dalı) yönlendirme sayfasını koyar.
set -e; cd "$(dirname "$0")"; test -z "$(git status --porcelain)" || { echo "önce commit"; exit 1; }
V=$(git rev-parse --short=8 HEAD); D=$(mktemp -d); git archive HEAD:game | tar x -C "$D"; echo $V > "$D/version.txt"; git archive HEAD:tanitim | tar x -C "$D"
sed -i -E "s#(from |import\\()'\./([a-z_.-]+\.js)'#\\1'./\\2?v=$V'#g" "$D"/{main,scene,save,eco,sound,plates,news,cat.view,xmas}.js
# mekân dosyaları (v0..v3) sürümü data-v'den kendileri ekler
sed -i -E "s#<html lang=\"tr\"#<html lang=\"tr\" data-v=\"$V\"#; s#(src|href)=\"(main\.js|style\.css)\"#\\1=\"\\2?v=$V\"#" "$D/index.html"
R=https://github.com/billionplates/billionplates.github.io; B=main
if [ -n "$ESKI" ]; then E=$(mktemp -d); cp "$D"/{save.js,eco.js,lang.js,cloud-config.js,version.txt,icon-192.png,.nojekyll} "$E"; sed "s#'./save.js'#'./save.js?v=$V'#" eski/index.html > "$E/index.html"; D=$E; R=origin; B=gh-pages; fi
if [ -n "$OUT" ]; then rm -rf "$OUT"; cp -r "$D" "$OUT"; echo "$V -> $OUT"; exit; fi
export GIT_INDEX_FILE=$(mktemp -u); git --work-tree="$D" add -A -f .; T=$(git write-tree); rm -f "$GIT_INDEX_FILE"; unset GIT_INDEX_FILE
P=; if git ls-remote --exit-code -q $R refs/heads/$B > /dev/null; then git fetch -q $R $B; P="-p FETCH_HEAD"; fi
C=$(git commit-tree $T $P -m "Site: $V"); git push $R $C:refs/heads/$B; echo "yayında: $V ($R $B)"
