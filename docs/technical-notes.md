# Technical notes

记录这个补丁是怎么做出来的、中途踩了哪些坑，方便以后换语言或换游戏时复用。

## 1. 字幕数据在哪

增强版（Classic 模式）的所有字幕都在 `Classic\SUBTITLES.MIX` 这一个 MIX 归档里：

- 1 个游戏内对白资源 `INGQUO_E.TRE`（5495 条）
- 26 个过场/视频字幕资源 `WSTLGO_E.TRE`、`BRLOGO_E.TRE`、`INTRO_E.TRE`、`MW_*_E.TRE`、`END*_E.TRE`、`TB_FLY_E.TRE` ……（共 345 条）
- 1 个版本描述资源 `SBTLVERS.TRE`

引擎按文件名哈希在 MIX 里查表，文件名去掉扩展名后才参与哈希。

## 2. MIX 容器格式

```
uint16  count                     条目数
uint32  totalSize                 数据区总长度
count × { uint32 hash, uint32 offset, uint32 length }
                                  数据区起点 = 6 + 12 * count
```

`hash` 由 12 字节的文件名（大写、不足补 `\0`）算出：按 4 字节小端切块累加，每轮先把累加值循环左移 1 位。

## 3. TRE 文本资源格式

```
uint32 count
uint32 id[count]
uint32 offset[count + 1]          相对「串区起点」，串区起点 = 4 + 8*count + 4
char   strings[]                  UTF-8 + '\0'
```

`offset[i+1] - offset[i]` 是第 i 条的长度。

## 4. 字幕 ID 不是序号（最关键的坑）

第一版补丁就是这里翻车的：把 `0..N-1` 顺序写进了 `id[]`，结果字幕内容和出现时机全错。

- **游戏内对白**：`id` 就是语音 ID（0, 5, 10 …），引擎用台词触发顺序去查。
- **过场字幕**：`id` 的高 16 位是起始帧号、低 16 位是结束帧号，引擎按当前播放帧去查（`getOuttakeTextByFrame`）。

所以生成 TRE 时必须**原样复制英文原包的 id 数组**，只替换字符串。这样时间轴天然一致，不用再调任何时间参数。

## 5. 中英对不上怎么办

1997 中文版的台词池（`95blade.dll` 偏移 `0x2175A`–`0x44E03`，5910 条，GB18030、`\0` 分隔）与增强版的 5495 条：

- 条数不同（5910 vs 5495）
- 顺序不同（中间有增删）
- 混着 UI 字符串和过场字幕

所以**不能按下标对应**。做法：

1. **机翻当桥**：先用 argostranslate 把 5495 条英文全量译成中文。机翻是「从正确英文得到的错误中文」，和官方中文共享词汇。
2. **稀有字倒排索引**：对官方池建字 → 句索引，只取 df ≤ 600 的字作候选，每句最多 300 个候选，避免 5495×5910 全量比较。
3. **Dice 二元字组打分**：`2|A∩B| / (|A|+|B|)`，取唯一高分（≥0.42 且与次优差 ≥0.08）作为锚点。
4. **单调链**：锚点按 j 取最长单调递增子序列，剔除交叉匹配。实测对白 1099 个锚点、过场 45 个，抽样 25 个全对。
5. **锚点间局部对齐**：Needleman–Wunsch DP；短段（n == m ≤ 12）直接按位置配对，能救回机翻质量太差、相似度为 0 的短句。
6. **只接受密集一致的 1:1 块**，其余保留机翻。

最终：对白 4621 / 过场 229 采用官方原文，其余用机翻补。

## 6. 机翻的坑

- argostranslate 对极短句（"She." / "Him?"）会吐私用区字符或谚文，需要一张人工兜底表。
- 分句器会把短句切坏，patch `apply_packaged_translation` 塞一个 Dummy sentencizer 绕过分句。
- 人名译法与官方不一致，需词表统一：麦考伊→麦考依、提利尔→泰里尔、克洛维斯→克罗维斯、萨迪克→萨蒂克、伊佐→艾索……

## 7. 字体是怎么加载的

读 ScummVM 2.5.1 源码 `engines/bladerunner/subtitles.cpp`：

```cpp
fontType = versionTxtResource.getText(4);   // "ttf"
fontName = versionTxtResource.getText(5);   // "BRCN.TTF"
stream   = _vm->getResourceStream(fontName);
_font    = Graphics::loadTTFFont(*stream, 18);
```

`getResourceStream`（`bladerunner.cpp`）的实现是：**先查工作目录下的散文件，找不到才遍历 MIX 归档**。所以：

- 把任意 TTF 复制成 `Classic\BRCN.TTF` 就能换字体，不用动 MIX。
- `SBTLVERS.TRE` 里第 5 项写字体名，第 4 项写 `ttf` 才会走 TTF 路径。

绘制细节：逻辑宽度 610px 处换行（`kTextMaxWidth`），底部留 12px，至少预留 2 行、最多 3 行；TTF 模式用四方向 ±1px 黑色描边 + 白色正文，所以不需要字体自带描边。

## 8. 踩坑清单

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| 字幕内容与语音不符、过场字幕时机乱 | TRE 的 id 被写成连续序号 | 原样保留英文 id |
| 引擎读不出 TRE | `offset[]` 的基准算错（少算 4 字节） | 串区起点改为 `4 + 8*count + 4` |
| 字幕中文变方块/空白 | 字体缺失，或 `SBTLVERS.TRE` 里字体名不对 | 放 `Classic\BRCN.TTF`，字体名写对 |
| 机翻出现乱码 | 模型对短句异常输出 | 正则检测私用区/谚文/西里尔 + 人工表 |
| 截图全黑 | 独占全屏下抓不到 | 配置里临时 `fullscreen=false` |

## 9. 瘦身脚本

`slim_classic.py` 依据源码 `checkFiles()` 的必需文件清单（17 个 + `HDFRAMES.DAT`）判断经典模式依赖，保留 `Classic\`，删除增强版专属的 exe / KPF / Bink 影片 / 顶层重复 DAT。默认演练，`--apply` 才真删，`--trash` 改为移动到 `_EE_removed\`。

回滚：Steam 里对该游戏「验证文件完整性」即可重新下载。
