$ErrorActionPreference = 'Stop'
$root = (python -m automation.host_paths --get project_root).Trim()
$headless = (python -m automation.host_paths --get ghidra_headless).Trim()
$runDir = [IO.Path]::GetFullPath((Join-Path $root 'runs/iteration769-item-container-relation'))
if (-not $runDir.StartsWith([IO.Path]::GetFullPath($root), [StringComparison]::OrdinalIgnoreCase)) { throw 'trace output escaped project_root' }
New-Item -ItemType Directory -Path $runDir -Force | Out-Null
$queries = @(
  @('DispatchDump.java','0x14004a20','person_container_index_lookup'),
  @('DispatchDump.java','0x1402914c','person_name_resolver_primary'),
  @('DispatchDump.java','0x14029270','person_name_resolver_fallback'),
  @('DispatchDump.java','0x1404b1c0','person_serialized_reference_consumer'),
  @('ListingAt.java','0x1404bf8c','person_inventory_container_resolver'),
  @('DispatchDump.java','0x1404cd28','resolved_container_item_mutation')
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
Write-Output "captured $($queries.Count) targeted Server.dll receiver and resolver traces under $runDir"
