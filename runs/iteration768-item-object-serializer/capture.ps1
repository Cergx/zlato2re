$ErrorActionPreference = 'Stop'
$root = (python -m automation.host_paths --get project_root).Trim()
$headless = (python -m automation.host_paths --get ghidra_headless).Trim()
$runDir = [IO.Path]::GetFullPath((Join-Path $root 'runs/iteration768-item-object-serializer'))
if (-not $runDir.StartsWith([IO.Path]::GetFullPath($root), [StringComparison]::OrdinalIgnoreCase)) { throw 'trace output escaped project_root' }
New-Item -ItemType Directory -Path $runDir -Force | Out-Null
$queries = @(
  @('DispatchDump.java','0x1404e3a4','item_object_factory'),
  @('ListingAt.java','0x1404e3a4','item_object_entry'),
  @('DispatchDump.java','0x1404f81c','item_object_constructor_candidate'),
  @('DispatchDump.java','0x1404f960','item_object_vtable_slot0'),
  @('DispatchDump.java','0x1404f4fc','item_object_resource_loader'),
  @('ListingAt.java','0x1404f960','item_object_vtable_slot0_listing'),
  @('DispatchDump.java','0x1405c83c','typed_entity_factory'),
  @('DispatchDump.java','0x14018f7c','entity_type2_constructor'),
  @('DispatchDump.java','0x14022cec','entity_type4_constructor'),
  @('DispatchDump.java','0x14023e74','entity_type16_constructor'),
  @('DispatchDump.java','0x14024a30','entity_type8_constructor'),
  @('DispatchDump.java','0x14024858','entity_type32_constructor'),
  @('DispatchDump.java','0x1404bf8c','person_object_resolver'),
  @('ListingAt.java','0x1404bf8c','person_object_resolver_listing'),
  @('ListingAt.java','0x1404bfaf','person_resolver_return_branch'),
  @('DispatchDump.java','0x14004f14','person_container_lookup'),
  @('ListingAt.java','0x1401ec40','type2_entity_writer_listing'),
  @('ListingAt.java','0x1401e758','type2_entity_reader_listing'),
  @('DispatchDump.java','0x1401d84c','type2_entity_nested_writer'),
  @('DispatchDump.java','0x1401d8bc','type2_entity_nested_reader'),
  @('DispatchDump.java','0x14001214','stream_read_string'),
  @('DispatchDump.java','0x1400116c','stream_write_string')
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
$vtableLog = Join-Path $runDir 'item_object_vtable_words.txt'
"command: headless Server.dll -noanalysis -postScript DumpPointers.java 0x14092248 2" | Set-Content -Path $vtableLog -Encoding UTF8
& $headless (Join-Path $root 'runtime/ghidra_proj') srv_p3 -process 'Server.dll' -noanalysis -scriptPath $runDir -postScript DumpPointers.java 0x14092248 2 2>&1 | Add-Content -Path $vtableLog -Encoding UTF8
$vtableRc = $LASTEXITCODE
"exit_code: $vtableRc" | Add-Content -Path $vtableLog -Encoding UTF8
if ($vtableRc -ne 0) { exit $vtableRc }
$entityVtables = @(
  @('type2','0x1408e4a8'),
  @('type4','0x1408f3f0'),
  @('type8','0x1408f778'),
  @('type16','0x1408f530'),
  @('type32','0x1408f6c8')
)
foreach ($entry in $entityVtables) {
  $label = $entry[0] + '_entity_vtable_head.txt'
  $log = Join-Path $runDir $label
  $address = $entry[1]
  "command: headless Server.dll -noanalysis -postScript DumpPointers.java $address 2" | Set-Content -Path $log -Encoding UTF8
  & $headless (Join-Path $root 'runtime/ghidra_proj') srv_p3 -process 'Server.dll' -noanalysis -scriptPath $runDir -postScript DumpPointers.java $address 2 2>&1 | Add-Content -Path $log -Encoding UTF8
  $rc = $LASTEXITCODE
  "exit_code: $rc" | Add-Content -Path $log -Encoding UTF8
  if ($rc -ne 0) { exit $rc }
}
Write-Output "captured $($queries.Count) targeted Ghidra traces, item-vtable words, and $($entityVtables.Count) bounded entity vtable heads under $runDir"
