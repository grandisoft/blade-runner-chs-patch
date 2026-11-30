#!/bin/sh
# 打两个包并发布到当前 tag 的 Release：
#   1) 经典修复版  BladeRunner-CHS-vX.7z      解压覆盖 Classic\
#   2) 增强版本体  BladeRunner-EE-CHS-vX.7z   运行 install_ee.bat 改写 kpf
# 全程 CI_JOB_TOKEN，不需要个人访问令牌。
set -e

VER="${CI_COMMIT_TAG#v}"
# 包仓库版本号带流水线号，同一个 tag 重跑时文件名不会撞
PKG_VER="${VER}-${CI_PIPELINE_IID}"
API="$CI_API_V4_URL/projects/$CI_PROJECT_ID"
NAME_C="BladeRunner-CHS-v${VER}.7z"
NAME_E="BladeRunner-EE-CHS-v${VER}.7z"
PKG_C="blade-runner-chs"
PKG_E="blade-runner-chs-ee"
OUT="$CI_PROJECT_DIR/.out"
TMP="$(mktemp -d)"
mkdir -p "$OUT"

echo "== 打包 经典修复版 =="
mkdir -p "$TMP/classic/Classic"
cp patch/SUBTITLES_CN.MIX "$TMP/classic/Classic/SUBTITLES.MIX"
cp patch/BRCN.TTF "$TMP/classic/Classic/BRCN.TTF"
cp dist/extract-readme.txt "$TMP/classic/使用说明.txt"
cp "patch/字体许可.txt" "$TMP/classic/字体许可.txt"
( cd "$TMP/classic" && 7z a -t7z -mx=9 -ms=on -mtc=off -mta=off \
    "$OUT/$NAME_C" Classic "使用说明.txt" "字体许可.txt" > /dev/null )

echo "== 打包 增强版 =="
( cd patch/ee && 7z a -t7z -mx=9 -ms=on -mtc=off -mta=off "$OUT/$NAME_E" . > /dev/null )

ls -l "$OUT"/*.7z

URL_C="$API/packages/generic/$PKG_C/$PKG_VER/$NAME_C"
URL_E="$API/packages/generic/$PKG_E/$PKG_VER/$NAME_E"

echo "== 上传到包仓库 =="
curl --fail --silent --show-error -H "JOB-TOKEN: $CI_JOB_TOKEN" \
  --upload-file "$OUT/$NAME_C" "$URL_C"
curl --fail --silent --show-error -H "JOB-TOKEN: $CI_JOB_TOKEN" \
  --upload-file "$OUT/$NAME_E" "$URL_E"

SIZE_C=$(stat -c %s "$OUT/$NAME_C")
SHA_C=$(sha256sum "$OUT/$NAME_C" | awk '{print $1}')
SIZE_E=$(stat -c %s "$OUT/$NAME_E")
SHA_E=$(sha256sum "$OUT/$NAME_E" | awk '{print $1}')

sed -e "s/@SIZE_C@/$SIZE_C/g" -e "s/@SHA_C@/$SHA_C/g" \
    -e "s/@SIZE_E@/$SIZE_E/g" -e "s/@SHA_E@/$SHA_E/g" \
    dist/release-desc.md > "$TMP/desc.md"

TITLE="简体中文补丁 ${CI_COMMIT_TAG} — 经典修复版 + 增强版"

make_payload() {
  jq -n --rawfile desc "$TMP/desc.md" \
    --arg name "$TITLE" --arg tag "$CI_COMMIT_TAG" \
    --arg u1 "$URL_C" --arg n1 "$NAME_C" \
    --arg u2 "$URL_E" --arg n2 "$NAME_E" \
    '{name:$name, tag_name:$tag, description:$desc, assets:{links:[
        {name:($n1 + " — 经典修复版（解压即用）"), url:$u1, link_type:"package", filepath:("/" + $n1)},
        {name:($n2 + " — 增强版（运行 install_ee.bat）"), url:$u2, link_type:"package", filepath:("/" + $n2)}
      ]}}'
}

echo "== 发布 Release =="
make_payload > "$TMP/payload.json"
CODE=$(curl --silent --output "$TMP/post.out" --write-out '%{http_code}' \
  -X POST -H "JOB-TOKEN: $CI_JOB_TOKEN" -H "Content-Type: application/json" \
  --data @"$TMP/payload.json" "$API/releases")
echo "POST /releases -> $CODE"

if [ "$CODE" != "201" ]; then
  # 同 tag 重跑：先删掉旧 Release，再按当前包重建，避免残留指向旧文件的资产链接
  echo "已有同 tag 的 Release（$CODE），删除后重建"
  DEL=$(curl --silent --output /dev/null --write-out '%{http_code}' \
    -X DELETE -H "JOB-TOKEN: $CI_JOB_TOKEN" "$API/releases/$CI_COMMIT_TAG")
  echo "DELETE /releases/$CI_COMMIT_TAG -> $DEL"

  if [ "$DEL" = "204" ] || [ "$DEL" = "200" ]; then
    sleep 2
    CODE=$(curl --silent --output "$TMP/post.out" --write-out '%{http_code}' \
      -X POST -H "JOB-TOKEN: $CI_JOB_TOKEN" -H "Content-Type: application/json" \
      --data @"$TMP/payload.json" "$API/releases")
    echo "POST /releases (重建) -> $CODE"
  fi

  if [ "$CODE" != "201" ]; then
    echo "重建失败，退回「只更新描述」"
    jq -n --rawfile desc "$TMP/desc.md" --arg name "$TITLE" \
      '{name:$name, description:$desc}' > "$TMP/update.json"
    curl --silent --output /dev/null --write-out "PUT /releases -> %{http_code}\n" \
      -X PUT -H "JOB-TOKEN: $CI_JOB_TOKEN" -H "Content-Type: application/json" \
      --data @"$TMP/update.json" "$API/releases/$CI_COMMIT_TAG"
  fi
fi

echo "== 完成 =="
echo "$NAME_C  $SIZE_C bytes  sha256 $SHA_C"
echo "$NAME_E  $SIZE_E bytes  sha256 $SHA_E"
