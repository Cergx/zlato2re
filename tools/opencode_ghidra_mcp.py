"""Launch the existing project-local OMP Ghidra stdio bridge, without copying config."""
import json
import os
from pathlib import Path
import sys
import subprocess

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from automation.host_paths import ROOT

config = json.loads((ROOT / '.omp/mcp.json').read_text(encoding='utf-8'))['mcpServers']['ghidra-mcp']
command = Path(config['command']).resolve(strict=True)
if not command.is_relative_to(ROOT / '.omp' / 'tooling'):
    raise RuntimeError('Ghidra bridge must remain under the existing project tooling root')
if config['env'].get('GHIDRA_MCP_URL') != 'http://127.0.0.1:8089':
    raise RuntimeError('Unexpected MCP backend; retain loopback-only existing configuration')
env = dict(os.environ, **config['env'])
env.update(GHIDRA_MCP_REQUIRE_PROGRAM_SELECTORS='1', GHIDRA_MCP_ALLOW_SCRIPTS='0', GHIDRA_DEBUGGER_TOOLS='0')
os.chdir(ROOT)
raise SystemExit(subprocess.call([str(command), *config['args']], env=env))
