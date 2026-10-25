[CmdletBinding()]
param(
    [ValidateSet('Main','Current')][string]$InstallDrive,
    [string]$InstallRoot,
    [ValidateSet('Auto','Standard','High','Core')][string]$Profile='Auto',
    [ValidateSet('Rules','LocalAI')][string]$Selection='Rules',
    [switch]$Check,
    [switch]$Verify,
    [switch]$Yes
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'setup\System.ps1')
$hardware = Get-ProjectSystem
$hardware.profile = Get-ProjectProfile $hardware $Profile.ToLowerInvariant()
$manifest = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'setup\dependencies.json') -Raw | ConvertFrom-Json
Write-Host ("Detected: {0}; {1} GB RAM; {2} logical CPU cores" -f $hardware.os,$hardware.ram_gib,$hardware.cores)
foreach ($gpu in $hardware.gpus) { Write-Host ("GPU: {0}; {1} MiB VRAM; driver {2}" -f $gpu.name,$gpu.vram_mib,$gpu.driver) }
if (-not $Check -and -not $Yes -and -not $PSBoundParameters.ContainsKey('Selection')) {
    Write-Host 'Model selection: 1. Hardware rules (default, zero AI tokens); 2. Optional existing local AI advisor'
    $choice = Read-Host 'Choose 1 or 2 [1]'
    if ($choice -eq '2') { $Selection = 'LocalAI' }
}
if (-not $Check -and -not $Yes -and $Profile -eq 'Auto' -and $hardware.profile -eq 'high' -and $manifest.project -eq 'contentfactory') {
    Write-Host 'This PC supports larger visual models. Approved narrators remain unchanged in either choice.'
    Write-Host '1. Current approved pipeline + SD1.5 visuals (default)'
    Write-Host '2. Larger SDXL illustration model for HistoryForge (6.94 GB weights, requires visual review)'
    Write-Host 'SDXL creates illustrations for the existing video pipeline; it is not an AI-video or replacement audio engine.'
    $choice = Read-Host 'Choose 1 or 2 [1]'
    if ($choice -ne '2') { $hardware.profile = 'standard' }
}
if ($manifest.project -eq 'news' -and $hardware.profile -eq 'high') {
    Write-Host 'News uses the approved Chatterbox narrator and current video renderer on this PC. No replacement engine is installed.'
    $hardware.profile = 'standard'
}
$saved = Join-Path $PSScriptRoot '.runtime.json'
if (-not $InstallRoot -and -not $InstallDrive -and (Test-Path -LiteralPath $saved)) {
    $previous = Get-Content -LiteralPath $saved -Raw | ConvertFrom-Json
    $InstallRoot = $previous.shared_root
}
if ($Check -and -not $InstallRoot -and -not $InstallDrive) { $InstallDrive = 'Current' }
$install = Get-InstallLocation $PSScriptRoot $InstallDrive $InstallRoot
$folder = Join-Path $PSScriptRoot '.setup'
New-Item -ItemType Directory -Path $folder -Force | Out-Null
$hardwarePath = Join-Path $folder 'hardware.json'
[IO.File]::WriteAllText($hardwarePath, ($hardware | ConvertTo-Json -Depth 6), (New-Object Text.UTF8Encoding($false)))
Write-Host "Profile: $($hardware.profile); missing dependencies: $install"
$candidates = @()
if (Test-Path -LiteralPath $saved) {
    $previous = Get-Content -LiteralPath $saved -Raw | ConvertFrom-Json
    $candidates += $previous.base_python
}
$candidates += @(
    (Join-Path $PSScriptRoot 'AI-Software-Company\.tools\python\cpython-3.12.13-windows-x86_64-none\python.exe'),
    (Join-Path $PSScriptRoot '..\ContentFactory\AI-Software-Company\.tools\python\cpython-3.12.13-windows-x86_64-none\python.exe')
)
$command = Get-Command python.exe -ErrorAction SilentlyContinue
if ($command -and $command.Source -notlike '*WindowsApps*') { $candidates += $command.Source }
if (Test-Path -LiteralPath (Join-Path $install 'python')) {
    $candidates += @(Get-ChildItem -LiteralPath (Join-Path $install 'python') -Directory | ForEach-Object { Join-Path $_.FullName 'python.exe' })
}
$python = $null
foreach ($candidate in $candidates) {
    if ($candidate -and (Test-Path -LiteralPath $candidate)) {
        $version = & $candidate -B -c "import sys; print(str(sys.version_info.major)+'.'+str(sys.version_info.minor))" 2>$null
        if ($LASTEXITCODE -eq 0 -and $version -eq '3.12') { $python = $candidate; break }
    }
}
if (-not $python -and $Check) {
    Write-Host 'Python 3.12 is missing. Check mode downloaded nothing; run Setup.ps1 to bootstrap it.'
    $manifest.components | ForEach-Object { Write-Host "REQUIRED: $_ (detailed package checks need Python)" }
    exit 2
}
if (-not $Check -and -not $Yes) {
    $answer = Read-Host 'Install missing compatible dependencies using this plan? [y/N]'
    if ($answer -notin @('y','Y','yes','YES')) { Write-Host 'No installation performed.'; exit 0 }
}
$uv = Get-Command uv.exe -ErrorAction SilentlyContinue
$uvPath = if ($uv) { $uv.Source } else { Join-Path $install 'bin\uv.exe' }
if (-not $Check -and -not (Test-Path -LiteralPath $uvPath)) {
    New-Item -ItemType Directory -Path (Join-Path $install 'downloads') -Force | Out-Null
    New-Item -ItemType Directory -Path (Join-Path $install 'bin') -Force | Out-Null
    $archive = Join-Path $install 'downloads\uv.zip'
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -UseBasicParsing -Uri $manifest.uv.url -OutFile $archive
    if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash -ine $manifest.uv.sha256) { throw 'uv download checksum mismatch.' }
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $zip = [IO.Compression.ZipFile]::OpenRead($archive)
    try {
        $entries = @($zip.Entries | Where-Object { $_.Name -eq 'uv.exe' })
        if ($entries.Count -ne 1) { throw 'Unexpected uv archive layout.' }
        [IO.Compression.ZipFileExtensions]::ExtractToFile($entries[0], $uvPath, $false)
    } finally { $zip.Dispose() }
}
if (-not $python) {
    $env:UV_PYTHON_INSTALL_DIR = Join-Path $install 'python'
    $env:UV_PYTHON_BIN_DIR = Join-Path $install 'bin'
    $env:UV_CACHE_DIR = Join-Path $install 'cache\uv'
    $env:UV_PYTHON_INSTALL_REGISTRY = 'false'
    & $uvPath python install $manifest.python --no-bin
    if ($LASTEXITCODE -ne 0) { throw 'Python installation failed.' }
    $python = & $uvPath python find $manifest.python --managed-python
    if ($LASTEXITCODE -ne 0) { throw 'Installed Python could not be located.' }
}
$arguments = @('-B', (Join-Path $PSScriptRoot 'setup\bootstrap.py'), '--root', $PSScriptRoot, '--install-root', $install, '--hardware', $hardwarePath, '--uv', $uvPath, '--selection', $Selection.ToLowerInvariant())
if ($Check) { $arguments += '--check' }
if ($Verify) { $arguments += '--verify' }
& $python @arguments
exit $LASTEXITCODE
