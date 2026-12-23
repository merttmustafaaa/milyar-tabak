#!/bin/bash
# game/ klasörünü sürüm damgasıyla gh-pages dalına yollar. Damga sayesinde kimse eski ve yeni dosyaları karışık almaz.
set -e; cd "$(dirname "$0")"; test -z "$(git status --porcelain)" || { echo "önce commit"; exit 1; }
V=$(git rev-parse --short=8 HEAD); D=$(mktemp -d); git archive HEAD:game | tar x -C "$D"; echo $V > "$D/version.txt"
sed -i -E "s#(from |import\\()'\./([a-z_.-]+\.js)'#\\1'./\\2?v=$V'#g" "$D"/{main,scene,save,eco,sound}.js
sed -i -E "s#'(floor|station|room)\.jpg'#'\\1.jpg?v=$V'#g; s#'env\.png'#'env.png?v=$V'#" "$D/scene.js"
sed -i -E "s#<html lang=\"tr\"#<html lang=\"tr\" data-v=\"$V\"#; s#(src|href)=\"(main\.js|style\.css)\"#\\1=\"\\2?v=$V\"#" "$D/index.html"
if [ -n "$OUT" ]; then rm -rf "$OUT"; cp -r "$D" "$OUT"; echo "$V -> $OUT"; exit; fi
export GIT_INDEX_FILE=$(mktemp -u); git --work-tree="$D" add -A -f .; T=$(git write-tree); rm -f "$GIT_INDEX_FILE"; unset GIT_INDEX_FILE
git fetch -q origin gh-pages; C=$(git commit-tree $T -p FETCH_HEAD -m "Site: $V"); git push origin $C:refs/heads/gh-pages; echo "yayında: $V"
