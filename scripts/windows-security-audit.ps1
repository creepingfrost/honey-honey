[CmdletBinding(SupportsShouldProcess=$true)]
param(
    [switch]$ApplySafeBaseline,
    [string]$ReportDirectory=(Join-Path $PSScriptRoot '..\reports')
)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest

function Test-Admin {
    $id=[Security.Principal.WindowsIdentity]::GetCurrent()
    $p=[Security.Principal.WindowsPrincipal]::new($id)
    return $p.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}
function Add-Finding($list,[string]$area,[string]$status,[string]$detail,[string]$recommendation) {
    $list.Add([pscustomobject]@{area=$area;status=$status;detail=$detail;recommendation=$recommendation}) | Out-Null
}
function Read-Reg([string]$path,[string]$name) {
    try { return (Get-ItemProperty -LiteralPath $path -Name $name -ErrorAction Stop).$name } catch { return $null }
}
if ($env:OS -ne 'Windows_NT') { throw 'Tento skript je určen pouze pro Windows.' }

$findings=[System.Collections.Generic.List[object]]::new()
$actions=[System.Collections.Generic.List[object]]::new()
$admin=Test-Admin

try {
    foreach($p in Get-NetFirewallProfile) {
        Add-Finding $findings "Firewall/$($p.Name)" $(if($p.Enabled){'PASS'}else{'FAIL'}) "Enabled=$($p.Enabled); Inbound=$($p.DefaultInboundAction); Outbound=$($p.DefaultOutboundAction)" 'Zapněte firewall pro všechny profily a ponechte příchozí provoz implicitně blokovaný.'
    }
} catch { Add-Finding $findings 'Firewall' 'UNKNOWN' $_.Exception.Message 'Spusťte audit jako správce.' }

try {
    $mp=Get-MpComputerStatus
    foreach($x in @(
        @{n='Defender/Antivirus';v=$mp.AntivirusEnabled},
        @{n='Defender/RealTime';v=$mp.RealTimeProtectionEnabled},
        @{n='Defender/Behavior';v=$mp.BehaviorMonitorEnabled},
        @{n='Defender/IOAV';v=$mp.IoavProtectionEnabled},
        @{n='Defender/Antispyware';v=$mp.AntispywareEnabled}
    )) {
        Add-Finding $findings $x.n $(if($x.v -eq $true){'PASS'}elseif($x.v -eq $false){'FAIL'}else{'UNKNOWN'}) "Enabled=$($x.v)" 'Ověřte Defender a případné centrální bezpečnostní politiky.'
    }
    Add-Finding $findings 'Defender/Signatures' 'INFO' "Age=$($mp.AntivirusSignatureAge); Updated=$($mp.AntivirusSignatureLastUpdated)" 'Udržujte definice aktuální.'
} catch { Add-Finding $findings 'Defender' 'UNKNOWN' $_.Exception.Message 'Ověřte stav Defenderu nebo spravovaného AV produktu.' }

try {
    $sb=Confirm-SecureBootUEFI
    Add-Finding $findings 'Platform/SecureBoot' $(if($sb){'PASS'}else{'FAIL'}) "SecureBoot=$sb" 'Pokud to hardware podporuje, zapněte Secure Boot v UEFI.'
} catch { Add-Finding $findings 'Platform/SecureBoot' 'UNKNOWN' $_.Exception.Message 'Může jít o BIOS režim, nepodporované UEFI nebo chybějící oprávnění.' }

try {
    $v=Get-BitLockerVolume | Where-Object {$_.MountPoint -eq $env:SystemDrive} | Select-Object -First 1
    if($null -ne $v) {
        Add-Finding $findings 'Platform/BitLocker' $(if($v.ProtectionStatus -eq 'On'){'PASS'}else{'WARN'}) "Volume=$($v.VolumeStatus); Protection=$($v.ProtectionStatus)" 'Zvažte šifrování systémového disku; před zapnutím bezpečně uložte recovery key.'
    } else { Add-Finding $findings 'Platform/BitLocker' 'UNKNOWN' 'Systémový svazek nebyl nalezen.' 'Ověřte podporu BitLockeru nebo Device Encryption.' }
} catch { Add-Finding $findings 'Platform/BitLocker' 'UNKNOWN' $_.Exception.Message 'BitLocker může záviset na edici Windows a oprávněních.' }

$rdp=Read-Reg 'HKLM:\SYSTEM\CurrentControlSet\Control\Terminal Server' 'fDenyTSConnections'
Add-Finding $findings 'RemoteAccess/RDP' $(if($rdp -eq 1){'PASS'}elseif($rdp -eq 0){'WARN'}else{'UNKNOWN'}) "fDenyTSConnections=$rdp" 'Pokud RDP potřebujete, omezte jej přes VPN/firewall a vyžadujte NLA.'
$smb=Read-Reg 'HKLM:\SYSTEM\CurrentControlSet\Services\LanmanServer\Parameters' 'SMB1'
Add-Finding $findings 'Network/SMB1Registry' $(if($smb -eq 0){'PASS'}elseif($null -eq $smb){'INFO'}else{'WARN'}) "Registry SMB1=$smb; nepřítomná hodnota nepotvrzuje stav Windows feature." 'Ověřte SMB1Protocol ve Windows Optional Features a SMBv1 nepovolujte.'

if(Get-Command docker -ErrorAction SilentlyContinue) {
    try { $dv=& docker info --format '{{.ServerVersion}}' 2>$null; Add-Finding $findings 'Honeynet/Docker' 'INFO' "Docker server=$dv" 'Udržujte Docker aktualizovaný a honeypot oddělte od LAN.' }
    catch { Add-Finding $findings 'Honeynet/Docker' 'WARN' 'Docker daemon není dostupný.' 'Ověřte Docker Desktop/Engine.' }
} else { Add-Finding $findings 'Honeynet/Docker' 'INFO' 'Docker CLI nebylo nalezeno.' 'Pokud Docker používáte, instalujte jej z oficiálního zdroje.' }

if($ApplySafeBaseline) {
    if(-not $admin){throw 'Pro -ApplySafeBaseline spusťte PowerShell jako správce.'}
    $changes=@(
        @{n='Zapnutí Windows Firewall';a={Set-NetFirewallProfile -Profile Domain,Private,Public -Enabled True}},
        @{n='Defender real-time protection';a={Set-MpPreference -DisableRealtimeMonitoring $false}},
        @{n='Defender behavior monitoring';a={Set-MpPreference -DisableBehaviorMonitoring $false}},
        @{n='Defender IOAV protection';a={Set-MpPreference -DisableIOAVProtection $false}},
        @{n='Defender PUA protection';a={Set-MpPreference -PUAProtection Enabled}},
        @{n='Defender cloud protection';a={Set-MpPreference -MAPSReporting Advanced}}
    )
    foreach($c in $changes) {
        try {
            if($PSCmdlet.ShouldProcess($env:COMPUTERNAME,$c.n)) {
                & $c.a
                $actions.Add([pscustomobject]@{action=$c.n;result='APPLIED'}) | Out-Null
            } else { $actions.Add([pscustomobject]@{action=$c.n;result='SKIPPED'}) | Out-Null }
        } catch { $actions.Add([pscustomobject]@{action=$c.n;result='FAILED';error=$_.Exception.Message}) | Out-Null }
    }
}

New-Item -ItemType Directory -Force -Path $ReportDirectory | Out-Null
$path=Join-Path $ReportDirectory ("windows-security-"+(Get-Date -Format 'yyyyMMdd-HHmmss')+'.json')
[ordered]@{
    schema_version='1.0'
    generated_at=(Get-Date).ToUniversalTime().ToString('o')
    computer=$env:COMPUTERNAME
    user=[Security.Principal.WindowsIdentity]::GetCurrent().Name
    elevated=$admin
    apply_requested=[bool]$ApplySafeBaseline
    findings=@($findings)
    actions=@($actions)
    notes=@('Orientační audit, nikoli certifikace.','Skript nemění RDP, BitLocker, UEFI, SMB ani Docker.','Nevytváří veřejná firewall pravidla a nevystavuje honeypot do internetu.')
} | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $path -Encoding UTF8

$findings | Format-Table area,status,detail -AutoSize
if($actions.Count){Write-Host ([Environment]::NewLine+'Provedené akce:');$actions|Format-Table -AutoSize}
Write-Host ([Environment]::NewLine+'Report: '+$path) -ForegroundColor Green
