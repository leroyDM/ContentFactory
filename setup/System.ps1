# This file defines functions only, so detection can be tested without installing anything.
Set-StrictMode -Version Latest
function Get-ProjectSystem {
    $os = Get-CimInstance Win32_OperatingSystem
    $computer = Get-CimInstance Win32_ComputerSystem
    $cpu = @(Get-CimInstance Win32_Processor)[0]
    $gpus = @()
    $smi = Get-Command nvidia-smi.exe -ErrorAction SilentlyContinue
    if ($smi) {
        $lines = & $smi.Source '--query-gpu=name,memory.total,driver_version,compute_cap' '--format=csv,noheader,nounits' 2>$null
        if ($LASTEXITCODE -eq 0) {
            foreach ($line in $lines) {
                $fields = $line -split ',\s*'
                if ($fields.Count -eq 4) {
                    $gpus += @{name=$fields[0]; vram_mib=[int]$fields[1]; driver=$fields[2]; compute=$fields[3]}
                }
            }
        }
    }
    return @{
        windows=$true; os=$os.Caption; build=[int]$os.BuildNumber
        architecture=if ($cpu.Architecture -eq 9) {'x64'} else {'unsupported'}
        ram_gib=[math]::Round($computer.TotalPhysicalMemory / 1GB, 2)
        cpu=$cpu.Name; cores=[int]$cpu.NumberOfLogicalProcessors; gpus=$gpus
        system_drive=$env:SystemDrive; windows_directory=$env:WINDIR
    }
}
function Get-ProjectProfile($Hardware, [string]$Requested='auto') {
    if (-not $Hardware.windows -or $Hardware.architecture -ne 'x64' -or $Hardware.build -lt 19041) {
        throw 'This restore kit supports Windows 10 build 19041+ / Windows 11 on x64. ARM and other operating systems need a separate tested runtime.'
    }
    $gpu = @($Hardware.gpus | Where-Object {
        $_.vram_mib -ge 6000 -and [version]$_.driver -ge [version]'570.65' -and
        [double]$_.compute -ge 7.5 -and [double]$_.compute -le 9.0
    })
    $enoughRam = $Hardware.ram_gib -ge 15.5
    if ($Requested -in @('standard','high') -and (-not $gpu.Count -or -not $enoughRam)) {
        throw 'Full generation needs approximately 16 GB RAM, a supported NVIDIA 6 GB+ GPU (compute 7.5-9.0), and driver 570.65+. Use Core or update the driver yourself. Approved voices have no automatic CPU substitution.'
    }
    $high = $Hardware.ram_gib -ge 31 -and @($gpu | Where-Object { $_.vram_mib -ge 12000 }).Count -gt 0
    if ($Requested -eq 'high' -and -not $high) { throw 'High visuals need approximately 32 GB RAM and a supported NVIDIA GPU with 12 GB+ VRAM.' }
    if ($Requested -ne 'auto') { return $Requested }
    if ($high) { return 'high' }
    if ($gpu.Count -and $enoughRam) { return 'standard' }
    return 'core'
}
function Get-InstallLocation([string]$ProjectRoot, [string]$DriveChoice, [string]$ExplicitRoot) {
    if ($ExplicitRoot) { return [IO.Path]::GetFullPath($ExplicitRoot) }
    if (-not $DriveChoice) {
        Write-Host 'Where should MISSING dependencies be installed? Compatible existing installs will be reused.'
        Write-Host "1. Main drive ($env:SystemDrive, where Windows is installed)"
        Write-Host "2. Current drive ($([IO.Path]::GetPathRoot($ProjectRoot)), where this project was cloned)"
        do { $answer = Read-Host 'Choose 1 or 2' } until ($answer -in @('1','2'))
        $DriveChoice = if ($answer -eq '1') {'Main'} else {'Current'}
    }
    if ($DriveChoice -eq 'Current') { return Join-Path ([IO.Path]::GetPathRoot($ProjectRoot)) 'ContentFactoryRuntime' }
    $local = [Environment]::GetFolderPath('LocalApplicationData')
    if ([IO.Path]::GetPathRoot($local).TrimEnd('\') -ieq $env:SystemDrive) {
        return Join-Path $local 'ContentFactoryRuntime'
    }
    return Join-Path ($env:SystemDrive + '\') ('ContentFactoryRuntime\' + $env:USERNAME)
}
