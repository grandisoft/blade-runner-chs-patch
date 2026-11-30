两个包，按你要玩的内容选一个；两个都装也不冲突。

| | ① 经典修复版 | ② 增强版本体 |
| --- | --- | --- |
| 文件 | `BladeRunner-CHS-v1.3.7z` | `BladeRunner-EE-CHS-v1.3.7z` |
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

## 本次内容（v1.3）

- 逐句比对英文原句，重译 **391 条**与原文不符的台词，含 11 条重复字符乱码（「取取取取…」「叫叫叫叫…」这类）
- 人名与术语统一 **157 处**：泰瑞尔、萨迪克、艾森杜勒、厄利Q、豪伊·李、克丽丝托·斯蒂尔、双子座战役、银翼杀手
- 标点与空格按中文排版修正 **682 处**：半角转全角、去掉汉字之间的多余空格
- 动宾错位、张冠李戴的短句已全部纠正（例如 `Piercing?` 以前被译成「虎视眈眈的」）
- 增强版的界面 / KIA / 线索 / 场景名 / 对白选项 **844 条**，由机器翻译改为人工逐条重译
- 字幕字体为中式衬线明体「澹雅明体A」，横细竖粗，贴近当年原版宋体观感

字幕 ID 与时间轴逐条沿用英文原版，不改变任何显示时机；对白 5495 条、过场字幕 345 条全部中文化，其中 4850 条直接采用 1997 官方简体中文版措辞。

## 校验

```
BladeRunner-CHS-v1.3.7z     @SIZE_C@ 字节   sha256 @SHA_C@
BladeRunner-EE-CHS-v1.3.7z  @SIZE_E@ 字节   sha256 @SHA_E@
```

## 限制

- 片头 CG 的中文字幕会与画面里已烧死的英文字幕重叠，该段未做字幕。
- 对白字幕中约 10% 仍是「意思对但文风生硬」的机器翻译残留；界面与 KIA 词条已全部人工翻译。
- 只做了简体中文。

## 说明

不含游戏本体。字幕文本整理自 1997 年官方简体中文版，仅供个人学习交流，权利归原权利人所有。字体为 IPA Font License v1.0，可随包再分发，详见包内 `字体许可.txt`。
