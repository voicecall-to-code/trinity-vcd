# voicecall-to-code: AI-to-AI bridge (free) — ask Google Gemini (free tier) to check or answer, and keep the result next to the task.
# AI끼리 브릿지(무료): Claude가 한 일·답을 Gemini 무료 구간에 보내 다시 검사하게 하고, 결과를 파일로 남김(선택: GitHub 답장·휴대폰 알림).
#
# Key: create a free key at https://aistudio.google.com/app/apikey and put it in the user environment variable GEMINI_API_KEY
#      yourself (this script never asks for it, prints it or stores it).
# Note: on the free tier Google may use what you send to improve its products. Do not send private or customer data.
#
# usage: powershell -NoProfile -File bridge-ai.ps1 -InputFile result.md [-Mode check|answer] [-Model auto]
#        [-OutFile crosscheck.md] [-Repo C:\path\to\repo -Reply] [-NtfyTopic topic]
param(
    [Parameter(Mandatory = $true)][string]$InputFile,
    [ValidateSet("check", "answer")][string]$Mode = "check",
    [string]$Model = "auto",
    [string]$OutFile = "",
    [string]$Repo = "",
    [switch]$Reply,
    [string]$NtfyTopic = "",
    [int]$MaxChars = 60000
)
. (Join-Path $PSScriptRoot "bridge-common.ps1")

$key = [Environment]::GetEnvironmentVariable("GEMINI_API_KEY", "User")
if (-not $key) { $key = $env:GEMINI_API_KEY }
if (-not $key) { Write-Error "GEMINI_API_KEY is not set. Make a free key in Google AI Studio and set it yourself."; exit 2 }
$base = "https://generativelanguage.googleapis.com/v1beta"
$hdr = @{ "x-goog-api-key" = $key }

# Model names change often and free quota differs per model, so build a preference list from the API and
# fall back to the next one when a model refuses (429 quota / 403 / 404).
if ($Model -eq "auto") {
    $list = Invoke-RestMethod -Method Get -Uri "$base/models?pageSize=200" -Headers $hdr -TimeoutSec 30
    $names = @($list.models | Where-Object { $_.supportedGenerationMethods -contains "generateContent" -and $_.name -match "flash" -and $_.name -notmatch "image|tts|audio|live|omni" } | ForEach-Object { $_.name -replace "^models/", "" })
    $ver = { param($n) $m = [regex]::Match($n, "(\d+(\.\d+)?)"); if ($m.Success) { [double]$m.Groups[1].Value } else { 0 } }
    $models = @(@("gemini-flash-latest", "gemini-flash-lite-latest") | Where-Object { $names -contains $_ }) +
              @($names | Where-Object { $_ -notmatch "latest|lite|preview" } | Sort-Object { & $ver $_ } -Descending) +
              @($names | Where-Object { $_ -match "lite" -and $_ -notmatch "latest|preview" } | Sort-Object { & $ver $_ } -Descending) +
              @($names | Where-Object { $_ -match "preview" } | Sort-Object { & $ver $_ } -Descending)
    $models = @($models | Select-Object -Unique)
    if (-not $models) { Write-Error "no Flash model found for this key"; exit 3 }
} else { $models = @($Model) }
$text = [IO.File]::ReadAllText((Resolve-Path $InputFile), [Text.Encoding]::UTF8)
if ($text.Length -gt $MaxChars) { $text = $text.Substring(0, $MaxChars) }
$ask = if ($Mode -eq "check") {
    "You are a second reviewer. Another AI produced the work below. Check it for factual errors, wrong numbers, wrong dates, missing steps and risky actions. " +
    "Answer in the same language as the work. Start with one line: OK or ISSUES (n). Then list each issue with where it is and why. Do not rewrite the whole work.`n`n---`n$text"
} else { $text }

$body = @{ contents = @(@{ role = "user"; parts = @(@{ text = $ask }) }) } | ConvertTo-Json -Depth 6
$bytes = [Text.Encoding]::UTF8.GetBytes($body)
$r = $null; $tried = @()
foreach ($m in ($models | Select-Object -First 8)) {
    try {
        $r = Invoke-RestMethod -Method Post -Uri "$base/models/${m}:generateContent" -Headers $hdr -Body $bytes -ContentType "application/json; charset=utf-8" -TimeoutSec 180
        $Model = $m; break
    } catch {
        $code = 0; try { $code = [int]$_.Exception.Response.StatusCode } catch {}
        $tried += "$m($code)"
        if ($code -in 429, 403, 404) { continue }
        Write-Error "Gemini call failed on ${m}: $($_.Exception.Message)"; exit 4
    }
}
if (-not $r) { Write-Error ("no model answered (free limits may be used up for now): " + ($tried -join ", ")); exit 4 }$answer = (@($r.candidates[0].content.parts) | ForEach-Object { $_.text }) -join ""
if (-not $answer) { Write-Error "empty answer (maybe blocked by safety filters)"; exit 5 }

if (-not $OutFile) { $OutFile = [IO.Path]::ChangeExtension($InputFile, $null).TrimEnd(".") + ".gemini-$Mode.md" }
$head = "# Gemini $Mode ($Model, " + (Get-Date -Format "yyyy-MM-dd HH:mm") + ")`nsource: $InputFile`n`n"
[IO.File]::WriteAllText($OutFile, $head + $answer, (New-Object Text.UTF8Encoding $false))
"saved: $OutFile"
$first = ($answer -split "`n" | Where-Object { $_.Trim() } | Select-Object -First 1).Trim()
"first line: $first"
if ($Reply -and $Repo) { & (Join-Path $PSScriptRoot "bridge-reply.ps1") -Repo $Repo -Text "Gemini ${Mode}: $first" -NtfyTopic $NtfyTopic }
elseif ($NtfyTopic) { Send-BridgeNotice $NtfyTopic "Gemini ${Mode}: $first" }
