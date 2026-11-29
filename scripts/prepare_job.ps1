param(
    [Parameter(Position = 0)]
    [string]$VideoPath,

    [switch]$NoApp
)

$ErrorActionPreference = 'Stop'
[Console]::InputEncoding = [System.Text.UTF8Encoding]::new($false)
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)

$AgentRoot = Split-Path -Parent $PSScriptRoot

function Open-AgentWorkspace {
    param(
        [Parameter(Mandatory)]
        [string]$WorkspacePath,

        [Parameter(Mandatory)]
        [string]$InitialPrompt
    )

    $WorkspacePath = [System.IO.Path]::GetFullPath($WorkspacePath)
    if (-not (Test-Path -LiteralPath $WorkspacePath -PathType Container)) {
        throw "Agent çalışma klasörü bulunamadı: $WorkspacePath"
    }

    $EncodedPath = [System.Uri]::EscapeDataString($WorkspacePath)
    $EncodedPrompt = [System.Uri]::EscapeDataString($InitialPrompt)
    $DeepLink = "codex://threads/new?path=$EncodedPath&prompt=$EncodedPrompt"

    try {
        Start-Process -FilePath $DeepLink -ErrorAction Stop
    }
    catch {
        throw "Kurulu ChatGPT/Codex uygulaması codex: protokolüyle açılamadı. Hata: $($_.Exception.Message)"
    }
}

if ([string]::IsNullOrWhiteSpace($VideoPath)) {
    $VideoPath = Read-Host 'MP4 dosyasının veya video klasörünün tam yolunu girin'
}

$VideoPath = $VideoPath.Trim().Trim('"').Trim("'")
if ([string]::IsNullOrWhiteSpace($VideoPath)) {
    throw 'Video yolu boş bırakılamaz.'
}

$Resolved = Resolve-Path -LiteralPath $VideoPath -ErrorAction Stop
$ResolvedPath = $Resolved.Path
if ((Get-Item -LiteralPath $ResolvedPath).PSIsContainer) {
    $Candidate = Join-Path $ResolvedPath 'output.mp4'
    if (-not (Test-Path -LiteralPath $Candidate -PathType Leaf)) {
        throw "Klasörde output.mp4 bulunamadı: $ResolvedPath"
    }
    $ResolvedPath = $Candidate
}

if ([System.IO.Path]::GetExtension($ResolvedPath) -ine '.mp4') {
    throw "Yalnız MP4 kabul edilir: $ResolvedPath"
}

$Python = Get-Command python -ErrorAction SilentlyContinue
if (-not $Python) {
    $Python = Get-Command py -ErrorAction SilentlyContinue
}
if (-not $Python) {
    throw 'Python bulunamadı.'
}

$Preflight = Join-Path $AgentRoot '.agents\skills\youtube-shorts-publisher\scripts\preflight.py'
Write-Host ''
Write-Host 'Video ön kontrolü çalışıyor...' -ForegroundColor Cyan
& $Python.Source $Preflight $ResolvedPath --write-current-job
$PreflightExit = $LASTEXITCODE

$Prompt = "`$youtube-shorts-publisher becerisini kullan. data/current-job.json içindeki videoyu denetle, bulguları açıkla ve onay sınırları içinde YouTube Studio yükleme akışını yürüt."
if (Get-Command Set-Clipboard -ErrorAction SilentlyContinue) {
    Set-Clipboard -Value $Prompt
    Write-Host 'Codex başlangıç metni panoya kopyalandı.' -ForegroundColor Green
}

if ($NoApp) {
    exit $PreflightExit
}

Write-Host 'Kurulu ChatGPT/Codex uygulamasında yeni görev açılıyor. Metin hazır gelince Gönder düğmesine basın.' -ForegroundColor Cyan
Open-AgentWorkspace -WorkspacePath $AgentRoot -InitialPrompt $Prompt
exit 0
