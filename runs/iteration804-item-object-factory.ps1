$ErrorActionPreference = 'Stop'
$root = (python -m automation.host_paths --get project_root).Trim()
$ghidra = (python -m automation.host_paths --get ghidra_headless).Trim()
$project = Join-Path $root 'runtime/ghidra_proj'
$scriptPath = Join-Path $root 'tools/ghidra'
$out = Join-Path $root 'runs/iteration804-item-object-factory.txt'
if (-not $out.StartsWith($root, [System.StringComparison]::OrdinalIgnoreCase)) { throw 'Output escaped project_root' }
$args = @($project, 'srv_p3', '-process', 'Server.dll', '-noanalysis', '-scriptPath', $scriptPath, '-postScript', 'DispatchDump.java', '0x1404e3a4')
& $ghidra @args 2>&1 | Set-Content -LiteralPath $out
if ($LASTEXITCODE -ne 0) { throw "Ghidra item factory query failed: $LASTEXITCODE" }
