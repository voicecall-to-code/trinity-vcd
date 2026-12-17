# Trinity VCD - take the Trinity hooks out of <repo>\.claude\settings.json WITHOUT Python.
# Used by uninstall-windows.cmd when this computer has no Python a person can run (e.g. only the one inside an app).
# Same rule as "trinity.py uninstall --hooks": only entries that run trinity.py are removed, every other hook and
# setting stays, and the file before is kept as settings.json.trinity-uninstall-bak.
# usage: powershell -NoProfile -ExecutionPolicy Bypass -File trinity-unhook.ps1 [-Repo <folder>]
param([string]$Repo = "")
[Console]::OutputEncoding = [Text.Encoding]::UTF8
if (-not $Repo) {
    $cfg = Join-Path $PSScriptRoot "trinity.json"
    if (-not (Test-Path -LiteralPath $cfg)) { "  [!!] no trinity.json next to this file - run it with -Repo <your notes folder>"; exit 1 }
    try { $Repo = (Get-Content -Raw -Encoding UTF8 -LiteralPath $cfg | ConvertFrom-Json).repo } catch { "  [!!] cannot read $cfg ($_)"; exit 1 }
}
$path = Join-Path (Join-Path $Repo ".claude") "settings.json"
if (-not (Test-Path -LiteralPath $path)) { "  [OK] no settings file - no Trinity hooks: $path"; exit 0 }
try { $data = Get-Content -Raw -Encoding UTF8 -LiteralPath $path | ConvertFrom-Json } catch { "  [!!] cannot read $path ($_) - left as it is"; exit 1 }
$removed = @()
if ($data.hooks) {
    foreach ($ev in @($data.hooks.PSObject.Properties.Name)) {
        $groups = @($data.hooks.$ev)
        $keepGroups = @()
        foreach ($g in $groups) {
            if ($null -eq $g.hooks) { $keepGroups += ,$g; continue }
            $hs = @($g.hooks)
            $keep = @($hs | Where-Object { -not ($_.command -and ((@($_.command) + @($_.args)) -join " ").ToLower().Contains("trinity.py")) })
            for ($i = 0; $i -lt ($hs.Count - $keep.Count); $i++) { $removed += $ev }
            if ($keep.Count -gt 0 -or $hs.Count -eq 0) { $g.hooks = $keep; $keepGroups += ,$g }
        }
        if ($keepGroups.Count -gt 0) { $data.hooks.$ev = $keepGroups } else { $data.hooks.PSObject.Properties.Remove($ev) }
    }
    if (@($data.hooks.PSObject.Properties).Count -eq 0) { $data.PSObject.Properties.Remove("hooks") }
}
if ($removed.Count -eq 0) { "  [OK] no Trinity hooks in $path"; exit 0 }
$bak = "$path.trinity-uninstall-bak"
if (Test-Path -LiteralPath $bak) { $bak += "-" + (Get-Date -Format "yyyyMMdd-HHmmss") }
Copy-Item -LiteralPath $path -Destination $bak
$json = $data | ConvertTo-Json -Depth 50
[IO.File]::WriteAllText($path, $json + "`n", (New-Object Text.UTF8Encoding $false))
"  [OK] removed the Trinity hooks from ${path}: $($removed -join ', ') (the file before: $(Split-Path -Leaf $bak))"
exit 0
