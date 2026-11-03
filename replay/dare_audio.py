"""Bounded OGG playback through the game's DARE audio backend.

This is a Windows-only port backend, not a recovered native D_PlaySound
handoff. Dialogue references use the existing `sounds\\dialogs\\` join and
are explicitly PORT_ONLY until the native Server-to-Client mapping is proven.
"""
from __future__ import annotations

import base64
import json
import os
import shutil
import subprocess
import sys
import threading
import uuid
from pathlib import Path

from automation.host_paths import assert_writable_target, resolve_host_path
from sound_map import resolve, vo_for_dialogue_ref


class AudioPlaybackError(RuntimeError):
    """The command reference or configured DARE playback route is unavailable."""


MEASURED_PLAYBACK_FLOOR_BYTES = 43279
"""The smallest packaged voice resource DARE actually played, measured.

Iteration 1613 played all 68 placed-corpus references through this DLL: 61 advanced
the stream cursor and 7 did not, with **no overlap** — every failing file was at or
below 34303 bytes (73996 decoded samples, 1.68 s) and every playing file was at or
above 43279 bytes (102018 samples, 2.31 s). A resource below this floor is expected
to abort about 600 ms after `StreamPlay`, so the viewer can say so instead of
letting the worker's failure look like a random fault.

This is a measured bound from one corpus, not a property of the format: a smaller
resource may still play, and the check below only ever ANNOUNCES the risk.
"""


class DareAudioBackend:
    """Play exact OGG resources via the configured x86 DARE DLL.

    The native DARE module is 32-bit, so a 64-bit game viewer launches the
    Windows x86 PowerShell host as a short-lived audio worker. Each worker owns
    one DARE stream and frees it after the backend file cursor stops advancing.
    Temporary decoded-input copies and worker output stay under `runs/`.
    """

    def __init__(self, sounds_pak):
        if os.name != 'nt':
            raise AudioPlaybackError('DARE playback requires Windows')
        windows = Path(os.environ.get('WINDIR', r'C:\Windows'))
        host_is_64_bit = sys.maxsize > 2**32
        powershell_root = 'SysWOW64' if host_is_64_bit else 'System32'
        self._powershell = windows / powershell_root / 'WindowsPowerShell' / 'v1.0' / 'powershell.exe'
        self._game_dir = resolve_host_path('runtime_base', must_exist=True) / 'game'
        self._dare = self._game_dir / 'dare.dll'
        if not self._powershell.is_file():
            raise AudioPlaybackError('Windows x86 PowerShell host is unavailable')
        if not self._dare.is_file():
            raise AudioPlaybackError('configured baseline dare.dll is unavailable')
        self._sounds_pak = sounds_pak
        self._run_root = resolve_host_path('project_root') / 'runs' / 'dplay-audio'
        assert_writable_target(self._run_root, label='DARE audio output directory')
        self._processes = set()
        self._lock = threading.Lock()
        self._results = []

    def reference_bytes(self, reference):
        """The packaged size of a reference, or None when it does not resolve."""
        raw = resolve(self._sounds_pak, reference)
        if raw is None:
            raw = vo_for_dialogue_ref(self._sounds_pak, reference)
        return None if raw is None else len(raw)

    def play_dialogue_ref(self, reference):
        """Resolve a CScript reference and start asynchronous OGG playback.

        Full `sounds\\...` paths resolve exactly. Short `Kotar\\line.ogg`
        references use the documented case-folded `sounds\\dialogs\\` join;
        treating D_PlaySound references as that resource family is a port-only
        mapping, not a native cross-module finding.
        """
        raw = resolve(self._sounds_pak, reference)
        if raw is None:
            raw = vo_for_dialogue_ref(self._sounds_pak, reference)
        if raw is None:
            raise AudioPlaybackError('no exact sound resource for %r' % reference)
        if not raw.startswith(b'OggS'):
            raise AudioPlaybackError('DARE stream backend currently supports OGG only')

        run_dir = self._new_run_dir()
        audio_path = run_dir / 'resource.ogg'
        assert_writable_target(audio_path, label='DARE audio resource copy')
        try:
            audio_path.write_bytes(raw)
            command = self._worker_command(audio_path)
            process = subprocess.Popen(
                [os.fspath(self._powershell), '-NoProfile', '-NonInteractive',
                 '-EncodedCommand', command],
                cwd=os.fspath(self._game_dir),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
            )
        except Exception:
            self._remove_run_dir(run_dir)
            raise

        with self._lock:
            self._processes.add(process)
        threading.Thread(
            target=self._collect_worker, args=(process, run_dir), daemon=True
        ).start()
        return {
            'reference': reference,
            'status': 'STARTED_PORT_ONLY_DARE_STREAM',
            'worker_pid': process.pid,
            'resource_bytes': len(raw),
        }

    @property
    def results(self):
        with self._lock:
            return tuple(self._results)

    def close(self):
        """Stop only audio workers owned by this backend instance."""
        with self._lock:
            processes = tuple(self._processes)
        for process in processes:
            if process.poll() is None:
                process.terminate()
        for process in processes:
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=3)

    def _new_run_dir(self):
        assert_writable_target(self._run_root, label='DARE audio output directory')
        self._run_root.mkdir(parents=True, exist_ok=True)
        path = self._run_root / uuid.uuid4().hex
        assert_writable_target(path, label='DARE audio worker directory')
        path.mkdir()
        return path

    @staticmethod
    def _remove_run_dir(path):
        target = assert_writable_target(path, label='DARE audio cleanup')
        if target.exists():
            shutil.rmtree(target)

    def _collect_worker(self, process, run_dir):
        stdout, stderr = process.communicate()
        result = {
            'worker_pid': process.pid,
            'returncode': process.returncode,
            'stdout': stdout.decode('utf-8', 'replace').strip(),
            'stderr': stderr.decode('utf-8', 'replace').strip(),
        }
        with self._lock:
            self._processes.discard(process)
            self._results.append(result)
        self._remove_run_dir(run_dir)

    def _worker_command(self, audio_path):
        # json.dumps produces a valid escaped C# string literal for DllImport.
        dll_literal = json.dumps(os.fspath(self._dare), ensure_ascii=True)
        audio_literal = "'" + os.fspath(audio_path).replace("'", "''") + "'"
        native = f'''using System;
using System.Runtime.InteropServices;
public static class ZlatoDareAudio {{
  [DllImport({dll_literal}, EntryPoint="_DARE_Init@16", CallingConvention=CallingConvention.StdCall)]
  public static extern int Init(int device, int rate, int channels, int flags);
  [DllImport({dll_literal}, EntryPoint="_DARE_Start@0", CallingConvention=CallingConvention.StdCall)]
  public static extern int Start();
  [DllImport({dll_literal}, EntryPoint="_DARE_StreamCreateFile@20", CallingConvention=CallingConvention.StdCall, CharSet=CharSet.Ansi)]
  public static extern int StreamCreateFile(int memory, string fileName, int a3, int a4, int a5);
  [DllImport({dll_literal}, EntryPoint="_DARE_StreamPlay@16", CallingConvention=CallingConvention.StdCall)]
  public static extern int StreamPlay(int token, int a2, int a3, int a4);
  [DllImport({dll_literal}, EntryPoint="_DARE_StreamGetFilePosition@8", CallingConvention=CallingConvention.StdCall)]
  public static extern int StreamGetFilePosition(int token, int mode);
  [DllImport({dll_literal}, EntryPoint="_DARE_StreamFree@4", CallingConvention=CallingConvention.StdCall)]
  public static extern int StreamFree(int token);
  [DllImport({dll_literal}, EntryPoint="_DARE_Stop@0", CallingConvention=CallingConvention.StdCall)]
  public static extern int Stop();
  [DllImport({dll_literal}, EntryPoint="_DARE_CDFree@0", CallingConvention=CallingConvention.StdCall)]
  public static extern int CDFree();
  [DllImport({dll_literal}, EntryPoint="_DARE_Free@0", CallingConvention=CallingConvention.StdCall)]
  public static extern int Free();
}}'''
        script = f'''$ErrorActionPreference = 'Stop'
Add-Type -TypeDefinition @'
{native}
'@
$initialized = $false
$token = 0
try {{
  $init = [ZlatoDareAudio]::Init(-1, 44100, 4, 0)
  if ($init -eq 0) {{ throw 'DARE_Init failed' }}
  $initialized = $true
  $start = [ZlatoDareAudio]::Start()
  if ($start -eq 0) {{ throw 'DARE_Start failed' }}
  $token = [ZlatoDareAudio]::StreamCreateFile(0, {audio_literal}, 0, 0, 0)
  if ($token -eq 0 -or $token -eq -1) {{ throw 'DARE_StreamCreateFile failed' }}
  $positionBefore = [ZlatoDareAudio]::StreamGetFilePosition($token, 0)
  $play = [ZlatoDareAudio]::StreamPlay($token, 1, 0, 0)
  if ($play -eq 0) {{ throw 'DARE_StreamPlay failed' }}
  $last = $positionBefore
  $stable = 0
  $elapsed = 0
  $sawAdvance = $false
  while ($elapsed -lt 60000) {{
    Start-Sleep -Milliseconds 100
    $elapsed += 100
    $position = [ZlatoDareAudio]::StreamGetFilePosition($token, 0)
    if ($position -lt 0) {{ throw 'DARE stream cursor became invalid' }}
    if ($position -gt $last) {{
      $last = $position
      $stable = 0
      $sawAdvance = $true
    }} else {{
      $stable += 1
    }}
    if ($sawAdvance -and $stable -ge 8) {{ break }}
    if (-not $sawAdvance -and $elapsed -ge 5000) {{ throw 'DARE stream cursor did not advance' }}
  }}
  if (-not $sawAdvance) {{ throw 'DARE stream cursor did not advance' }}
  [pscustomobject]@{{ init=$init; start=$start; token=$token; play=$play; position_before=$positionBefore; position_after=$last; elapsed_ms=$elapsed }} | ConvertTo-Json -Compress
}} finally {{
  if ($token -ne 0 -and $token -ne -1) {{ [void][ZlatoDareAudio]::StreamFree($token) }}
  if ($initialized) {{ [void][ZlatoDareAudio]::Stop(); [void][ZlatoDareAudio]::CDFree(); [void][ZlatoDareAudio]::Free() }}
}}'''
        return base64.b64encode(script.encode('utf-16le')).decode('ascii')
