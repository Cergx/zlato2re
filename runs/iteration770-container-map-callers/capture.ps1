$ErrorActionPreference = 'Stop'
$root = (python -m automation.host_paths --get project_root).Trim()
$headless = (python -m automation.host_paths --get ghidra_headless).Trim()
$runDir = [IO.Path]::GetFullPath((Join-Path $root 'runs/iteration770-container-map-callers'))
if (-not $runDir.StartsWith([IO.Path]::GetFullPath($root), [StringComparison]::OrdinalIgnoreCase)) { throw 'trace output escaped project_root' }
New-Item -ItemType Directory -Path $runDir -Force | Out-Null
$queries = @(
  @('ListingAt.java','0x140398db','map_resolver_caller_140398db'),
  @('ListingAt.java','0x14059265','map_resolver_caller_14059265'),
  @('ListingAt.java','0x140592e6','map_resolver_caller_140592e6'),
  @('ListingAt.java','0x14006f1b','map_resolver_caller_14006f1b'),
  @('ListingAt.java','0x1404bbc4','map_resolver_caller_1404bbc4')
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
Write-Output "captured $($queries.Count) direct container-map helper callsites under $runDir"
