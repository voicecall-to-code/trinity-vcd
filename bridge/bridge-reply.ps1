# voice-bridge reply: put a one-line result in replies.md on GitHub (and optionally push it to your phone).
# 코드방 결과를 replies.md에 올림 → 다음 통화에서 "GitHub 답장 읽어 줘". 알림 주제를 주면 휴대폰에도 뜸.
# Commits only the reply file. pull --rebase before push; never stashes or resets.
#
# usage: powershell -NoProfile -File bridge-reply.ps1 -Repo C:\path\to\repo -Text "done: ..." [-Replies replies.md]
#        [-Branch main] [-NtfyTopic my-long-random-topic]
param(
    [Parameter(Mandatory = $true)][string]$Repo,
    [Parameter(Mandatory = $true)][string]$Text,
    [string]$Replies = "replies.md",
    [string]$Branch = "main",
    [string]$NtfyTopic = ""
)
. (Join-Path $PSScriptRoot "bridge-common.ps1")
$line = "- " + (Get-Date -Format "yyyy-MM-dd HH:mm") + " " + $Text
Add-Content -Path (Join-Path $Repo $Replies) -Value $line -Encoding utf8
git -C $Repo add -- $Replies
git -C $Repo commit -q -m "bridge reply" -- $Replies
git -C $Repo pull -q --rebase origin $Branch
git -C $Repo push -q origin "HEAD:$Branch"
$ok = ($LASTEXITCODE -eq 0)
Send-BridgeNotice $NtfyTopic $Text
if ($ok) { "reply pushed: $line" } else { Write-Error "push failed (the reply is saved locally)"; exit 1 }
