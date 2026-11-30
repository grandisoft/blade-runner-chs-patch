param([string]$GameDir = "")

$ErrorActionPreference = "Stop"
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}

$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$BackupName = "_ee_chs_backup"

function Test-GameRoot {
    param([string]$p)
    if ([string]::IsNullOrWhiteSpace($p)) { return $false }
    return (Test-Path (Join-Path $p "BladeRunnerEngine.kpf")) -and (Test-Path (Join-Path $p "fonts.kpf"))
}

Write-Host ""
Write-Host "  Blade Runner Enhanced Edition 中文补丁 — 卸载 / 还原" -ForegroundColor Cyan
Write-Host "  ---------------------------------------------------" -ForegroundColor DarkGray
Write-Host ""

$Found = $null
$cands = @()
if ($GameDir) { $cands += $GameDir }
$cands += $Here
$cands += (Split-Path -Parent $Here)
try {
    $sp = (Get-ItemProperty "HKCU:\Software\Valve\Steam" -ErrorAction Stop).SteamPath
    if ($sp) {
        $sp = $sp -replace "/", "\"
        $cands += (Join-Path $sp "steamapps\common\Blade Runner Enhanced Edition")
        $vdf = Join-Path $sp "steamapps\libraryfolders.vdf"
        if (Test-Path $vdf) {
            foreach ($m in [regex]::Matches((Get-Content $vdf -Raw), '"path"\s+"([^"]+)"')) {
                $lib = $m.Groups[1].Value -replace "\\\\", "\"
                $cands += (Join-Path $lib "steamapps\common\Blade Runner Enhanced Edition")
            }
        }
    }
} catch {}
foreach ($d in @("C","D","E","F","G","H","I")) {
    $cands += "${d}:\SteamLibrary\steamapps\common\Blade Runner Enhanced Edition"
    $cands += "${d}:\Program Files (x86)\Steam\steamapps\common\Blade Runner Enhanced Edition"
    $cands += "${d}:\GOG Games\Blade Runner Enhanced Edition"
}
foreach ($c in $cands) {
    if (Test-GameRoot $c) { $Found = (Resolve-Path $c).Path; break }
}
if (-not $Found) {
    Write-Host "  [错误] 没有找到游戏目录，可在命令行指定：" -ForegroundColor Red
    Write-Host '         uninstall_ee.bat "D:\...\Blade Runner Enhanced Edition"' -ForegroundColor Gray
    exit 1
}
Write-Host "  游戏目录：$Found" -ForegroundColor Green

$Running = Get-Process -Name "BladeRunnerRemastered" -ErrorAction SilentlyContinue
if ($Running) {
    Write-Host "  [请先退出游戏] BladeRunnerRemastered.exe 正在运行。" -ForegroundColor Yellow
    exit 1
}

$BakDir = Join-Path $Found $BackupName
if (-not (Test-Path $BakDir)) {
    Write-Host "  没有找到安装备份 $BackupName\，可能从未安装过本补丁。" -ForegroundColor Yellow
    Write-Host "  如需回到英文原版：Steam 库 → 右键游戏 → 属性 → 已安装文件 → 验证文件完整性。" -ForegroundColor Gray
    exit 1
}

foreach ($f in @("BladeRunnerEngine.kpf", "fonts.kpf")) {
    $b = Join-Path $BakDir $f
    if (Test-Path $b) {
        Write-Host "  还原 $f ..." -ForegroundColor Gray
        Copy-Item $b (Join-Path $Found $f) -Force
    } else {
        Write-Host "  [警告] 备份缺少 $f，跳过。" -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "  [完成] 已还原为安装前的英文原版。" -ForegroundColor Green
Write-Host "  备份目录 $BakDir 可以手动删除。" -ForegroundColor Gray
exit 0
