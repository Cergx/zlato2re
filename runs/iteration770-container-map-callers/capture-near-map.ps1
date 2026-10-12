$ErrorActionPreference = 'Stop'
$root = (python -m automation.host_paths --get project_root).Trim()
$headless = (python -m automation.host_paths --get ghidra_headless).Trim()
$runDir = [IO.Path]::GetFullPath((Join-Path $root 'runs/iteration770-container-map-callers'))
if (-not $runDir.StartsWith([IO.Path]::GetFullPath($root), [StringComparison]::OrdinalIgnoreCase)) { throw 'trace output escaped project_root' }
$queries = @('0x14004c47','0x14004c50','0x14004c60','0x14004c70','0x14004cc6','0x14004cc8','0x14004d00','0x14004d10')
foreach ($address in $queries) {
  $log = Join-Path $runDir ('near_map_' + $address.Substring(2) + '.txt')
  "command: headless Server.dll -noanalysis -postScript FuncAt.java $address" | Set-Content -Path $log -Encoding UTF8
  & $headless (Join-Path $root 'runtime/ghidra_proj') srv_p3 -process 'Server.dll' -noanalysis -scriptPath (Join-Path $root 'tools/ghidra') -postScript FuncAt.java $address 2>&1 | Add-Content -Path $log -Encoding UTF8
  $rc = $LASTEXITCODE
  "exit_code: $rc" | Add-Content -Path $log -Encoding UTF8
  if ($rc -ne 0) { exit $rc }
}
Write-Output "captured nearby generic-map function identities under $runDir"
