$ErrorActionPreference = 'Stop'
$root = (python -m automation.host_paths --get project_root).Trim()
$headless = (python -m automation.host_paths --get ghidra_headless).Trim()
$scriptDir = Join-Path $root 'runs/iteration768-item-object-serializer'
$runDir = [IO.Path]::GetFullPath((Join-Path $root 'runs/iteration770-container-map-callers'))
if (-not $runDir.StartsWith([IO.Path]::GetFullPath($root), [StringComparison]::OrdinalIgnoreCase)) { throw 'trace output escaped project_root' }
$log = Join-Path $runDir 'container_vtable_14092190.txt'
"command: headless Server.dll -noanalysis -postScript DumpPointers.java 0x14092190 16" | Set-Content -Path $log -Encoding UTF8
& $headless (Join-Path $root 'runtime/ghidra_proj') srv_p3 -process 'Server.dll' -noanalysis -scriptPath $scriptDir -postScript DumpPointers.java 0x14092190 16 2>&1 | Add-Content -Path $log -Encoding UTF8
$rc = $LASTEXITCODE
"exit_code: $rc" | Add-Content -Path $log -Encoding UTF8
if ($rc -ne 0) { exit $rc }
Write-Output "captured container vtable to $log"
