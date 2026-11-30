#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
slim_classic.py — 把《银翼杀手 增强版》瘦身成"只保留经典修复版"

保留：Classic\\ 整个目录（1997 原版数据 + ScummVM 引擎 + 存档 + 中文字幕补丁）
      .workbuddy\\（本项目的记录目录）
删除：增强版（Remastered）专用的 exe / KPF 资源 / Bink 影片 / 顶层重复的 DAT 等

默认只做演练（dry-run），不删任何东西；加 --apply 才真正执行。

用法：
  python slim_classic.py                 # 演练：只列出将删除的内容和可释放空间
  python slim_classic.py --apply         # 真正删除
  python slim_classic.py --apply --trash # 不删除，移动到 _EE_removed\\ 里（可反悔）
  python slim_classic.py --apply --make-launcher   # 顺便生成"启动经典版.bat"

回滚：Steam 库中对该游戏"验证文件完整性"即可重新下载全部增强版文件。
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time

DEFAULT_GAME = r"G:\SteamLibrary\steamapps\common\Blade Runner Enhanced Edition"

# 增强版（Remastered）专属的顶层条目 —— 只有这些会被删
EE_TARGETS = [
    # NightDive/Kex 重制版主程序
    "BladeRunnerRemastered.exe",
    # 重制版的资源包（Unity/自研 KPF）
    "BladeRunner.kpf",
    "BladeRunnerEngine.kpf",
    "BladeRunnerLoc.kpf",
    "fonts.kpf",
    "gfx.kpf",
    # 重制版重制的过场动画与片头
    "bik",
    "movies",
    # 重制版运行时依赖
    "SDL2.dll",
    "bink2w64.dll",
    "fmod.dll",
    "xaudio2_9redist.dll",
    "steam_api64.dll",
    "steam_appid.txt",
    # 顶层与 Classic\\ 重复的经典数据（Classic\\ 里各有一份，删顶层不影响经典模式）
    "COREANIM.DAT",
    "HDFRAMES.DAT",
]

# 永久保留，绝不参与删除
PROTECTED = ["Classic", ".workbuddy"]

# 经典修复版（bladerunner-final）运行时必需的文件，全在 Classic\\ 下
# 清单来自 ScummVM 2.5.1 源码 engines/bladerunner/bladerunner.cpp: checkFiles()
REQUIRED_IN_CLASSIC = [
    "1.TLK", "2.TLK", "3.TLK", "A.TLK",
    "COREANIM.DAT", "HDFRAMES.DAT",
    "MODE.MIX", "MUSIC.MIX", "SFX.MIX", "STARTUP.MIX",
    "OUTTAKE1.MIX", "OUTTAKE2.MIX", "OUTTAKE3.MIX", "OUTTAKE4.MIX",
    "VQA1.MIX", "VQA2.MIX", "VQA3.MIX",
    "SPCHSFX.TLK",
    "SUBTITLES.MIX",              # 中文补丁装在这里
    os.path.join("ScummVM", "scummvm.exe"),
    os.path.join("ScummVM", "scummvm-bladerunner.ini"),
]

PROCS = ["BladeRunnerRemastered.exe", "scummvm.exe"]


def human(n):
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return "%.1f %s" % (n, unit) if unit != "B" else "%d B" % n
        n /= 1024.0


def path_size(p):
    if os.path.isfile(p):
        return os.path.getsize(p)
    total = 0
    for root, _dirs, files in os.walk(p):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return total


def process_running(name):
    try:
        out = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq %s" % name, "/NH"],
            capture_output=True, encoding="gbk", errors="ignore", timeout=20,
        ).stdout or ""
    except Exception:
        return False
    return name.lower() in out.lower()


def check_layout(game):
    """确认目录确实是一个完整的、经典版可用的安装，避免误删。"""
    problems = []
    if not os.path.isdir(game):
        return ["目录不存在：" + game]
    classic = os.path.join(game, "Classic")
    if not os.path.isdir(classic):
        problems.append("找不到 Classic\\ 目录")
    else:
        for rel in REQUIRED_IN_CLASSIC:
            if not os.path.exists(os.path.join(classic, rel)):
                problems.append("Classic\\ 缺少 " + rel)
    return problems


def make_launcher(game):
    classic = os.path.join(game, "Classic")
    bat = os.path.join(classic, "启动经典版.bat")
    content = (
        "@echo off\r\n"
        "cd /d \"%~dp0ScummVM\"\r\n"
        "start \"\" scummvm.exe --config=scummvm-bladerunner.ini bladerunner-rc\r\n"
    )
    with open(bat, "w", encoding="gbk", newline="") as f:
        f.write(content)
    return bat


def main():
    ap = argparse.ArgumentParser(description="只保留经典修复版，删除增强版文件")
    ap.add_argument("--game", default=DEFAULT_GAME, help="游戏根目录")
    ap.add_argument("--apply", action="store_true", help="真正执行删除（默认只演练）")
    ap.add_argument("--trash", action="store_true", help="改为移动到 _EE_removed\\ 而不是删除")
    ap.add_argument("--make-launcher", action="store_true", help="在 Classic\\ 生成启动脚本")
    args = ap.parse_args()

    game = os.path.abspath(args.game)
    print("游戏目录：" + game)
    print("-" * 68)

    problems = check_layout(game)
    if problems:
        print("!! 检查未通过，已中止（不会删除任何文件）：")
        for p in problems:
            print("   - " + p)
        return 2

    running = [n for n in PROCS if process_running(n)]
    if running and args.apply:
        print("!! 以下进程正在运行，请先关闭游戏再执行：%s" % ", ".join(running))
        return 3

    # 收集待删除项
    targets, missing = [], []
    for rel in EE_TARGETS:
        p = os.path.join(game, rel)
        if os.path.exists(p):
            kind = "目录" if os.path.isdir(p) else "文件"
            targets.append((rel, p, kind, path_size(p)))
        else:
            missing.append(rel)

    total = sum(t[3] for t in targets)

    print("将删除以下增强版内容：")
    for rel, _p, kind, size in targets:
        print("   %-28s %-4s %10s" % (rel, kind, human(size)))
    if missing:
        print("（已不存在，跳过：%s）" % ", ".join(missing))
    print("-" * 68)
    print("可释放空间：%s" % human(total))

    keep = [
        ("Classic\\", path_size(os.path.join(game, "Classic"))),
        (".workbuddy\\", path_size(os.path.join(game, ".workbuddy"))),
    ]
    print("保留：")
    for name, size in keep:
        print("   %-28s %10s" % (name, human(size)))

    if not args.apply:
        print("-" * 68)
        print("当前是演练模式，未改动任何文件。确认无误后加 --apply 执行：")
        print("   python slim_classic.py --apply")
        return 0

    if running:
        print("提示：检测到 %s 正在运行（未删除，仅提示）。" % ", ".join(running))

    stamp = time.strftime("%Y%m%d-%H%M%S")
    logdir = os.path.dirname(os.path.abspath(__file__))
    manifest_path = os.path.join(logdir, "slim_manifest_%s.json" % stamp)
    trashdir = os.path.join(game, "_EE_removed")
    manifest = {"time": stamp, "game": game, "mode": "trash" if args.trash else "delete",
                "removed": [], "failed": []}

    print("-" * 68)
    freed = 0
    for rel, p, kind, size in targets:
        try:
            if args.trash:
                os.makedirs(trashdir, exist_ok=True)
                dest = os.path.join(trashdir, rel)
                if os.path.exists(dest):
                    dest += "_dup"
                shutil.move(p, dest)
            elif os.path.isdir(p):
                shutil.rmtree(p)
            else:
                os.remove(p)
            freed += size
            manifest["removed"].append({"name": rel, "bytes": size, "kind": kind})
            print("   ✔ %-28s %10s" % (rel, human(size)))
        except Exception as e:
            manifest["failed"].append({"name": rel, "error": str(e)})
            print("   ✘ %-28s 失败：%s" % (rel, e))

    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    with open(os.path.join(logdir, "slim_classic.log"), "a", encoding="utf-8") as f:
        f.write("%s\t%s\t%s\t%d 项\t释放 %s\n" %
                (stamp, manifest["mode"], game, len(manifest["removed"]), human(freed)))

    print("-" * 68)
    print("完成：删除 %d 项，释放 %s" % (len(manifest["removed"]), human(freed)))
    if manifest["failed"]:
        print("有 %d 项失败，详见清单。" % len(manifest["failed"]))
    print("清单：" + manifest_path)

    if args.make_launcher:
        bat = make_launcher(game)
        print("已生成启动脚本：" + bat)

    print()
    print("以后启动方式：Classic\\ScummVM\\scummvm.exe --config=scummvm-bladerunner.ini bladerunner-rc")
    print("想恢复增强版：Steam 库里对该游戏执行『验证文件完整性』，会重新下载被删的文件。")
    print("提示：建议在 Steam 里把该游戏更新策略设为『仅在我启动时更新』，否则可能被自动下回来。")
    return 0 if not manifest["failed"] else 1


if __name__ == "__main__":
    sys.exit(main())
