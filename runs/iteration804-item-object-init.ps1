$ErrorActionPreference = 'Stop'
$root = (python -m automation.host_paths --get project_root).Trim()
$ghidra = (python -m automation.host_paths --get ghidra_headless).Trim()
$project = Join-Path $root 'runtime/ghidra_proj'
$scriptPath = Join-Path $root 'tools/ghidra'
$out = Join-Path $root 'runs/iteration804-item-object-init.txt'
if (-not $out.StartsWith($root, [System.StringComparison]::OrdinalIgnoreCase)) { throw 'Output escaped project_root' }
foreach ($entry in @('0x1404f4fc','0x1404f81c')) {
    $suffix = $entry.Substring(2)
    $target = Join-Path $root ('runs/iteration804-item-object-init-' + $suffix + '.txt')
    if (-not $target.StartsWith($root, [System.StringComparison]::OrdinalIgnoreCase)) { throw 'Output escaped project_root' }
    $args = @($project, 'srv_p3', '-process', 'Server.dll', '-noanalysis', '-scriptPath', $scriptPath, '-postScript', 'DispatchDump.java', $entry)
    & $ghidra @args 2>&1 | Set-Content -LiteralPath $target
    if ($LASTEXITCODE -ne 0) { throw "Ghidra object initializer query failed at ${entry}: $LASTEXITCODE" }
}
