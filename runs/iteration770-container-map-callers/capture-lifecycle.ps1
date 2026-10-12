$ErrorActionPreference = 'Stop'
$root = (python -m automation.host_paths --get project_root).Trim()
$headless = (python -m automation.host_paths --get ghidra_headless).Trim()
$runDir = [IO.Path]::GetFullPath((Join-Path $root 'runs/iteration770-container-map-callers'))
if (-not $runDir.StartsWith([IO.Path]::GetFullPath($root), [StringComparison]::OrdinalIgnoreCase)) { throw 'trace output escaped project_root' }
$queries = @(
  @('ListingAt.java','0x1404bb9c','map_entry_removal_callers'),
  @('DispatchDump.java','0x14022368','type2_base_constructor')
)
foreach ($q in $queries) {
  $script = $q[0]; $address = $q[1]; $label = $q[2]
  $log = Join-Path $runDir ($label + '.txt')
  "command: headless Server.dll -noanalysis -postScript $script $address" | Set-Content -Path $log -Encoding UTF8
  & $headless (Join-Path $root 'runtime/ghidra_proj') srv_p3 -process 'Server.dll' -noanalysis -scriptPath (Join-Path $root 'tools/ghidra') -postScript $script $address 2>&1 | Add-Content -Path $log -Encoding UTF8
  $rc = $LASTEXITCODE
  "exit_code: $rc" | Add-Content -Path $log -Encoding UTF8
  if ($rc -ne 0) { exit $rc }
}
Write-Output "captured $($queries.Count) map/actor lifecycle traces under $runDir"
