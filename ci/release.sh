#!/bin/sh
# 打两个包并发布到当前 tag 的 Release：
#   1) 经典修复版  BladeRunner-CHS-vX.7z      解压覆盖 Classic\
#   2) 增强版本体  BladeRunner-EE-CHS-vX.7z   运行 install_ee.bat 改写 kpf
# 全程 CI_JOB_TOKEN，不需要个人访问令牌。
set -e

VER="${CI_COMMIT_TAG#v}"
# 包仓库版本号带上流水线号，避免同一个 tag 重跑时文件名冲突
PKG_VER="${VER}-${CI_PIPELINE_IID}"
API="$CI_API_V4_URL/projects/$CI_PROJECT_ID"
NAME_C="BladeRunner-CHS-v${VER}.7z"
NAME_E="BladeRunner-EE-CHS-v${VER}.7z"
PKG_C="blade-runner-chs"
PKG_E="blade-runner-chs-ee"
TMP="$(mktemp -d)"

echo "== 打包 经典修复版 =="
mkdir -p "$TMP/classic/Classic"
cp patch/SUBTITLES_CN.MIX "$TMP/classic/Classic/SUBTITLES.MIX"
cp patch/BRCN.TTF "$TMP/classic/Classic/BRCN.TTF"
cp dist/extract-readme.txt "$TMP/classic/使用说明.txt"
cp "patch/字体许可.txt" "$TMP/classic/字体许可.txt"
( cd "$TMP/classic" && 7z a -t7z -mx=9 -ms=on -mtc=off -mta=off \
    "$TMP/$NAME_C" Classic "使用说明.txt" "字体许可.txt" > /dev/null )

echo "== 打包 增强版 =="
( cd patch/ee && 7z a -t7z -mx=9 -ms=on -mtc=off -mta=off "$TMP/$NAME_E" . > /dev/null )

ls -l "$TMP"/*.7z

URL_C="$API/packages/generic/$PKG_C/$PKG_VER/$NAME_C"
URL_E="$API/packages/generic/$PKG_E/$PKG_VER/$NAME_E"

echo "== 上传到包仓库 =="
curl --fail --silent --show-error -H "JOB-TOKEN: $CI_JOB_TOKEN" \
  --upload-file "$TMP/$NAME_C" "$URL_C"
curl --fail --silent --show-error -H "JOB-TOKEN: $CI_JOB_TOKEN" \
  --upload-file "$TMP/$NAME_E" "$URL_E"

SIZE_C=$(stat -c %s "$TMP/$NAME_C")
SHA_C=$(sha256sum "$TMP/$NAME_C" | awk '{print $1}')
SIZE_E=$(stat -c %s "$TMP/$NAME_E")
SHA_E=$(sha256sum "$TMP/$NAME_E" | awk '{print $1}')

sed -e "s/@SIZE_C@/$SIZE_C/g" -e "s/@SHA_C@/$SHA_C/g" \
    -e "s/@SIZE_E@/$SIZE_E/g" -e "s/@SHA_E@/$SHA_E/g" \
    dist/release-desc.md > "$TMP/desc.md"

TITLE="简体中文补丁 ${CI_COMMIT_TAG} — 经典修复版 + 增强版"

echo "== 发布 Release =="
jq -n --rawfile desc "$TMP/desc.md" \
  --arg name "$TITLE" --arg tag "$CI_COMMIT_TAG" \
  --arg u1 "$URL_C" --arg n1 "$NAME_C" \
  --arg u2 "$URL_E" --arg n2 "$NAME_E" \
  '{name:$name, tag_name:$tag, description:$desc, assets:{links:[
      {name:($n1 + " — 经典修复版（解压即用）"), url:$u1, link_type:"package", filepath:("/" + $n1)},
      {name:($n2 + " — 增强版（运行 install_ee.bat）"), url:$u2, link_type:"package", filepath:("/" + $n2)}
    ]}}' > "$TMP/payload.json"

CODE=$(curl --silent --output "$TMP/post.out" --write-out '%{http_code}' \
  -X POST -H "JOB-TOKEN: $CI_JOB_TOKEN" -H "Content-Type: application/json" \
  --data @"$TMP/payload.json" "$API/releases")
echo "POST /releases -> $CODE"

if [ "$CODE" != "201" ]; then
  echo "已有同 tag 的 Release，更新描述并重建资产链接"
  jq -n --rawfile desc "$TMP/desc.md" --arg name "$TITLE" \
    '{name:$name, description:$desc}' > "$TMP/update.json"
  curl --silent --output /dev/null --write-out "PUT /releases -> %{http_code}\n" \
    -X PUT -H "JOB-TOKEN: $CI_JOB_TOKEN" -H "Content-Type: application/json" \
    --data @"$TMP/update.json" "$API/releases/$CI_COMMIT_TAG"

  # 清掉旧链接，避免同一 tag 重跑时出现重名条目
  curl --silent -H "JOB-TOKEN: $CI_JOB_TOKEN" "$API/releases/$CI_COMMIT_TAG" \
    | jq -r '.assets.links[]?.id' > "$TMP/links.txt" || true
  while read -r LID; do
    [ -z "$LID" ] && continue
    curl --silent --output /dev/null \
      --write-out "del link $LID -> %{http_code}\n" \
      -X DELETE -H "JOB-TOKEN: $CI_JOB_TOKEN" \
      "$API/releases/$CI_COMMIT_TAG/assets/links/$LID" || true
  done < "$TMP/links.txt"

  for spec in "$NAME_C|$URL_C|经典修复版（解压即用）" "$NAME_E|$URL_E|增强版（运行 install_ee.bat）"; do
    N=$(echo "$spec" | cut -d'|' -f1)
    U=$(echo "$spec" | cut -d'|' -f2)
    D=$(echo "$spec" | cut -d'|' -f3)
    jq -n --arg n "$N — $D" --arg u "$U" --arg f "/$N" \
      '{name:$n, url:$u, link_type:"package", filepath:$f}' > "$TMP/link.json"
    curl --silent --output /dev/null --write-out "link $N -> %{http_code}\n" \
      -X POST -H "JOB-TOKEN: $CI_JOB_TOKEN" -H "Content-Type: application/json" \
      --data @"$TMP/link.json" "$API/releases/$CI_COMMIT_TAG/assets/links" || true
  done
fi

echo "== 完成 =="
echo "$NAME_C  $SIZE_C bytes  sha256 $SHA_C"
echo "$NAME_E  $SIZE_E bytes  sha256 $SHA_E"
