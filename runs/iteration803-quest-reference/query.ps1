$ErrorActionPreference = 'Stop'
$root = (python -m automation.host_paths --get project_root).Trim()
$ghidra = (python -m automation.host_paths --get ghidra_headless).Trim()
$project = Join-Path $root 'runtime/ghidra_proj'
$scriptPath = Join-Path $root 'runs/iteration772-terminal-quest-contract'
$out = Join-Path $root 'runs/iteration803-quest-reference'
New-Item -ItemType Directory -Force -Path $out | Out-Null

$stageArgs = @($project, 'srv_p3', '-process', 'Server.dll', '-noanalysis', '-scriptPath', $scriptPath, '-postScript', 'ListingAt.java', '0x14059072')
& $ghidra @stageArgs 2>&1 | Set-Content -LiteralPath (Join-Path $out 'stage-writer-success-path.txt')
if ($LASTEXITCODE -ne 0) { throw "Ghidra stage writer query failed: $LASTEXITCODE" }
$stageRecordArgs = @($project, 'srv_p3', '-process', 'Server.dll', '-noanalysis', '-scriptPath', $scriptPath, '-postScript', 'ListingAt.java', '0x14059093')
& $ghidra @stageRecordArgs 2>&1 | Set-Content -LiteralPath (Join-Path $out 'stage-writer-record-path.txt')
if ($LASTEXITCODE -ne 0) { throw "Ghidra stage record query failed: $LASTEXITCODE" }

$storyArgs = @($project, 'srv_p3', '-process', 'Server.dll', '-noanalysis', '-scriptPath', $scriptPath, '-postScript', 'ListingAt.java', '0x1405a25d')
$storyRecordArgs = @($project, 'srv_p3', '-process', 'Server.dll', '-noanalysis', '-scriptPath', $scriptPath, '-postScript', 'ListingAt.java', '0x1405a3a0')
& $ghidra @storyRecordArgs 2>&1 | Set-Content -LiteralPath (Join-Path $out 'storyline-writer-record-path.txt')
if ($LASTEXITCODE -ne 0) { throw "Ghidra storyline record query failed: $LASTEXITCODE" }
& $ghidra @storyArgs 2>&1 | Set-Content -LiteralPath (Join-Path $out 'storyline-writer-success-path.txt')
if ($LASTEXITCODE -ne 0) { throw "Ghidra storyline writer query failed: $LASTEXITCODE" }
