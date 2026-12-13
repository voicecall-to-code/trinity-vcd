# voice-bridge shared helpers (dot-sourced by the other scripts)
[Console]::OutputEncoding = [Text.Encoding]::UTF8

function Get-BridgeStatePath([string]$Repo, [string]$Inbox) {
    $md5 = [Security.Cryptography.MD5]::Create().ComputeHash([Text.Encoding]::UTF8.GetBytes("$Repo|$Inbox"))
    $key = [BitConverter]::ToString($md5).Replace("-", "").Substring(0, 12)
    return Join-Path $PSScriptRoot ".seen_$key.txt"
}

# Reads origin/<branch>:<inbox> with fetch + show only. $null = fetch failed, @() = file missing.
function Read-BridgeInbox([string]$Repo, [string]$Inbox, [string]$Branch) {
    git -C $Repo fetch -q origin $Branch 2>$null
    if ($LASTEXITCODE -ne 0) { return $null }
    $raw = git -C $Repo -c core.quotepath=off show "origin/${Branch}:$Inbox" 2>$null
    if ($LASTEXITCODE -ne 0) { return @() }
    return @($raw)
}

# Returns the new, not-done lines since last time (urgent ones first) and updates the state file.
function Get-BridgeNewLines([string]$Repo, [string]$Inbox, [string]$Branch, [string]$DoneMark, [string[]]$UrgentPrefixes) {
    $state = Get-BridgeStatePath $Repo $Inbox
    $lines = Read-BridgeInbox $Repo $Inbox $Branch
    if ($null -eq $lines) { return $null }
    if (-not (Test-Path $state)) { Set-Content $state $lines.Count; return @() }   # first run: start from now
    $seen = [int](Get-Content $state)
    if ($lines.Count -lt $seen) { Set-Content $state $lines.Count; return @() }    # file was trimmed
    if ($lines.Count -eq $seen) { return @() }
    $new = @($lines[$seen..($lines.Count - 1)] | Where-Object { $_.Trim() -ne "" -and -not $_.Contains($DoneMark) })
    Set-Content $state $lines.Count
    $isUrgent = { param($l) $t = $l.TrimStart("-", " ", "*"); foreach ($p in $UrgentPrefixes) { if ($t.StartsWith($p)) { return $true } }; $false }
    $urgent = @($new | Where-Object { & $isUrgent $_ } | ForEach-Object { "[URGENT] $_" })
    $normal = @($new | Where-Object { -not (& $isUrgent $_) })
    return @($urgent + $normal)
}

# Optional phone push through ntfy (https://ntfy.sh). Free, no account. Anyone who knows the topic can read it,
# so use a long random topic and keep messages short and non-sensitive.
function Send-BridgeNotice([string]$Topic, [string]$Text, [string]$Server = "https://ntfy.sh") {
    if (-not $Topic) { return }
    try {
        $body = [Text.Encoding]::UTF8.GetBytes($Text)
        Invoke-RestMethod -Method Post -Uri "$Server/$Topic" -Body $body -ContentType "text/plain; charset=utf-8" -TimeoutSec 20 | Out-Null
    } catch { Write-Warning "notice not sent: $($_.Exception.Message)" }
}
