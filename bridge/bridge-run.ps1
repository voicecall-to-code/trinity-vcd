# voice-bridge one-shot runner (mode B: no session open)
# Windows 작업 스케줄러가 몇 분마다 한 번 실행 → 새 줄이 있으면 Claude Code(claude -p)를 불러 처리 → 답장·알림.
# 방을 안 열어 둬도 PC만 켜져 있으면 됨. 새 줄이 없으면 Claude를 부르지 않아 사용량 0.
# Needs the Claude Code CLI ("claude") on PATH and signed in.
#
# usage: powershell -NoProfile -File bridge-run.ps1 -Repo C:\path\to\repo [-Inbox inbox.md] [-Branch main]
#        [-AllowedTools "Read,Grep,Glob"] [-NtfyTopic my-long-random-topic]
param(
    [Parameter(Mandatory = $true)][string]$Repo,
    [string]$Inbox = "inbox.md",
    [string]$Replies = "replies.md",
    [string]$Branch = "main",
    [string]$DoneMark = "(done)",
    [string[]]$UrgentPrefixes = @("!", "급", "URGENT"),
    [string]$AllowedTools = "Read,Grep,Glob",   # what Claude may do without asking; keep it small
    [string]$NtfyTopic = "",
    [int]$MaxMinutes = 20
)
. (Join-Path $PSScriptRoot "bridge-common.ps1")

$lock = Join-Path $PSScriptRoot ".run.lock"
if ((Test-Path $lock) -and ((Get-Date) - (Get-Item $lock).LastWriteTime).TotalMinutes -lt $MaxMinutes) { exit 0 }   # a run is still going
Set-Content $lock (Get-Date)
try {
    $new = Get-BridgeNewLines $Repo $Inbox $Branch $DoneMark $UrgentPrefixes
    if ($null -eq $new) { Write-Warning "git fetch failed"; exit 2 }
    if ($new.Count -eq 0) { exit 0 }
    if (-not (Get-Command claude -ErrorAction SilentlyContinue)) {
        Send-BridgeNotice $NtfyTopic "PC got $($new.Count) task(s) but Claude Code CLI is not installed"
        Write-Error "claude CLI not found"; exit 3
    }
    Send-BridgeNotice $NtfyTopic "PC started $($new.Count) task(s)"
    $tasks = ($new -join "`n")
    $prompt = @"
These lines arrived from my phone through $Inbox (urgent ones are marked [URGENT]):

$tasks

Handle each one as a request from me, following this repo's CLAUDE.md.
Do not spend money, post, send, publish or delete anything: list those as waiting for my OK.
End with ONE short line summarising what you did and what is waiting for me. Nothing after that line.
"@
    Push-Location $Repo
    $out = $prompt | claude -p --allowedTools $AllowedTools 2>&1
    Pop-Location
    $last = (@($out) | Where-Object { "$_".Trim() -ne "" } | Select-Object -Last 1)
    if (-not $last) { $last = "finished (no summary)" }
    & (Join-Path $PSScriptRoot "bridge-reply.ps1") -Repo $Repo -Text "$last" -Replies $Replies -Branch $Branch -NtfyTopic $NtfyTopic
}
finally { Remove-Item $lock -ErrorAction SilentlyContinue }
