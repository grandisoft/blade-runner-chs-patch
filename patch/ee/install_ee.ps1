param([string]$GameDir = "")

$ErrorActionPreference = "Stop"
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}
Add-Type -AssemblyName System.IO.Compression.FileSystem
Add-Type -AssemblyName System.IO.Compression

$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$PayloadLoc  = Join-Path $Here "payload\loc_en.txt"
$PayloadFont = Join-Path $Here "payload\font.ttf"
$BackupName  = "_ee_chs_backup"

function Test-GameRoot {
    param([string]$p)
    if ([string]::IsNullOrWhiteSpace($p)) { return $false }
    return (Test-Path (Join-Path $p "BladeRunnerEngine.kpf")) -and (Test-Path (Join-Path $p "fonts.kpf"))
}

function Get-Candidates {
    $list = @()
    if ($GameDir) { $list += $GameDir }
    $list += $Here
    $list += (Split-Path -Parent $Here)
    try {
        $sp = (Get-ItemProperty "HKCU:\Software\Valve\Steam" -ErrorAction Stop).SteamPath
        if ($sp) {
            $sp = $sp -replace "/", "\"
            $list += (Join-Path $sp "steamapps\common\Blade Runner Enhanced Edition")
            $vdf = Join-Path $sp "steamapps\libraryfolders.vdf"
            if (Test-Path $vdf) {
                foreach ($m in [regex]::Matches((Get-Content $vdf -Raw), '"path"\s+"([^"]+)"')) {
                    $lib = $m.Groups[1].Value -replace "\\\\", "\"
                    $list += (Join-Path $lib "steamapps\common\Blade Runner Enhanced Edition")
                }
            }
        }
    } catch {}
    foreach ($d in @("C","D","E","F","G","H","I")) {
        $list += "${d}:\SteamLibrary\steamapps\common\Blade Runner Enhanced Edition"
        $list += "${d}:\Program Files (x86)\Steam\steamapps\common\Blade Runner Enhanced Edition"
        $list += "${d}:\GOG Games\Blade Runner Enhanced Edition"
    }
    return $list
}

Write-Host ""
Write-Host "  Blade Runner Enhanced Edition 简体中文补丁  v1.3" -ForegroundColor Cyan
Write-Host "  ------------------------------------------------" -ForegroundColor DarkGray
Write-Host ""

if (-not (Test-Path $PayloadLoc))  { Write-Host "  [错误] 缺少 payload\loc_en.txt，请完整解压压缩包。" -ForegroundColor Red; exit 1 }
if (-not (Test-Path $PayloadFont)) { Write-Host "  [错误] 缺少 payload\font.ttf，请完整解压压缩包。" -ForegroundColor Red; exit 1 }

$Found = $null
foreach ($c in (Get-Candidates)) {
    if (Test-GameRoot $c) { $Found = (Resolve-Path $c).Path; break }
}
if (-not $Found) {
    Write-Host "  [错误] 没有找到游戏目录。" -ForegroundColor Red
    Write-Host "         请把本补丁解压到游戏根目录后再运行，或手动指定：" -ForegroundColor Gray
    Write-Host '         install_ee.bat "D:\SteamLibrary\steamapps\common\Blade Runner Enhanced Edition"' -ForegroundColor Gray
    exit 1
}
Write-Host "  游戏目录：$Found" -ForegroundColor Green
Write-Host ""

$Running = Get-Process -Name "BladeRunnerRemastered" -ErrorAction SilentlyContinue
if ($Running) {
    Write-Host "  [请先退出游戏] 检测到 BladeRunnerRemastered.exe 正在运行。" -ForegroundColor Yellow
    Write-Host "  关掉游戏后再运行本安装程序（否则文件被占用，改不了）。" -ForegroundColor Yellow
    exit 1
}

# ---- 备份原始 kpf（只在第一次备份，保留最初原版）----
$BakDir = Join-Path $Found $BackupName
New-Item -ItemType Directory -Force -Path $BakDir | Out-Null
foreach ($f in @("BladeRunnerEngine.kpf", "fonts.kpf")) {
    $src = Join-Path $Found $f
    $dst = Join-Path $BakDir $f
    if (-not (Test-Path $dst)) {
        Write-Host "  备份 $f ..." -ForegroundColor Gray
        Copy-Item $src $dst -Force
    }
}

function Update-Kpf {
    param([string]$ZipPath, [array]$Items)
    $zip = [System.IO.Compression.ZipFile]::Open($ZipPath, [System.IO.Compression.ZipArchiveMode]::Update)
    try {
        foreach ($it in $Items) {
            $old = $zip.GetEntry($it.Name)
            if ($null -ne $old) { $old.Delete() }
            if ($it.Store) { $lvl = [System.IO.Compression.CompressionLevel]::NoCompression }
            else           { $lvl = [System.IO.Compression.CompressionLevel]::Optimal }
            $e = $zip.CreateEntry($it.Name, $lvl)
            $out = $e.Open()
            $bytes = [System.IO.File]::ReadAllBytes($it.File)
            $out.Write($bytes, 0, $bytes.Length)
            $out.Close()
            Write-Host ("    {0,-34} {1,9:N0} 字节" -f $it.Name, $bytes.Length) -ForegroundColor Gray
        }
    }
    finally { $zip.Dispose() }
}

Write-Host "  写入 loc_en.txt（界面 + 对白字幕 + KIA 线索）..." -ForegroundColor White
Update-Kpf (Join-Path $Found "BladeRunnerEngine.kpf") @(
    @{ Name = "loc_en.txt"; File = $PayloadLoc; Store = $true }
)

Write-Host "  写入中文字体（NotoSans-Regular / NotoSans-Bold / Montserrat-Regular）..." -ForegroundColor White
Update-Kpf (Join-Path $Found "fonts.kpf") @(
    @{ Name = "fonts/NotoSans-Regular.ttf";   File = $PayloadFont; Store = $false },
    @{ Name = "fonts/NotoSans-Bold.ttf";      File = $PayloadFont; Store = $false },
    @{ Name = "fonts/Montserrat-Regular.ttf"; File = $PayloadFont; Store = $false }
)

# ---- 校验 ----
$ok = $true
try {
    $z = [System.IO.Compression.ZipFile]::OpenRead((Join-Path $Found "BladeRunnerEngine.kpf"))
    $e = $z.GetEntry("loc_en.txt")
    if ($null -eq $e -or $e.Length -lt 1000) { $ok = $false }
    $z.Dispose()
    $z2 = [System.IO.Compression.ZipFile]::OpenRead((Join-Path $Found "fonts.kpf"))
    foreach ($n in @("fonts/NotoSans-Regular.ttf","fonts/NotoSans-Bold.ttf","fonts/Montserrat-Regular.ttf")) {
        $e2 = $z2.GetEntry($n)
        if ($null -eq $e2 -or $e2.Length -lt 100000) { $ok = $false }
    }
    $z2.Dispose()
} catch { $ok = $false }

Write-Host ""
if ($ok) {
    Write-Host "  [完成] 安装成功。" -ForegroundColor Green
    Write-Host ""
    Write-Host "  启动游戏，语言保持 English（中文占用英文槽位）。" -ForegroundColor Gray
    Write-Host "  界面、对白字幕、KIA 线索、物品与场景名均为简体中文。" -ForegroundColor Gray
    Write-Host "  原文件备份在：$BakDir" -ForegroundColor Gray
    Write-Host "  还原请运行 uninstall_ee.bat。" -ForegroundColor Gray
    exit 0
} else {
    Write-Host "  [失败] 写入后校验不通过，正在自动还原……" -ForegroundColor Red
    foreach ($f in @("BladeRunnerEngine.kpf", "fonts.kpf")) {
        $b = Join-Path $BakDir $f
        if (Test-Path $b) { Copy-Item $b (Join-Path $Found $f) -Force }
    }
    Write-Host "  已还原为安装前的文件。" -ForegroundColor Yellow
    exit 1
}
