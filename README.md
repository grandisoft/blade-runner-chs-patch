# 《银翼杀手》Enhanced Edition 简体中文补丁

给 **Blade Runner: Enhanced Edition** 加简体中文，两种模式各有一个包，互不影响：

| | ① 经典修复版 | ② 增强版本体 |
| --- | --- | --- |
| 对应模式 | 启动菜单「经典版（含修复内容）」 | 重制模式（默认那个） |
| 改什么 | `Classic\SUBTITLES.MIX` + `BRCN.TTF` | `BladeRunnerEngine.kpf` 内的 `loc_en.txt` + `fonts.kpf` |
| 装法 | 解压覆盖 | 双击 `install_ee.bat` |
| 汉化范围 | 对白 5495 条 + 过场 345 条 | 同左，**外加**界面 / KIA 线索 / 场景名 / 对白选项 844 条 |
| 包体积 | 11.5 MB | 1.6 MB |

- 游戏本体只提供英文/德文/法文/意文/西文/俄文，官方从未做过简体中文。
- 译文以 **1997 年官方简体中文版**为底本，按增强版的文本编号逐条对齐，用词尽量保持当年官方译法。
- 文本 ID 与时间轴完全沿用英文原版，不改变任何显示时机。

## 下载（解压即用）

到 [Releases](https://gitlab.com/wknet1988/blade-runner-chs-patch/-/releases) 下载，或直接点：

| 包 | 说明 |
| --- | --- |
| **[BladeRunner-CHS-v1.4.7z](https://gitlab.com/wknet1988/blade-runner-chs-patch/-/releases/v1.4/downloads/BladeRunner-CHS-v1.4.7z)** | 经典修复版，解压覆盖 `Classic\` |
| **[BladeRunner-EE-CHS-v1.4.7z](https://gitlab.com/wknet1988/blade-runner-chs-patch/-/releases/v1.4/downloads/BladeRunner-EE-CHS-v1.4.7z)** | 增强版本体，运行 `install_ee.bat` |

两个都装也没问题——一个改 `Classic\` 里的文件，一个改根目录的 `.kpf`，互不干扰。

## ① 经典修复版

拆包后把 `Classic` 文件夹整个拖到**游戏根目录**（即同时含有 `BladeRunnerRemastered.exe` 和 `Classic\` 的那一层），提示同名文件时选「替换 / 覆盖」，然后从 Steam / GOG 启动、选「经典版（含修复内容）」。

```
...\Blade Runner Enhanced Edition\Classic\SUBTITLES.MIX   ← 中文字幕包
...\Blade Runner Enhanced Edition\Classic\BRCN.TTF        ← 中文字体
```

解成 `Classic\Classic\...` 说明解多了一层，回到游戏根目录重新解压即可。

**GOG 单独售卖的原版（1997，没有 `Classic\` 文件夹）**：把这两个文件放到 `STARTUP.MIX` 同级目录，进游戏后在 KIA → Game Settings 里把字幕打开。

只玩经典版的话，`Classic` 文件夹以外的文件可以整个删掉，不影响运行：Steam 版约 12 GB → 1.8 GB（`bik\` 里 8 GB 的重制过场、根目录的 `HDFRAMES.DAT` / `COREANIM.DAT` 都用不上）。仓库里的 `tools/slim_classic.py` 就是干这个的：

```bash
python tools/slim_classic.py                   # 演练：只列清单和可释放空间，不动文件
python tools/slim_classic.py --apply           # 真删
python tools/slim_classic.py --apply --trash   # 移到 _EE_removed\ 而不是删除，可反悔
```

动手前会按 ScummVM 引擎源码 `checkFiles()` 的清单核对经典版必需的 17 个文件，缺一个就中止；`scummvm.exe` 正在运行时不动；只删白名单里的条目，`Saves\`、`.workbuddy\` 之类一概不碰。删完想恢复：Steam 库里对该游戏执行「验证文件完整性」即可重新下载。

## ② 增强版本体

1. 退出游戏，把包解压到任意位置（不要解到 Steam 下载缓存里）。
2. 双击 `install_ee.bat`。它会自动找到游戏目录、备份原文件，再把中文文本与字体写进两个 `.kpf` 容器。
3. 从 Steam / GOG 启动。**游戏语言保持 English**——中文占用的是英文这套文本槽位。

自动找不到游戏目录时手动指定：

```
install_ee.bat "D:\SteamLibrary\steamapps\common\Blade Runner Enhanced Edition"
```

安装器做的事：

| 步骤 | 内容 |
| --- | --- |
| 定位 | 参数 → 自身所在目录 → 上级目录 → 注册表 `SteamPath` → `libraryfolders.vdf` 里每个库 → C:–I: 常见路径 |
| 检查 | `BladeRunnerRemastered.exe` 在运行就中止，避免写到一半文件被占用 |
| 备份 | 原始 `BladeRunnerEngine.kpf`、`fonts.kpf` 复制到 `_ee_chs_backup\`（仅首次，约 100 MB） |
| 写入 | `loc_en.txt`（292 KB，STORE 存储，与原包一致）+ `fonts/NotoSans-Regular.ttf`、`NotoSans-Bold.ttf`、`Montserrat-Regular.ttf` 三份明体子集 |
| 校验 | 读回条目核对大小，失败就自动从备份还原 |
| 卸载 | `uninstall_ee.bat` 从 `_ee_chs_backup\` 还原 |

> Steam 的「验证文件完整性」或游戏本体更新会把两个 `.kpf` 换回原版，中文随之消失。重新运行一次 `install_ee.bat` 即可，不用重新下载补丁。

## 效果

经典修复版：

![经典版街景](docs/screenshot-street.png)

增强版本体（KIA 界面与对白）：

![增强版 KIA](docs/screenshot-ee-kia.png)

![增强版对白](docs/screenshot-ee-dialog.png)

字幕字体为「澹雅明体A」（I.Ming 一类的中式衬线体），横细竖粗，贴近 1997 原版中文版的宋体观感。不喜欢可以换：经典版替换 `Classic\BRCN.TTF`；增强版把 `payload\font.ttf` 换成任意 TTF 后重跑安装程序。

## 补丁包内容

**经典修复版**

| 文件 | 说明 |
| --- | --- |
| `SUBTITLES_CN.MIX` | 中文字幕数据包（1.5 MB），替换原版 `SUBTITLES.MIX` |
| `BRCN.TTF` | 中文字体，ScummVM 用它渲染 UTF-8 字幕 |
| `使用说明.txt` | 离线版安装步骤 |
| `字体许可.txt` | 字体版权声明 |

**增强版本体**

| 文件 | 说明 |
| --- | --- |
| `payload\loc_en.txt` | 中文文本（292 KB），写入 `BladeRunnerEngine.kpf` |
| `payload\font.ttf` | 明体子集（2.6 MB），写入 `fonts.kpf` 的三个字体条目 |
| `install_ee.bat` / `install_ee.ps1` | 安装 |
| `uninstall_ee.bat` / `uninstall_ee.ps1` | 卸载 / 还原 |
| `使用说明.txt` | 离线版安装步骤 |

## 更新日志

**v1.4**（2026-12-01）— 全量人工润色

- 把剩下的 **1275 条**机器翻译台词逐句按英文原文重写，不再有欧化句式与硬译（例：`Screwed the pooch, Slim.` → 「搞砸了，斯林。」；`It's the way of all flesh, baby.` → 「众生皆有一死，宝贝。」）
- 至此 **5495 条对白全部过人工**：1997 官方原文照录，其余逐句重译或润色
- 顺带修掉 1 条带乱码标点的句子（`甚至一个复制人。。....`）
- 增强版字体子集按新文本重建（2231 个用字，零缺字），`loc_en.txt` 292 KB
- 经典版与增强版同步更新，两个包都升到 v1.4

**v1.3**（2026-11-30）— 译文精修 + 增强版支持

- **新增增强版本体补丁**：界面 / KIA 线索 / 场景名 / 对白选项 844 条人工翻译，对白与过场字幕与经典版同源
- 逐句比对英文原句，重译 **391 条**与原文不符的台词（含 11 条重复字符乱码，如「取取取取…」「叫叫叫叫…」）
- 人名/术语统一 **157 处**：泰瑞尔、萨迪克、艾森杜勒、厄利Q、豪伊·李、克丽丝托·斯蒂尔、双子座战役、银翼杀手
- 标点与空格按中文排版修正 **682 处**（半角转全角、去掉汉字间多余空格）
- 动宾错位、张冠李戴的短句（如 `Piercing?` 曾译作「虎视眈眈的」）已全部纠正
- 字体子集补齐原版界面字体里的箭头与几何符号（`←` `→` `◀` `▶` 等在菜单里有用到）

**v1.2**（2026-11-30）— 字体换为「澹雅明体A」，去掉字幕包里内嵌的 9.7 MB 字体，包体 11.3 MB → 1.5 MB

**v1.1**（2026-11-29）— 首个可用版本

## 已知限制

- 片头 CG 的中文字幕会与画面里已烧死的英文字幕重叠，该段未做字幕。
- 少数街头黑话（`chinyen`、`skin-job`、`zipper-head`）按中文语感意译，未逐字对应；如需原汁原味的 1982 年式译法可自行改 `tools/polish_final.json`。
- 只做了简体中文。繁体需要另做一套字形与用词。
- 增强版补丁在游戏更新或 Steam 校验后失效，需要重跑安装程序。

## 技术实现

见 [docs/technical-notes.md](docs/technical-notes.md)：MIX/TRE 容器格式、字幕 ID 的语义、中英对齐算法、字体加载路径，以及 `.kpf` 的 ZIP 结构与改写方式。

源码在 `tools/`：

| 脚本 | 作用 |
| --- | --- |
| `build_mix.py` | MIX / TRE 读写核心库 |
| `translate_all.py` | 英文台词全量离线机翻（argostranslate） |
| `align_v2.py` | 机翻作桥 + 二元字组打分，产出中英锚点链 |
| `build_v2.py` | 最终构建：官方原文优先、ID 原样保留、译名统一 |
| `zh_polish.py` | 字幕后处理：逐句重译表 `subfix.json`、术语统一、中文标点排版 |
| `slim_classic.py` | 只保留经典修复版、删除增强版文件的瘦身脚本 |
| `ee_build.py` | 增强版：把字幕与界面词条写进 `loc_en.txt` |
| `ee_font.py` | 增强版：生成明体子集并替换 `fonts.kpf` 里的三份界面字体 |
| `polish_apply.py` | 把逐句精翻结果 `polish_final.json` 写回 `SUBTITLES_CN.MIX`（1275 条） |
| `ui_zh_manual.json` | 增强版界面 / KIA / 线索 / 对白选项 844 条人工精翻词条 |

复现整套流程需要 1997 年官方简体中文版（`95blade.dll` + `BLADE95M.TXT`）与增强版原版 `SUBTITLES.MIX`，两者都不随本仓库分发。

## 许可

- `tools/`、`ci/`、`patch/ee/` 下的脚本：MIT（见 [LICENSE](LICENSE)）。
- 字体「澹雅明体A」（I.Ming 衍生）：**IPA Font License v1.0**，允许再分发，详见 [patch/字体许可.txt](patch/字体许可.txt)。
- 字幕文本：来源于 1997 年官方简体中文版的游戏内文本，版权归原权利方所有；本补丁未包含任何游戏本体文件。

## 免责声明

本项目仅供个人学习、语言研究与老游戏汉化交流使用，**不提供游戏本体**，请购买正版。字幕文本的权利归 Blade Runner 各权利方（Alcon Entertainment / Nightdive Studios / Warner Bros. 等）所有，如有侵权请联系删除。
