$ErrorActionPreference = 'Stop'
$root = (python -m automation.host_paths --get project_root).Trim()
$headless = (python -m automation.host_paths --get ghidra_headless).Trim()
$runDir = [IO.Path]::GetFullPath((Join-Path $root 'runs/iteration770-container-map-callers'))
if (-not $runDir.StartsWith([IO.Path]::GetFullPath($root), [StringComparison]::OrdinalIgnoreCase)) { throw 'trace output escaped project_root' }
$queries = @(@('ListingAt.java','0x1404bc04','object_registration_callers'),@('DispatchDump.java','0x1404f090','item_container_constructor_candidate'),@('DispatchDump.java','0x1401e758','type2_reader_lifecycle'))
foreach ($q in $queries) {
  $script = $q[0]; $address = $q[1]; $label = $q[2]
  $log = Join-Path $runDir ($label + '.txt')
  "command: headless Server.dll -noanalysis -postScript $script $address" | Set-Content -Path $log -Encoding UTF8
  & $headless (Join-Path $root 'runtime/ghidra_proj') srv_p3 -process 'Server.dll' -noanalysis -scriptPath (Join-Path $root 'tools/ghidra') -postScript $script $address 2>&1 | Add-Content -Path $log -Encoding UTF8
  $rc = $LASTEXITCODE
  "exit_code: $rc" | Add-Content -Path $log -Encoding UTF8
  if ($rc -ne 0) { exit $rc }
}
Write-Output "captured registration and type2 reader traces under $runDir"
