# voice-bridge watcher (mode A: a Claude Code session is open)
# 음성 채팅이 GitHub inbox 파일에 적으면 → 새 줄을 찾아 출력하고 끝남 → 열려 있는 Claude Code 방이 받아서 처리.
# Waiting costs no Claude usage: this loop does the waiting. Never pulls, stashes or resets your working folder.
#
# usage: powershell -NoProfile -File bridge-watch.ps1 -Repo C:\path\to\repo [-Inbox inbox.md] [-Branch main]
#        [-Interval 60] [-NtfyTopic my-long-random-topic]
param(
    [Parameter(Mandatory = $true)][string]$Repo,
    [string]$Inbox = "inbox.md",
    [string]$Branch = "main",
    [int]$Interval = 60,
    [string]$DoneMark = "(done)",
    [string[]]$UrgentPrefixes = @("!", "급", "URGENT"),
    [string]$NtfyTopic = ""
)
. (Join-Path $PSScriptRoot "bridge-common.ps1")

$check = Read-BridgeInbox $Repo $Inbox $Branch
if ($null -eq $check) { Write-Error "git fetch failed: check the repo path and your network"; exit 2 }
while ($true) {
    $new = Get-BridgeNewLines $Repo $Inbox $Branch $DoneMark $UrgentPrefixes
    if ($new -and $new.Count -gt 0) {
        $outFile = Join-Path $PSScriptRoot "inbox-new.txt"   # same lines as UTF-8 file: some consoles garble non-English output
        [IO.File]::WriteAllLines($outFile, [string[]]$new, (New-Object Text.UTF8Encoding $false))
        "NEW-INBOX-LINES: $($new.Count) ($Inbox @ origin/$Branch) saved to $outFile"
        $new
        Send-BridgeNotice $NtfyTopic "PC got $($new.Count) new task(s)"
        exit 0
    }
    Start-Sleep $Interval
}
