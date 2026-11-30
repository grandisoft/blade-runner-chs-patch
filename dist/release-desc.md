两个包，按你要玩的内容选一个；两个都装也不冲突。

| | ① 经典修复版 | ② 增强版本体 |
| --- | --- | --- |
| 文件 | `BladeRunner-CHS-v1.4.7z` | `BladeRunner-EE-CHS-v1.4.7z` |
| 对应模式 | 启动菜单里的「经典版（含修复内容）」 | 增强版的重制模式（默认那个） |
| 改什么 | `Classic\SUBTITLES.MIX` + `BRCN.TTF` | `BladeRunnerEngine.kpf` 内的 `loc_en.txt` + `fonts.kpf` |
| 装法 | 解压覆盖 | 双击 `install_ee.bat` |
| 汉化范围 | 对白 5495 条 + 过场 345 条 | 同左，**外加**界面 / KIA 线索 / 场景名 / 对白选项 844 条 |
| 体积 | @SIZE_C@ 字节 | @SIZE_E@ 字节 |

## ① 经典修复版（解压即用）

把包里的 `Classic` 文件夹整个拖到**游戏根目录**（同时含有 `BladeRunnerRemastered.exe` 与 `Classic\` 的那一层），提示同名文件时选择「替换 / 覆盖」，然后从 Steam 启动、选「经典版（含修复内容）」。

```
...\Blade Runner Enhanced Edition\Classic\SUBTITLES.MIX   中文字幕包
...\Blade Runner Enhanced Edition\Classic\BRCN.TTF        字幕字体
```

GOG 单独售卖的原版（1997，没有 `Classic\` 文件夹）：把这两个文件放到 `STARTUP.MIX` 同级目录。

## ② 增强版本体（运行安装程序）

1. 退出游戏，把包解压到任意位置。
2. 双击 `install_ee.bat`。它会自动找到游戏目录、备份原文件，再把中文文本与字体写进两个 `.kpf` 容器。
3. 从 Steam / GOG 启动。**语言保持 English**——中文占用的是英文这套文本槽位。

找不到游戏目录时手动指定：

```
install_ee.bat "D:\SteamLibrary\steamapps\common\Blade Runner Enhanced Edition"
```

> Steam 的「验证文件完整性」或游戏更新会把 `BladeRunnerEngine.kpf`、`fonts.kpf` 换回原版，中文随之消失。重新运行一次 `install_ee.bat` 即可，不用重新下载补丁。
> 卸载：`uninstall_ee.bat`（从 `_ee_chs_backup\` 还原）。

## 本次内容（v1.4）

- 最后 **1275 条**机器翻译台词逐句按英文原文重写，全片不再有硬译与欧化句式
  - `Screwed the pooch, Slim.` → 「搞砸了，斯林。」
  - `It's the way of all flesh, baby.` → 「众生皆有一死，宝贝。」
  - `Adversity builds character.` → 「逆境造就品格。」
  - `Mucho obligado, señor.` → 「多谢，先生。」
- 至此 **5495 条对白全部经过人工**：1997 官方原文照录，其余逐句重译或润色
- 术语、人名、警用无线电代码（10-4 / 10-97 / 2-11）统一
- 增强版字体子集按新文本重建，2231 个用字零缺字

v1.3 的成果一并保留：界面 / KIA / 线索 / 场景名 / 对白选项 844 条人工翻译、391 条错译与 11 条乱码修正、157 处术语统一、682 处中文标点排版。

字幕 ID 与时间轴逐条沿用英文原版，不改变任何显示时机；对白 5495 条、过场字幕 345 条全部中文化，其中 4850 条直接采用 1997 官方简体中文版措辞。

## 校验

```
BladeRunner-CHS-v1.4.7z     @SIZE_C@ 字节   sha256 @SHA_C@
BladeRunner-EE-CHS-v1.4.7z  @SIZE_E@ 字节   sha256 @SHA_E@
```

## 限制

- 片头 CG 的中文字幕会与画面里已烧死的英文字幕重叠，该段未做字幕。
- 街头黑话（`chinyen`、`skin-job`、`zipper-head`）按中文语感意译，未逐字对应。
- 只做了简体中文。

## 说明

不含游戏本体。字幕文本整理自 1997 年官方简体中文版，仅供个人学习交流，权利归原权利人所有。字体为 IPA Font License v1.0，可随包再分发，详见包内 `字体许可.txt`。
