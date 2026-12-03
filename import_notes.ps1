# 把本目录的笔记批量写入正在运行的 LLM Wiki（走本地 HTTP API）
#
# 用法（LLM Wiki 必须已打开，且 Settings → API + MCP 里勾了 Enable local HTTP API）：
#   .\import_notes.ps1
#   .\import_notes.ps1 -ProjectId a1b2c3d4-...      # 指定项目，默认当前项目
#   .\import_notes.ps1 -Subdir wiki               # 改写入位置，默认 wiki/notes
#   .\import_notes.ps1 -Embed                     # 写完后顺便建向量索引
#   $env:LLM_WIKI_API_TOKEN="xxx"; .\import_notes.ps1   # 关掉了免 token 模式时

param(
    [string]$ProjectId = "current",
    [string]$BaseUrl   = "http://127.0.0.1:19828/api/v1",
    [string]$Token     = $env:LLM_WIKI_API_TOKEN,
    [string]$Subdir    = "wiki/notes",
    [switch]$Embed,
    [switch]$AllowOverwrite
)

$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path

# README 和统计报告不进 wiki
$exclude = @("README.md", "笔记统计.md")
$files = Get-ChildItem -LiteralPath $here -Filter *.md |
         Where-Object { $_.Name -notin $exclude } |
         Sort-Object Name

if (-not $files) { Write-Host "没有找到笔记文件" -ForegroundColor Yellow; exit 1 }

# ---- 1. 健康检查 ----
try {
    $null = Invoke-RestMethod -Uri "$BaseUrl/health" -TimeoutSec 5
} catch {
    Write-Host "连不上 LLM Wiki：$($_.Exception.Message)" -ForegroundColor Red
    Write-Host "请先打开应用，并在 Settings → API + MCP 里勾选 Enable local HTTP API。" -ForegroundColor Yellow
    exit 1
}

$headers = @{}
if ($Token) {
    $headers["Authorization"] = "Bearer $Token"
    Write-Host "使用 token 认证" -ForegroundColor DarkGray
} else {
    Write-Host "未提供 token（需要已开启 Allow access without a token）" -ForegroundColor DarkGray
}

# ---- 2. 确认项目 ----
try {
    $projects = Invoke-RestMethod -Uri "$BaseUrl/projects" -Headers $headers
    $target = if ($ProjectId -eq "current") {
        $projects.currentProject
    } else {
        $projects.projects | Where-Object { $_.id -eq $ProjectId } | Select-Object -First 1
    }
    if ($target) {
        Write-Host ("目标项目：" + $target.name + "  [" + $target.id + "]") -ForegroundColor Cyan
    } else {
        Write-Host "没找到项目 $ProjectId，继续按 current 尝试" -ForegroundColor Yellow
    }
} catch {
    Write-Host "读取项目列表失败：$($_.Exception.Message)" -ForegroundColor Yellow
}

# ---- 3. 逐个写入 ----
$ok = 0; $fail = 0; $written = @()

foreach ($f in $files) {
    $path = "$Subdir/$($f.Name)"
    $content = Get-Content -LiteralPath $f.FullName -Raw -Encoding UTF8
    $payload = @{
        path           = $path
        content        = $content
        allowOverwrite = [bool]$AllowOverwrite
    } | ConvertTo-Json -Compress
    $bytes = [System.Text.Encoding]::UTF8.GetBytes($payload)

    try {
        $r = Invoke-RestMethod -Method Post -Uri "$BaseUrl/projects/$ProjectId/pages/write" `
             -Headers $headers -Body $bytes -ContentType "application/json; charset=utf-8"
        if ($r.ok -and $r.result.verified) {
            $ok++
            $written += $path
            Write-Host ("OK    " + $path) -ForegroundColor Green
        } else {
            $fail++
            Write-Host ("FAIL  " + $path + "  " + ($r.error | Out-String)) -ForegroundColor Red
        }
    } catch {
        $fail++
        Write-Host ("ERR   " + $path + "  " + $_.Exception.Message) -ForegroundColor Red
    }
}

# ---- 4. 可选：建向量索引 ----
if ($Embed -and $written.Count -gt 0) {
    Write-Host "`n建立向量索引…" -ForegroundColor DarkGray
    foreach ($p in $written) {
        $body = (@{ path = $p; force = $false } | ConvertTo-Json -Compress)
        $b = [System.Text.Encoding]::UTF8.GetBytes($body)
        try {
            $r = Invoke-RestMethod -Method Post -Uri "$BaseUrl/projects/$ProjectId/pages/embed" `
                 -Headers $headers -Body $b -ContentType "application/json; charset=utf-8"
            Write-Host ("EMB   " + $p + "  chunks=" + $r.result.chunks) -ForegroundColor DarkGray
        } catch {
            Write-Host ("EMB-FAIL " + $p + "  " + $_.Exception.Message) -ForegroundColor Yellow
        }
    }
}

Write-Host ""
Write-Host ("完成：成功 $ok 篇，失败 $fail 篇") -ForegroundColor Cyan
if ($fail -gt 0) {
    Write-Host "常见原因：目标路径已存在（加 -AllowOverwrite）、父目录不被允许（试 -Subdir wiki）、token 不对。" -ForegroundColor Yellow
    exit 1
}
