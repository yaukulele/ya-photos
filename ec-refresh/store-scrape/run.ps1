$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$ProgressPreference = 'SilentlyContinue'
$d = Join-Path $env:USERPROFILE 'momo-scrape'
New-Item -ItemType Directory -Force $d | Out-Null
Set-Location $d
$base = 'https://yaukulele.github.io/ya-photos/ec-refresh/store-scrape'
Write-Host '[1/4] Checking Node.js ...'
$useNode = $null
$n = Get-Command node -ErrorAction SilentlyContinue
if ($n) { $v = (& node -v) -replace 'v',''; if ([int]($v.Split('.')[0]) -ge 18) { $useNode = Split-Path $n.Source } }
if (-not $useNode) {
  $nd = Join-Path $d 'node-v22.12.0-win-x64'
  if (-not (Test-Path (Join-Path $nd 'node.exe'))) {
    Write-Host '      Downloading portable Node.js (about 30MB) ...'
    Invoke-WebRequest 'https://nodejs.org/dist/v22.12.0/node-v22.12.0-win-x64.zip' -OutFile (Join-Path $d 'node.zip') -UseBasicParsing
    Expand-Archive (Join-Path $d 'node.zip') -DestinationPath $d -Force
  }
  $useNode = $nd
}
$env:Path = "$useNode;$env:Path"
Write-Host '[2/4] Downloading script ...'
Invoke-WebRequest "$base/scrape.js?t=$(Get-Random)" -OutFile (Join-Path $d 'scrape.js') -UseBasicParsing
Invoke-WebRequest "$base/todo.json?t=$(Get-Random)" -OutFile (Join-Path $d 'todo.json') -UseBasicParsing
Write-Host '[3/4] Installing browser driver ...'
if (-not (Test-Path (Join-Path $d 'node_modules\puppeteer-core'))) {
  if (-not (Test-Path (Join-Path $d 'package.json'))) { '{"name":"momo-scrape","private":true}' | Out-File -Encoding ascii (Join-Path $d 'package.json') }
  & (Join-Path $useNode 'npm.cmd') install puppeteer-core@23 --no-audit --no-fund --loglevel=error
}
$cands = @(
  "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
  "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
  "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe",
  "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe",
  "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe")
$br = $cands | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $br) { Write-Host 'Chrome / Edge not found.'; return }
Write-Host '[4/4] Running (about 20-30 min, keep this window open) ...'
& (Join-Path $useNode 'node.exe') (Join-Path $d 'scrape.js') $br
