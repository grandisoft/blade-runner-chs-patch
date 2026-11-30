# 《银翼杀手》增强版 — 经典修复版 简体中文补丁

给 **Blade Runner: Enhanced Edition** 的 *Classic with Restored Content*（经典修复版）模式加简体中文字幕。

- 原始游戏只提供英文/德文/法文/意文/西文/俄文字幕，官方从未做过简体中文的增强版字幕。
- 本补丁以 **1997 年官方简体中文版**为译文来源，逐条对齐到增强版的字幕槽位，因此用词尽量保持当年官方译法。
- 字幕条目的 **ID 与时间轴完全沿用英文原版**，不改变任何显示时机。

| 项目 | 数值 |
| --- | --- |
| 版本 | v1.2（2026-11-30） |
| 适用 | Classic with Restored Content（`bladerunner-rc`）；GOG 1997 原版 |
| 游戏内对白 | 5495 条 |
| 过场 / 视频字幕 | 345 条（26 个 TRE 资源） |
| 采用 1997 官方措辞 | 对白 4621 条 + 过场 229 条 |
| 其余 | 离线机器翻译，中文与对应英文台词一致 |

## 支持范围

| 平台 / 版本 | 支持 |
| --- | --- |
| Steam《增强版》→ 经典版（含修复内容） | ✅ |
| GOG《增强版》→ 经典版（含修复内容） | ✅ |
| GOG 单独售卖的原版（1997，ScummVM 封装） | ✅ 装法略有不同，见下 |

**增强版（重制）本身的内容不在支持范围内**——重制模式走的是另一套渲染与文本资源，本补丁只替换经典版的 `SUBTITLES.MIX`，对重制画面没有任何影响。

只玩经典版的话，`Classic` 文件夹以外的文件可以整个删掉，不影响运行：Steam 版从约 12 GB 降到 1.8 GB（`bik\` 里 8 GB 的重制过场、根目录的 `HDFRAMES.DAT` / `COREANIM.DAT` 都用不上）。仓库里的 `tools/slim_classic.py` 就是干这个的：

```bash
python tools/slim_classic.py                   # 演练：只列清单和可释放空间，不动文件
python tools/slim_classic.py --apply           # 真删
python tools/slim_classic.py --apply --trash   # 移到 _EE_removed\ 而不是删除，可反悔
```

动手前会按 ScummVM 引擎源码 `checkFiles()` 的清单核对经典版必需的 17 个文件，缺一个就中止；`scummvm.exe` 正在运行时不动；只删白名单里的条目，`Saves\`、`.workbuddy\` 之类一概不碰。删完想恢复：Steam 库里对该游戏执行「验证文件完整性」即可重新下载。

### 原版（GOG 1997）怎么装

原版没有 `Classic` 子文件夹，也没有重制内容。把包里的 `SUBTITLES.MIX`、`BRCN.TTF` 直接放到 `STARTUP.MIX` 所在的游戏根目录（通常是 `X:\GOG Games\Blade Runner\`），覆盖同名字幕包；然后进游戏，在 KIA → Game Settings，或 ScummVM 的音频设置里把字幕打开。

## 效果

![游戏内截图](docs/screenshot-street.png)

![字体对比](patch/字体对比_游戏内.png)

字幕字体为「澹雅明体A」（I.Ming 一类的中式衬线体），横细竖粗，贴近 1997 原版中文版的宋体观感。不喜欢可以在 `Classic\BRCN.TTF` 换成任意 TTF。

## 下载（解压即用）

到 [Releases](https://gitlab.com/wknet1988/blade-runner-chs-patch/-/releases) 下载最新包，或直接点：

**[BladeRunner-CHS-v1.2.7z](https://gitlab.com/wknet1988/blade-runner-chs-patch/-/releases/v1.2/downloads/BladeRunner-CHS-v1.2.7z)** —— 11.5 MB（内含 26 MB 数据，7z 极限压缩，LZMA2 + 固实块）

1. 用 7-Zip 打开压缩包，把里面的 `Classic` 文件夹整个拖到**游戏根目录**
   （即同时含有 `BladeRunnerRemastered.exe` 和 `Classic\` 的那一层），
   提示同名文件时选择「替换 / 覆盖」。
2. 从 Steam / GOG 启动游戏，选「经典版（含修复内容）」。

覆盖完成后：

```
...\Blade Runner Enhanced Edition\Classic\SUBTITLES.MIX   ← 中文字幕包
...\Blade Runner Enhanced Edition\Classic\BRCN.TTF        ← 中文字体
```

解成 `Classic\Classic\...` 说明解压到了上一层进去，重新解压到游戏根目录即可。

玩 GOG 单独售卖的原版（没有 `Classic\` 文件夹）时不要按上面拖整个文件夹，见上文「原版（GOG 1997）怎么装」。

## 安装（手动 / 脚本）

1. 关闭游戏。
2. 备份 `Classic\SUBTITLES.MIX` 为 `SUBTITLES.MIX.bak`（打补丁前的原始英文包）。
3. 把 `patch\SUBTITLES_CN.MIX` 复制为 `Classic\SUBTITLES.MIX`。
4. 把 `patch\BRCN.TTF` 复制到 `Classic\BRCN.TTF`（字体必须放在这里，缺字体中文不显示）。
5. 启动游戏：`Classic\ScummVM\scummvm.exe --config=scummvm-bladerunner.ini bladerunner-rc`，
   或在 ScummVM 里选 “Blade Runner with Restored Content”。

也可以直接双击 `patch\install.bat`（会自动备份并复制）。

卸载：恢复 `SUBTITLES.MIX.bak` 为 `SUBTITLES.MIX`，删除 `Classic\BRCN.TTF`；或运行 `patch\uninstall.bat`。

## 补丁包内容

| 文件 | 说明 |
| --- | --- |
| `SUBTITLES_CN.MIX` | 中文字幕数据包（1.5 MB），替换原版 `SUBTITLES.MIX` |
| `BRCN.TTF` | 中文字体，ScummVM 用它渲染 UTF-8 字幕 |
| `安装说明.txt` | 同样的安装步骤（离线版） |
| `install.bat` / `uninstall.bat` | 一键安装 / 卸载 |
| `字体对比_游戏内.png` | 明体与黑体的实际游戏内对比 |

## 已知限制

- 游戏菜单、KIA 界面、物品名仍是英文——这些文本不在 `SUBTITLES.MIX` 里，属于引擎/界面资源。
- 约 14% 的台词为离线机器翻译（官方版没有对应句子或对不齐），措辞可能不如官方自然；专有名词已按官方译名统一（麦考依、泰里尔、艾索……）。
- 只做了简体中文。繁体需要另做一套字形与用词。

## 技术实现

见 [docs/technical-notes.md](docs/technical-notes.md)：MIX/TRE 容器格式、字幕 ID 的语义、中英对齐算法、字体加载路径，以及踩过的坑。

源码在 `tools/`：

| 脚本 | 作用 |
| --- | --- |
| `build_mix.py` | MIX / TRE 读写核心库 |
| `translate_all.py` | 英文台词全量离线机翻（argostranslate） |
| `align_v2.py` | 机翻作桥 + 二元字组打分，产出中英锚点链 |
| `build_v2.py` | 最终构建：官方原文优先、ID 原样保留、译名统一 |
| `slim_classic.py` | 只保留经典修复版、删除增强版文件的瘦身脚本 |

复现整套流程需要 1997 年官方简体中文版（`95blade.dll` + `BLADE95M.TXT`）与增强版原版 `SUBTITLES.MIX`，两者都不随本仓库分发。

## 许可

- `tools/` 下的脚本：MIT（见 [LICENSE](LICENSE)）。
- `patch/BRCN.TTF`：澹雅明体A（I.Ming 衍生），**IPA Font License v1.0**，允许再分发，详见 [patch/字体许可.txt](patch/字体许可.txt)。
- 字幕文本：来源于 1997 年官方简体中文版的游戏内文本，版权归原权利方所有；本补丁未包含任何游戏本体文件。

## 免责声明

本项目仅供个人学习、语言研究与老游戏汉化交流使用，**不提供游戏本体**，请购买正版。字幕文本的权利归 Blade Runner 各权利方（Alcon Entertainment / Nightdive Studios / Warner Bros. 等）所有，如有侵权请联系删除。
